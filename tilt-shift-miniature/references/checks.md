# Checks before the three pictures and before the final film

Run `film sheet`, `film passes <time>` for the main moment of every shot, and `film check`. Open the pictures. A check you did not look at is not a check.

## In the passes
| Pass | Look for |
|---|---|
| Clay | the place can be read without colour; nothing floats, no car drives through a house or over a field |
| Directions | roofs and streets are clean, no holes |
| Distance (green = sharp) | one thin green line across the picture, through the hero |
| Own colours | the hero's colour appears once; ground is quiet |
| Light only | clear shadows to one side; lamps where people are |
| Finished | the eye goes first to the hero, then along the band |

## On the sheet
- Can someone follow the hero from shot to shot without sound?
- Is the hero in every picture, also at the start and the end of every shot? Render stills at both ends.
- Is something moving in front, in the middle and at the back?
- Do distances change: whole place, quarter, hero?
- First frame: the place and the hero. Last frame: the hero has arrived, or the whole place.

## Words and facts
- Every number, name, date and quote is in `research.md` with its source.
- Spelling, capitals and units are the same everywhere. Read every word on screen aloud.
- Text sits evenly inside boxes, nothing touches the edge.

## Movement and sound
- Look at eight pictures in a row: `film render test.mp4 --from 2 --to 3 --draft`, then `ffmpeg -i test.mp4 -vf "fps=8,scale=480:-1,tile=4x2" -frames:v 1 row.png`. Every thing moves by about the same step. Nobody slides sideways, nobody turns on the spot.
- Cars stop before the crossing line, with a gap between them. Nobody drives through another one.
- The band stays on the hero when the camera moves.
- Voice clearly above music and effects.

## The finished file
```bash
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of default=nw=1 out.mp4
ffmpeg -v error -y -i out.mp4 -vf "fps=1,scale=480:-1,tile=5x6" -frames:v 1 final_sheet.png
ffmpeg -hide_banner -i out.mp4 -af ebur128=peak=true -f null -      # aim: about -14 LUFS, peak under -1 dB
```
Look at `final_sheet.png`. Watch the first three seconds and the last three seconds as single pictures.

## Quick fixes
| Problem | Fix |
|---|---|
| Hero hidden behind a house | `yaw` by 10 to 20 degrees, `pitch` up to 48, far lane, smaller `low` |
| Hero not first to be seen | strong colour only once, closer, sun on its side, quiet ground |
| `check` finds the hero's colour elsewhere | `Palette(hero)` for all lists; look at roofs, awnings, lines, fields |
| Too little miniature feeling | `blur` 1.1, `width` .15, longer lens and further away |
| Everything is mush | `blur` .7, `extra` .3 |
| Noise in the blur | more `extra`, `film.samples = 16`; at night bigger and fewer lamps |
| A jam that never ends | fewer cars, `cycle` 12, hero with a higher top speed |
| Cars jump at the edge | the lane has to end outside the picture: longer way |
| Too dark at dusk | `f.look.exposure = .2f`, more lamps near the hero |
| Slow start | people and traffic are built once per program start, about 5 to 10 seconds; that is normal |
