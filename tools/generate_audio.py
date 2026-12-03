"""Paid audio from WaveSpeed: the narration (ElevenLabs V4) and the sound effects.

Safeguards, because every call costs money:
- each request is cached by a hash of model and inputs, so nothing is ever generated twice;
- the task id is written to disk before polling, and a broken run resumes that task instead of resubmitting;
- a hard spend cap covers everything this folder has ever submitted;
- --dry prints what would be sent and what it would cost, and calls nothing.

Keys are read from .env and never printed. Voice settings live in local_config.json (not in git).
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from script.script import SECTIONS, narration  # noqa: E402

API = "https://api.wavespeed.ai/api/v3"
AUDIO = ROOT / "audio"
LEDGER = AUDIO / "ledger.json"
CAP_USD = 1.50
VOICE_MODEL, SFX_MODEL = "elevenlabs/eleven-v4", "elevenlabs/sound-effects-v3"

# name: (prompt, seconds). Violins and bells are written in the music code instead.
EFFECTS = {
    "phone_buzz": ("a smartphone vibrating twice on a wooden table with a short cute notification chime", 1.5),
    "record_scratch": ("a short comedic vinyl record scratch", 1.0),
    "sad_trombone": ("a short comedic sad trombone, wah wah wah", 2.0),
    "whoosh": ("a soft quick cartoon whoosh transition", 1.0),
    "crickets": ("quiet crickets chirping in an awkward silence", 2.0),
    "snoring": ("two people softly snoring in a cartoon way", 2.0),
    "bonk": ("a cartoon head bonk, two noses colliding, with a small wobble boing", 1.0),
    "fire_alarm": ("a loud old fire alarm bell ringing", 2.0),
    "battery_beep": ("a short descending electronic low battery beep", 0.8),
    "record_beep": ("a single short camera start recording beep", 0.6),
}


def api_key():
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("WAVESPEED_AI_API_KEY"):
            return line.split("=", 1)[1].strip().strip("\"'")
    raise SystemExit("WAVESPEED_AI_API_KEY is not in .env")


def jobs(kind):
    cfg = json.loads((ROOT / "local_config.json").read_text(encoding="utf-8"))
    if kind == "voice":
        for section in SECTIONS:
            text = narration(section)
            payload = {"text": text, "voice_id": cfg["voice_id"], "stability": cfg["stability"],
                       "similarity": cfg["similarity"]}
            yield section[0], VOICE_MODEL, payload, len(text) / 1000 * 0.08
    else:
        for name, (prompt, seconds) in EFFECTS.items():
            payload = {"prompt": prompt, "duration": seconds, "prompt_influence": 0.5}
            yield name, SFX_MODEL, payload, -(-seconds // 1) * 0.002


def spent():
    return sum(e["usd"] for e in json.loads(LEDGER.read_text())) if LEDGER.exists() else 0.0


def balance(auth):
    return requests.get(f"{API}/balance", headers=auth, timeout=60).json()["data"]["balance"]


def fetch(auth, kind, name, model, payload, usd):
    key = hashlib.sha256(json.dumps([model, payload], sort_keys=True).encode()).hexdigest()[:16]
    folder = AUDIO / kind
    folder.mkdir(parents=True, exist_ok=True)
    audio, task = folder / f"{name}_{key}.mp3", folder / f"{name}_{key}.task.json"
    if audio.exists():
        print(f"  cached  {name}")
        return audio
    if task.exists():
        url = json.loads(task.read_text())["get"]
        print(f"  resume  {name}")
    else:
        if spent() + usd > CAP_USD:
            raise SystemExit(f"spend cap ${CAP_USD} would be passed (spent ${spent():.3f}, next ${usd:.3f})")
        r = requests.post(f"{API}/{model}", headers=auth, json=payload, timeout=120)
        if not r.ok:
            raise SystemExit(f"submit failed for {name}: {r.status_code} {r.text[:300]}")
        data = r.json()["data"]
        url = (data.get("urls") or {}).get("get") or f"{API}/predictions/{data['id']}/result"
        task.write_text(json.dumps({"id": data["id"], "get": url}))
        entries = json.loads(LEDGER.read_text()) if LEDGER.exists() else []
        LEDGER.write_text(json.dumps(entries + [{"name": name, "kind": kind, "usd": usd, "id": data["id"]}], indent=1))
        print(f"  sent    {name}  (~${usd:.3f})")
    for _ in range(150):
        data = requests.get(url, headers=auth, timeout=60).json().get("data", {})
        status = data.get("status")
        if status == "completed":
            out = data["outputs"][0]
            blob = requests.get(out, timeout=300)
            blob.raise_for_status()
            audio.write_bytes(blob.content)
            print(f"  saved   {audio.name} ({len(blob.content) // 1024} KB)")
            return audio
        if status == "failed":
            raise SystemExit(f"{name} failed: {data.get('error')}")
        time.sleep(2)
    raise SystemExit(f"{name} still running; run again to resume (it will not be resubmitted)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("voice", "sfx"))
    ap.add_argument("--only", nargs="*", help="section or effect names")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    todo = [j for j in jobs(args.kind) if not args.only or j[0] in args.only]
    total = sum(j[3] for j in todo)
    print(f"{len(todo)} {args.kind} request(s), about ${total:.3f} if none are cached; already spent ${spent():.3f}")
    if args.dry:
        for name, _, payload, usd in todo:
            print(f"  {name:16} ${usd:.3f}  {(payload.get('text') or payload['prompt'])[:70]}...")
        return
    auth = {"Authorization": f"Bearer {api_key()}"}
    before = balance(auth)
    for name, model, payload, usd in todo:
        fetch(auth, args.kind, name, model, payload, usd)
    print(f"balance before ${before:.4f}, after ${balance(auth):.4f}")


if __name__ == "__main__":
    main()
