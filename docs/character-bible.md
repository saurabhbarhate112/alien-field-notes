# Zorp: character bible

The sheets in `out/bible/` are drawn by the same code that will animate the video, so what you see there is
exactly what appears on screen (`python tools/render_bible.py`).

## Who he is
Zorp, planet Delululand's "favorite scientist". He is hiding on Earth and filming lessons about humans for
viewers back home, with a camera he holds too close.

## Personality
- Supremely confident and always wrong. He knows what everyday things are; he gets the *reasons* wrong.
- Secretly soft-hearted, and by the end he does everything he laughed at.
- He laughs at behaviour, never at anyone's body or identity.

## How he talks
- Short sentences and everyday words, so non-native speakers can follow. Natural contractions.
- Talks to his home audience ("Hello, planet Delululand!") and turns to human viewers for asides.
- He often misreads what he sees, with total confidence; the picture shows what is really happening.

## What never changes
Head shape, glass dome, metal rim with four bolts, pink brain, two large eyes, outline weight, white lab
coat with a red and a blue pen and two buttons, bare feet. No toupee and no stethoscope. Other costumes
are one-off gags, never a new everyday look.

## Proportions
Drawing units, measured up from the floor.

| Point | Height |
|---|---|
| Top of dome | 978 |
| Rim | 648 |
| Chin | 398 |
| Coat hem | 106 |

Head width 468, coat width 436, outline 22, arm thickness 54, hand radius 40. In scenes with people he is
drawn at 0.72 of their scale.

## Palette
| Part | Colour | Part | Colour |
|---|---|---|---|
| Skin | #55DBCB | Skin shade | #30B4AD |
| Brain | #FF8DB2 | Brain folds | #D9557F |
| Dome glass | #CDEFFF | Rim | #CBD4E6 |
| Coat | #FCFBFF | Coat shade | #D6D8EE |
| Outline | #1B1420 | Blush | #FF5C7A |

## Faces
neutral (listening), smug (has a theory), proud (nailed it), shock (theory exploded), confused (new
behaviour), worried (evidence disagrees), deadpan (judging), sly (knows something), determined (acting),
doomed (beaten), love (ending only).

## The brain always tells the truth
His face can bluff; his brain cannot. At rest, `!` discovery, `?` puzzled, sparks for overload, grey and
slumped when wrong, heart-shaped when infected. The heart is saved for the ending.

## Gestures
The theory (finger up), present evidence, field notes, panic, flat stare, hands on hips, point at it,
point at the viewer, facepalm, hand on chin, shrug, secret aside, victory, salute, sign off, and holding
the diploma, camcorder or sign.

## Movement rules
- No lip sync. The mouth changes only when the pose or face changes.
- Poses swap on a stressed word. Nothing is tweened between poses.
- Each swap squashes for two frames (105% wide, 94% tall), then settles.
- A pose holds for roughly 0.6 to 2.5 seconds.
- On the white presenter screen he stands in the right third. Punch-ins are hard cuts.

## Screen design
- The default canvas is pure white. The presenter stands small (about half the frame height) in the right
  third, with at most one thing on the left.
- A place is two flat bands of one colour family plus at most one quiet shape with no outline. Only things
  the characters touch get an outline. Each chapter has its own colour (`video/sets.py`, `PAL`).
- One idea per frame, at most one piece of lettering. Plain bold capitals, no boxes or stickers.
- Chapter cards: one flat colour, six small one-tone pictures, fat rounded lettering.
- The voiceover is used exactly as recorded (no alien effect).

## Recurring things
| Thing | Job |
|---|---|
| Brain battery | Progress bar: Kevin's brain from 100% to 1%. At the end it is Zorp's |
| Zorp's own camera | The REC dot opens the video and returns for the ending |
| Phone screens and chat bubbles | The only way humans "speak" |
| Pancake | The imaginary dog: born in Kevin's head, and again at the elevator |
| Mom and dinner | Kevin's mom asks if he ate; Jess's mom calls; Zorp's mom at the end |
| "You too" | Kevin says it at the wrong time; Zorp says it at the end |

## The people
Big silly shapes and googly eyes, one ridiculous feature each. Zorp stays the calmest design on screen.

- **Kevin** has the crush: giant ears, giant nose, two front teeth, one enormous curl, tiny neck, huge shoes.
- **Jess** is the crush: a cloud of hair with a forgotten pencil, huge blue glasses, donut earrings, cat
  jumper, yellow boots.
- **Kevin's mom:** curlers, flowery apron, fluffy slippers, always has soup.
- **The lady:** tower of orange hair, cat sunglasses, polka dots, and definitely no coat.
- **Friends:** one very tall with a very small hat, one round and shiny with exactly one hair.
- **Zorp's mom:** curlers on her brain dome, half-moon glasses, pearls, soup.
