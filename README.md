# Alien Field Notes

A 2D animated YouTube explainer about an alien who studies human psychology and gets it wrong.

Everything on screen is drawn by this code (Python and Skia), apart from a few real photos from Wikimedia
Commons (see `assets/photos/CREDITS.md`). No AI image or video generation is used. The music is synthesised
by `tools/make_music.py`. The narration and sound effects are ElevenLabs, generated once; the audio is not
stored in this repository.

## Layout
- `engine/` drawing primitives, eyes and mouths
- `characters/` Zorp, the people and the recurring props
- `script/` the narration, the shot list and the timeline
- `video/` sound cues and the scenes
- `tools/` generators and checks
- `docs/` character bible and script

## Rebuilding the film
1. `python tools/generate_audio.py voice` and `sfx` (paid, cached, never repeated), then
   `python tools/check_voice.py`. Needs `.env` and `local_config.json`, which are not in the repository.
2. `python tools/build_timeline.py` writes `script/timeline.json`, which everything else follows.
3. `python tools/make_music.py` synthesises the score.
4. Run the `render` workflow (or `python -m video.render movie`) for the silent picture.
5. `python tools/mix_audio.py final` adds sound and captions and writes `out/final/`.

To look at a section without rendering it all: `python -m video.render stills <section>`.

