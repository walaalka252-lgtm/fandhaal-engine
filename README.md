# Hal-abuur Apple Glass Film engine (1.0)

Renders the **Apple Glass Film** edit of a talking-head video from the footage, its SRT and a small `plan.json`.
Warm off-white paper, black ink, one orange accent and iOS-26 glass. The speaker is **full frame** (a glass UI card sits
beside the shoulder: an icon, a title and one line of explanation), or **beside a paper card** (16:9: the speaker moves
left into the light and a warm paper card slides in from the dark right side; 9:16: a paper panel slides down over the
top half and the speaker sits in the bottom half), or steps back for **graphics only on paper** (the footage zooms into
a card and a dot on one continuous move, and grows back the same way). On the paper: the key word in a very wide black
grotesque that rises from a mask line, and one element that shows what is said (a compass to the goal, a route a person
walks, a speed gauge, people with their ages, tiles, a ✕ on a wrong thing, a warning, the right road, an idea, a clock,
steps to success, a long road), each with one clear sentence in the speaker's words. Everything arrives softly (fade +
rise + gentle scale, staggered) and leaves the same way. Subtitles: CapCut **Cloud Breath** (the line builds letter by
letter with a soft breath ahead of it), key words orange. The voice is normalised to −14 LUFS; no music, no sound effects.

Needs only what a normal Python sandbox has: Python 3.9+, numpy, Pillow, OpenCV (4.8+ runs the face model itself;
without it the camera keeps the centre of the frame) and ffmpeg. Fonts and the face model are in `assets/`.

## Commands (run from this folder, or `python3 /path/to/run.py …`)

```bash
python3 run.py doctor                                  # checks ffmpeg, OpenCV face model, fonts
python3 run.py clean VIDEO.mp4 VIDEO.srt -o clean.mp4               # first: fillers, repeated takes, long pauses
python3 run.py auto clean.mp4 clean.srt -o plan.json --format 9:16   # evaluates the video, then a first storyboard
python3 run.py els                                     # every element, what it is for and its fields
python3 run.py check plan.json                         # problems: times outside a beat, unknown icons, parts too close
python3 run.py stills plan.json -o stills              # one still per beat + stills/sheet.jpg: LOOK AT IT
python3 run.py render plan.json -o final.mp4 --budget 240   # resumable: if it prints RESUME, run it again
```

`render` works in 6-second parts kept in `final.mp4.agfwork/`; with `--budget N` it stops after N seconds and the same
command continues where it stopped. It ends with `DONE: final.mp4` (H.264, AAC). A 60 s video takes about 4–6 minutes.

## plan.json

```json
{
  "video": "IMG_1234.MOV", "srt": "IMG_1234.srt", "format": "9:16", "captions": true,
  "keys": ["jihada", "degdeg", "dariiq", "guul"],
  "beats": [
    {"at": 0.4, "end": 1.9, "layout": "full",
     "el": {"kind": "card", "icon": "compass", "title": "Jihadaada", "sub": "Ogow halka aad u socoto", "t": "@muhiim", "side": "R"}},
    {"at": 2.0, "end": 8.9, "layout": "side", "hero": [["@jihada", "JIHADA"]],
     "el": {"kind": "compass", "goal": "Hadafkaaga", "t_goal": "@hadafkayga", "card": ["Jihada ayaa ka muhiimsan", "xawaaraha aad ku socoto"], "t_card": "@degdega"}},
    {"at": 11.1, "end": 17.2, "layout": "paper", "hero": [["@dariiq", "DARIIQ"]],
     "el": {"kind": "route", "start": "Adiga", "goal": "Hadafka", "caption": "Qof jid ku socda oo hadaf hiigsanaya", "t_draw": "@socdo", "t_goal": "@hiigsanayo"}},
    {"at": 17.4, "end": 22.1, "layout": "paper", "hero": [["@degdeg", "DEGDEG"]],
     "el": {"kind": "gauge", "mode": "fast", "t_go": "@degdeg", "card": ["Inaad wax degdeg ku hesho", "Waa dhibaato weyn"], "t_card": "@nasiib"}},
    {"at": 39.3, "end": 41.9, "layout": "full",
     "el": {"kind": "compare", "rows": [["x", "Jid qaldan", "Degdeg"], ["check", "Jid sax", "Tartiib"]], "t": "@qaldan", "side": "R"}}
  ]
}
```

- Times are seconds of the footage, or `"@word"` = when that word is said (from the SRT, after the beat starts;
  `"@word+0.3"` shifts it). Every time inside an element must fall inside its beat (`check` warns).
- One beat = one sentence or idea (1.6–7 s), no overlaps. Between the parts the speaker is full frame.
- `layout`: `full` (the speaker full frame; `el` = `card`, `compare` or `routecard`, placed beside the shoulder with
  `"side": "L"` or `"R"`; no hero words), `side` (1–3 beats in a row) and `paper` (1–3 beats in a row). Beats in a row
  with the same layout (less than 1.2 s apart) make one part; the moves between parts are eased (side 1.25 s, paper 1.2 s
  continuous zoom). Let side and paper take turns.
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
- `hero`: the key word(s) of the beat in the wide black grotesque, on the paper only: `[["@word", "WORD"]]`, a second
  pair replaces the first on its word, `[..., "orange"]` for a number. 12 letters at most.
- `keys`: the key words the subtitles show in orange. `"captions": false` turns the subtitles off; no sound effects (`"sfx": true` would add soft UI sounds; templates keep them off).

## Elements (`run.py els` prints them all with an example)

compass · route · gauge · people · tiles · stamp · warn · photo · idea · clock · steps · long · card · compare · routecard

Icons: compass, bulb, bolt, check, x, warning, flag, pin, person, coins, trophy, book, briefcase, star, badge, crown,
clock, fork, wallet, arrow, down, ff, dot.

## How to make a good plan

1. Start from `auto`: it evaluates the video (short or long, the pauses), places the parts on the pauses with the right
   full-frame lengths, cuts their SRT lines into phrases and puts the layouts in turn with placeholder cards.
2. Read every sentence like an editor: what is said **here**? Give it the one element that shows it (direction or a goal
   → compass, a way to a goal → route, speed → gauge, people → people, a list of things → tiles, a wrong thing → stamp,
   danger → warn, the right way → photo, understanding → idea, time or patience → clock, success step by step → steps,
   long → long, one clear sentence → card), with the speaker's own words for every text (titles 1–4 words, the line under
   them up to about 6 words, their spelling) and every motion on its word (`"@word"`). Say it plainly: a viewer must
   understand the card without the sound.
3. `check`, then `stills` and look at `stills/sheet.jpg`; fix and repeat; then `render`.
