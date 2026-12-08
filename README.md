# Fandhaal Red Kinetic Talk engine (3.0)

**New in 3.0: no two videos alike.** `auto` picks a seed from the words and length of the footage (or `--seed N`) and
with it this video's own structure: how it opens (graphics, a kinetic title over me, me in a window, me in a big frame,
a glass panel beside me, me beside the panel), the order of the layouts (never the same twice in a row) and each part's look:

| layout | look fields on the beat |
|---|---|
| `side` | `"pos"`: left/right (16:9), top/bottom (9:16) · `"in"`: push/wipe |
| `window` | `"pos"`: bl/br/tl/tr · `"shape"`: round/circle/pill · `"in"`: shrink/pop/slide |
| `white` | `"in"`: fade/iris/swipe |
| `frame` | me in a big rounded frame beside the graphics · `"pos"`: left/right (16:9), top/bottom (9:16) · `"in"`: shrink/tilt |
| `glass` | I stay full (moved to one side), a frosted glass panel slides in on the other side with the graphics · `"in"`: slide/rise |

Every full-frame stretch gets its own camera move (static, slow push, slow pull, drift). Keep the layouts and looks
`auto` chose (rewrite only the elements): they are what makes this video its own.


Renders the **Red Kinetic Talk** edit of a talking-head video from the footage, its SRT and a small `plan.json`.
The speaker is full frame, or **beside a white side panel** that slides in on one long eased move (the speaker
re-framed in the middle of their part), or **in a rounded corner window** with a red light running round its edge, or
steps back for a few seconds of **graphics only**. In the white part, **animated UI elements show what is said**: black
cards with a running red edge light that flip in in 3D (a balance that tips, a speedometer, a route that draws itself
to a goal, ranking bars, avatars, stamps, a 3D road, a timeline, a rising chart, a long road, lists, grids) and
glass-and-red 3D icons on black platforms, with small and big glass icons floating round them, on a white field with
soft red light. Subtitles: CapCut **Pastel Typing** in Inter ExtraBold Italic, key words red. The voice is normalised
to −14 LUFS; no music, no sound effects.

Needs only what a normal Python sandbox has: Python 3.9+, numpy, Pillow, OpenCV (4.8+ runs the face model itself; without
it the camera keeps the centre of the frame) and ffmpeg. Fonts and the face model are in `assets/`.

## Commands (run from this folder, or `python3 /path/to/run.py …`)

```bash
python3 run.py doctor                                  # checks ffmpeg, OpenCV face model, fonts
python3 run.py clean VIDEO.mp4 VIDEO.srt -o clean.mp4               # first: fillers, repeated takes, long pauses
python3 run.py auto clean.mp4 clean.srt -o plan.json --format 9:16   # evaluates the video, then a first storyboard
python3 run.py els                                     # every element, what it is for and its fields
python3 run.py check plan.json                         # problems: times outside a beat, unknown icons, layouts too close
python3 run.py stills plan.json -o stills              # one still per beat + stills/sheet.jpg: LOOK AT IT
python3 run.py render plan.json -o final.mp4 --budget 240   # resumable: if it prints RESUME, run it again
```

`render` works in 6-second parts kept in `final.mp4.rkwork/`; with `--budget N` it stops after N seconds and the same
command continues where it stopped. It ends with `DONE: final.mp4` (H.264, AAC). A 60 s video takes about 6 minutes.

## plan.json

```json
{
  "video": "IMG_1234.MOV", "srt": "IMG_1234.srt", "format": "9:16", "captions": true,
  "red": ["jihada", "degdeg", "guul"],
  "beats": [
    {"at": 2.0, "end": 4.3, "layout": "side",
     "el": {"kind": "hero", "icon": "nav", "label": "JIHADA", "kicker": ["Inaad ogaatid", "@ogaatid"], "t_label": "@jihada"}},
    {"at": 4.55, "end": 8.4, "layout": "side",
     "el": {"kind": "balance", "title": "Ka muhiimsan", "left": {"icon": "nav", "label": "JIHADA", "t": "@jihada"},
            "right": {"icon": "bolt", "label": "DEGDEG", "t": "@degdega"}, "float": [["pin", 0.97, -0.92, 96]]}},
    {"at": 11.2, "end": 17.1, "layout": "window",
     "el": {"kind": "route", "title": "Tusaale", "t_road": "@dariiq", "t_goal": "@hiigsanayo", "t_reach": "@gaaro",
            "chips": {"road": ["DARIIQ", null], "goal": ["HADAF", null], "reach": ["GAARID", "shield"]}}},
    {"at": 63.4, "end": 69.9, "layout": "white",
     "el": {"kind": "road", "title": "Qof ku socda", "chip": "DARIIQA SAXDA AH", "t_chip": "@saxda", "walker": "user_check"}}
  ]
}
```

- Times are seconds of the footage, or `"@word"` = when that word is said (from the SRT, after the beat starts;
  `"@word+0.3"` shifts it). Every time inside an element must fall inside its beat (`check` warns).
- One beat = one sentence or idea (1.6–6 s), no overlaps. Between the beats the speaker is full frame.
- `layout`: `side` (1–2 beats), `window` (2–4 beats in a row), `white` (1–2 beats). Beats in a row with the same layout
  (less than 1.2 s apart) make one part; the moves between parts are eased (side 1.25 s, window 0.9 s, white 0.7 s).
  Let the parts take turns (side → window → white → window …).
- **Clean first**: `python3 run.py clean VIDEO SRT -o clean.mp4` cuts what a careful editor cuts: fillers (eem,
  umm, hmm: a long steady sound with no word in it), a sentence said twice (the earlier take) and restart remarks
  ("aan ku celiyo", "ii raali ahaw", "maya maya", "sorry"), and pauses longer than 0.8 s (→ 0.45 s). It cuts only in
  pauses, on the frame grid (picture and voice stay in sync), with 12 ms voice fades and a small punch-in (100% / 106%)
  at the cuts (`--no-punch` turns it off), and writes clean.mp4, clean.srt (re-timed) and cuts.txt. Then run `auto`
  on clean.mp4 and clean.srt.
- **The hook**: `auto` drafts the first beat as the hook (`"hook": true`): graphics only from frame 0 to the first
  pause after 1.5–3.5 s, the main idea of the video in the strongest element. `check` warns when the hook is missing
  or longer than 4.5 s.
- **The video is evaluated first** (`pace.py`): a **short** video (2:00 or less: TikTok, Reels, Shorts) has me full frame
  **4–6 s** at the opening and between two parts; a **long** video (over 2:00: YouTube) has **10–30 s**, so it does not get
  graphics every few seconds. Every part starts where I speak again after a pause and ends where I stop (the pause
  wins over the exact seconds); the engine starts the moves in the pauses by itself. `auto` prints SHORT or LONG,
  writes the pauses to `pauses.txt` (`*` = the end of a sentence) and drafts the parts on them; `check` lists every
  full-frame stretch outside the range and every part that starts or ends while I am speaking.
- `red`: the key words the subtitles show in red. `"captions": false` turns the subtitles off.

## Elements (`run.py els` prints them all with an example)

hero · balance · gauge · route · rank · people · stamp · list · grid · road · progress · chart · distance · combo · seq

Icons: nav, bolt, pin, road, clock, hourglass, chart, dollar, star, heart, users, user_check, shield, warn, ban, lock,
book, gear, doc, chat, bulb. A card may carry floating glass icons: `"float": [["pin", 0.97, -0.92, 96]]` (kind, x and y
in half-sizes of the card, size; corners only, never the top-left where the title is) and `"bgfloat": [["bolt", -1.05,
0.7, 220]]` (big and soft, behind the card).

## How to make a good plan

1. Start from `auto`: it evaluates the video (short or long, the pauses), places the parts on the pauses with the right
   full-frame lengths, cuts their SRT lines into phrases and puts the layouts in turn with a placeholder hero on each beat.
2. Read every sentence like an editor: what is said **here**? Give it the one element that shows it (a comparison →
   balance, speed → gauge, a goal → route, the biggest problem → rank, people → people, wrong things → stamp, a list →
   list, the right way → road, time → progress, success → chart, long → distance, one idea → hero), with the speaker's
   own words as labels (1–3 words, their spelling) and every motion on its word (`"@word"`).
3. `check`, then `stills` and look at `stills/sheet.jpg`; fix and repeat; then `render`.
