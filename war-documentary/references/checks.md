# Checks before the three pictures and before the final film

Run `film sheet`, `film passes <time>` for the main moment of every shot, and `film check`. Open the pictures. A check you did not look at is not a check.

## In the passes
| Pass | Look for |
|---|---|
| Clay | figures and vehicles are clear shapes; nothing floats, nothing sinks into paper or ground; no two things run through each other |
| Directions | round things look round, no black holes |
| Distance (green = sharp) | the green zone lies on the subject of the sentence and covers about a quarter; something in front of it and behind it is grey |
| Own colours | materials can be told apart; only one strong accent |
| Light only | a light side and a dark side on every figure; the shadows all go the same way |
| Fog | a soft veil near the lamp, not an even grey |
| Finished | the eye goes first to the right person |

## On the sheet
- Can someone follow the event without sound?
- Do sizes change: board, group, one, detail?
- Is the lamp on the same side within a chapter?
- Do groups keep their material and colour in every shot?
- First frame: something to see. Last frame: the one who decided, or the empty place.

## Truth and respect
- Every number, name, date, uniform, vehicle and quote is in `research.md` with its source. Is the vehicle really from that year?
- Nothing on the table shows an act that is not proven. Named people do nothing that is not in the sources.
- Would someone who lost a relative there find this film decent? If you hesitate, change the shot.

## Words and facts
- Every number, name, date and quote is in `research.md` with its source.
- Spelling, capitals and units are the same everywhere. Read every word on screen aloud.
- Text sits evenly inside boxes, nothing touches the edge.

## Movement and sound
- `film check` says nothing about frozen things, tilt or push. If it does, fix it.
- Render each join: `film render test.mp4 --from 5.5 --to 7.5 --scale .5`, then look at pictures from it.
- The camera is already moving on the first frame and still moving on the last.
- Voice clearly above music and effects. Two seconds without words before the last line.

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
| Too much is sharp | closer, 90 mm, lower f-stop |
| Only a nose is sharp | higher f-stop, camera more to the side so that the group lies in one plane |
| Figure is a black shape | lamp more to the front, `side` changed, `f.look.exposure = .2f`, brighter wash: `pewter(.4f)` |
| Metal looks like a mirror | higher roughness: `cast(colour, .55f)` |
| Grey, no contrast | fog lower, `f.air.fog = .04f` |
| Noise in dark corners | `f.samples = 24` for this shot |
| Dust as big blobs | `f.air.dustHi` further away from the lens, fewer |
| Text on paper unreadable | camera higher, bigger letters in `Page`, more pixels, light from the front |
| Cotton looks like stone | lamp from behind, `cottonMat` lighter |
| Slow render | fewer different heavy meshes, `static` on every mesh, no glass, `--draft` while framing |
