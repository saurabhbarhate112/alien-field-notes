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
