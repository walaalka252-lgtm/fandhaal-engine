# Fandhaal Paper 3D engine

Al Vox-style vintage 3D paper-cutout documentaries from a voice-over (or a talking video) + its SRT.
Every PAPER scene is built as a real 3D paper diorama in Blender (Cycles): aged newspaper sheets with torn edges and curl,
extruded cardboard numbers, printed paper labels, archival-style cutouts with real thickness, warm light with soft
contact shadows. The rendered layers are then animated in 2.5D (true parallax per depth, stop-motion paper moves at
12 fps, rack focus, burnt-red marker ink, grain) and joined with the speaker's parts (Somali subtitles: a cream paper
strip, the spoken word in burnt red), the owner's 10 slow transitions (Dynamic Arc, UI Card Open, Spaceship Beam, Echo Shift, Red White Bars, Fade Scan, Heat Flash,
Vignette Blend, Page Turning II, Black Fade; no sound) and light paper sound effects under the voice. No music.

    python3 run.py doctor                      # installs what it needs (Blender's Python module bpy on Python 3.11)
    python3 run.py doctor --no-blender         # enough for pauses + join (clips made with an AI video model)
    python3 run.py pauses voice.m4a            # the real pauses in the voice (where a cut can go)
    python3 run.py words voice.m4a voice.srt --from 10 --to 21   # when each word is said (speech between the pauses)
    python3 run.py sheet clips/scene-02.mp4 -o s2.jpg            # a clip's frames with their times (when does each label appear?)
    python3 run.py init voice.m4a voice.srt --plan plan.txt -o story.json   # borders move into the real pauses (--no-snap)
    python3 run.py els                         # sets, camera moves, animations, elements
    python3 run.py check story.json
    python3 run.py stills story.json -o stills --draft      # fast layout check (no Blender)
    python3 run.py stills story.json -o stills --scenes 1,2 # the real Blender look
    python3 run.py render story.json -o out.mp4 --budget 540   # repeat while it prints RESUME
    python3 run.py join story.json --clips clips -o out.mp4    # clips made with an AI video model instead

**Sync with the voice** (`join --sync sync.json`): an AI video model never puts a label exactly on its second. For every clip,
find when each label really appears (`sheet`) and when its word is said (`words`), and write the pairs:
`{"3": [[2.10, 23.45], [7.80, 28.90]]}` = in scene 3's clip, the moment 2.10 s lands on 23.45 s of the voice, 7.80 s on 28.90 s.
The join cuts the clip's start, plays the pieces between the moments a little faster or slower (0.75–1.33×) or holds the first
frame, so every label appears on its word; the clip's sound moves with its picture. A muted clip (`--mute`) gets a paper hit
on every synced moment instead of its own sound.

`init` checks every border between two parts against the real pauses of the voice (the audio level, no transcript):
a border moves into the nearest pause of 0.18 s or more (up to 1 s away), else into a short breath (up to 0.6 s away),
so no cut falls inside a word; it prints every border it moved.

Without Blender (doctor could not install it) `render` uses the fast paper backend (the same scenes drawn from their art).
