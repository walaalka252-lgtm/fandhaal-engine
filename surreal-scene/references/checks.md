# Checks before the three pictures and before the final film

Run `film sheet`, `film passes <time>` for the first and the last picture of every reveal, and `film check`. Open the pictures. A check you did not look at is not a check.

## What `check` says in this style
| Line | Means |
|---|---|
| "comes into the picture at 5.8 s, stays 6.2 s, at most 12%" | information. Wanted: second half of the move, 3 s or longer, 8 to 35% |
| "shows 5 s before the reveal" | it is already in the frame. Start closer, turn the first view away, hide it behind something ordinary |
| "the shadow or mirror image is already in the picture" | a hint. Keep it if people will explain it to themselves, otherwise turn the sun or dry the floor |
| "there are 2 impossible things" | fine for chapters, wrong inside one story |
| "is on screen for only 1.9 s" | let the last picture rest |
| "there are words in the picture" | take them out, the picture has to carry it alone |
| "the hidden cut shows" | see `film.seam` in `engine.md` |

It also reports black or burnt pictures, things out of focus, a camera inside a wall, noise, flicker and jumps.

## In the passes
| Pass | Look for |
|---|---|
| Clay | the place is believable without colour; the impossible thing touches the ground; nothing floats by accident |
| Distance | green covers nearly everything in the wide picture |
| Own colours | the impossible thing has no louder colour than the rest |
| Light only | one direction of light; its shadow falls like all others |

## Look at the pictures with these questions
- **The first picture alone:** would a stranger ask "what is wrong"? They should not.
- **The ordinary place without the impossible thing:** could it be a photo from somebody's phone? Count what is too clean, too straight, too even. Fix three of them.
- **The last picture, one second long:** what is the impossible thing? Can everybody name it?
- **Scale:** find two things of known size near it. Doors 2.04 m, seats .45, kerbs .12.
- **Contact:** zoom into the line where it stands: `film still 11 a.png --scale 2` and look at that part.
- **Only one:** is anything else strange by mistake? A chair through a wall, a floating curtain, two suns, a clock with a wrong dial. In this style every mistake is read as a message.
- Mirrors, windows and puddles show the right things.

## Words and facts
- Every number, name, date and quote is in `research.md` with its source.
- The narration never names or hints at the impossible thing.
- Times of the lines fit the recording. Three seconds without a voice after the frame opens.

## The finished file
```bash
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of default=nw=1 out.mp4
ffmpeg -v error -y -i out.mp4 -vf "fps=1,scale=480:-1,tile=5x6" -frames:v 1 final_sheet.png
ffmpeg -hide_banner -i out.mp4 -af ebur128=peak=true -f null -      # with a voice about -14 to -16 LUFS, without about -22, peak under -1 dB
```
Look at `final_sheet.png`. Watch the first three seconds and the last three seconds as single pictures.

## Quick fixes
| Problem | Fix |
|---|---|
| Everything looks grey and dull | exposure +.3, one warm lamp far back, sun lower and from the side |
| Snow, sand or white walls look dirty | `f.look.exposure` +.5 to +1, `f.look.warmth` -.1 |
| The room is noisy | `f.window` for every opening, `f.samples = 24`, fewer tiny lamps |
| The wide picture gets darker or brighter during the pull-back | `film.breathe("shot")` |
| The big thing looks like a toy | f 11, a little more fog, real things near it, no `sized` |
| It floats | `sit()`, more sink, `pressed()`, `ring()` |
| The camera seems to start with a jerk | longer `move`, first view not nearer than a tenth of the last distance |
| Rows look like copies | different turns, two or three meshes, `rnd(i, n)` for size and colour |
| Too slow to render | `--draft` for all tests, `film.samples = 8`, fewer plants (`near_`), no glass layers |
