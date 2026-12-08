# Hal-abuur Sky Motion Reel engine (1.0)

**New in 2.0: no two videos alike, everything slow and smooth.** `auto` picks a seed from the words and length (or
`--seed N`) and with it this video's own structure: how it opens (the sky or me already in a box), the order of the
layouts and each part's look: `"box"`: low / right / corner / lowleft / left / cornerl / halfr / halfl (16:9),
low / top / corner / cornerl / cornert (9:16); `"in"` on a box part: shrink / float (floats up slowly from below);
`"in"` on a graphics part: fade / cloud (clouds roll up) / zoom (a gentle push-in onto the sky). The full-frame camera
breathes very slowly and continuously (no jumps at the joins). Keep the layouts and looks `auto` chose.

Renders the **Sky Motion Reel** edit of a talking-head video from the footage, its SRT and a small `plan.json`.
The speaker appears the way the creator's own CapCut mockup shows it: **full frame**, or **in a rounded box** beside
the graphics (the footage shrinks into the box on the mockup's curve, a white border and a soft blue shadow, and grows
back), or the footage **crossfades to graphics only** for a few sentences while the voice goes on. The graphics are the
Sky look: a saturated blue sky with drifting clouds, an airy white wash, white paper, one dark beat with a glowing
planet rim, an electric-blue accent field; white rounded UI cards with glossy blue icon chips, list rows, tiles, a road
to the horizon with a walker and a goal flag, a speed gauge, an hourglass, stars, a search pill, a notification, a globe,
a counter. Every card arrives with the **soft glide** (it rises out of a soft blur while it scales 0.92 → 1, its shadow
settles, a light sheen passes, then it floats; no bounce) on the word that names it. Captions: Plus Jakarta Sans 600,
2–5 words, one accent word; hero numbers in Inter Display ExtraBold. Subtitles: CapCut **Wave in** (most lines) and
**Catch up** (lines with the chosen words and every sixth line). Voice only, mastered to −14 LUFS; no music, no sound effects.

Needs only what a normal Python sandbox has: Python 3.9+, numpy, Pillow, OpenCV (4.8+ runs the face model itself;
without it the framing keeps the centre) and ffmpeg. Fonts and the face model are in `assets/`.

## Commands (run from this folder, or `python3 /path/to/run.py …`)

```bash
python3 run.py doctor                                   # checks ffmpeg, OpenCV face model, fonts
python3 run.py clean VIDEO.mp4 VIDEO.srt -o clean.mp4               # first: fillers, repeated takes, long pauses
python3 run.py auto clean.mp4 clean.srt -o plan.json --format 16:9   # evaluates the video, then a first storyboard
python3 run.py els                                      # every element, what it is for and its fields
python3 run.py check plan.json                          # problems: times outside a beat, unknown icons, parts too close
python3 run.py stills plan.json -o stills               # one still per beat + stills/sheet.jpg: LOOK AT IT
python3 run.py render plan.json -o final.mp4 --budget 240    # resumable: if it prints RESUME, run it again
```

`render` works in 6-second parts kept in `final.mp4.skywork/`; with `--budget N` it stops after N seconds and the same
command continues where it stopped. It ends with `DONE: final.mp4` (H.264, AAC). A 90 s video takes about 7–10 minutes.

## plan.json

```json
{
  "video": "talk.mov", "srt": "talk.srt", "format": "16:9", "captions": true,
  "keys": ["jihada", "degdeg", "dariiq", "guul", "sabar"],
  "catch": ["jihada", "qaldan", "guul"],
  "beats": [
    {"at": 1.6, "end": 9.2, "layout": "box", "theme": "sky", "caption": [["@jihada", "*Jihada* aad u socoto"]],
     "el": {"kind": "duo", "a": ["compass", "Jihada", "@jihada"], "b": ["gauge", "Degdeg", "@degdega"], "badge": ["crown", "@muhiimsan"]},
     "sticker": ["Hadafka", "flag", "@hadafkayga"]},
    {"at": 11.0, "end": 17.2, "layout": "graphics", "theme": "sky", "caption": [["@qof", "Qof *dariiq* ku socda"]],
     "el": {"kind": "road", "t_walk": "@socdo", "walk_end": "@haddii", "t_flag": "@hiigsanayo"}},
    {"at": 17.2, "end": 19.6, "layout": "graphics", "theme": "light", "caption": [["@rabo", "*Degdeg* inuu helo"]],
     "el": {"kind": "gauge", "t_go": "@degdeg"}},
    {"at": 19.6, "end": 23.2, "layout": "graphics", "theme": "dark",
     "caption": [["@nasiib", "Nasiib *xumo*"], ["@dhibaatooyinka", "Dhibaato *weyn*"]]},
    {"at": 23.2, "end": 26.5, "layout": "graphics", "theme": "accent", "caption": [["@dhalinyarada", "*Dhalinyarada* maanta"]],
     "el": {"kind": "hero", "text": "20+", "t": "@labatameeyada"}}
  ]
}
```

- Times are seconds of the footage, or `"@word"` = when that word is said (from the SRT, after the beat starts;
  `"@word+0.3"` shifts it). Every time inside a beat must fall inside it (`check` warns).
- One beat = one sentence or idea (1.5–7 s), no overlaps. Time that no beat covers is the speaker full frame.
- `layout`: `full` (me full frame, subtitles only), `box` (me in the rounded box beside the graphics) and `graphics`
  (graphics only). Beats in a row with the same layout (less than 1.2 s apart) make one part; the box moves in and
  out in 1.35 s, graphics crossfade in 0.55 s. A box part lasts 3 s at least. Let box and graphics take turns. `"box"` picks the box: 16:9 `low` (a wide box at the bottom right),
  `right` (a tall box on the right) or `corner` (in the bottom-right corner); 9:16 `low` (the bottom half), `top` or
  `corner`. Without it the boxes take turns.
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
- `theme`: `sky` (hooks, journeys, goals), `light` (cards, lists, UI), `paper` (statements, warnings), `dark` (1–3
  contrast moments: a problem, a danger), `accent` (one big number). Themes change with a soft crossfade (a planet-rim
  flip to and from dark).
- `caption`: 2–5 words in my language with one `*accent*` word, on the word it says; a second pair replaces the first.
  A beat without `el` shows its captions big in the middle (a statement).
- `el`: the one element that shows what is said (`run.py els` lists them): `card`, `duo`, `tiles`, `rows`, `road`,
  `gauge`, `time`, `stars`, `hero`, `search`, `notify`, `compare`, `flow`, `counter`, `thumbs`, `globe`, `progress`.
  Labels in my words and spelling, 1–3 words.
- `sticker`: `[text, icon, "@word", corner]`, a small pill on the element (corner `tr`, `tl`, `br`, `bl` or `b`).
- `keys`: words the subtitles show in the accent colour (neon on footage, electric on light scenes); `catch`: lines
  with these words use Catch up instead of Wave in.

## The look, in short

Palette: navy #04044A, electric #1951FC (the accent), cornflower #3781FC, sky #00A4FF, neon #00E7FF, ice #CBE9FD, white;
red #FF3B4E only for a ✕ or a warning. On sky scenes text is white with navy accent words; on light and paper scenes
navy with electric accent words. One accent element per frame.
