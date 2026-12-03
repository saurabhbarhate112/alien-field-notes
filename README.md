# Alien Field Notes

A 2D animated YouTube explainer about an alien who studies human psychology and gets it wrong.

Everything on screen is drawn by this code (Python and Skia). No AI image or video generation is used.

## Status
Character design: five alien concepts, awaiting a pick.

```
python tools/render_concepts.py
```

The sheets are written to `out/concepts/`. The concept renderer currently uses Windows system fonts.

## Layout
- `engine/` drawing primitives, eyes and mouths
- `characters/` character rigs
- `tools/` render scripts
