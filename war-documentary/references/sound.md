# Sound: voice, effects, music

## 1. Voice first
The voice sets the times, so get it before you fix the shot lengths.
- **Own recording:** any format works. Find the pauses and move the shots to them:
  `ffmpeg -hide_banner -i voice.wav -af silencedetect=noise=-35dB:d=0.25 -f null -`
  For the time of every word use Whisper if it is installed (`whisper voice.wav --word_timestamps True --output_format json`). Update the times in `shotplan.md`.
- **AI voice:** use the tool the user already has (they may need to make the file themselves). Never imitate a real person's voice. Say in `credits.md` that the voice is AI.
- **No voice:** captions carry the text. Effects and music may then be a bit louder.

```cpp
film.sound = [&](Mix& m) {
  m.voice(load("assets/voice.wav").level(-18), .2f);                        // start time in seconds
  m.music(tune::pad(film.seconds(), 36, 1), 0);                            // or load("assets/music.mp3").level(-24)
  m.add(sfx::thump(), film.start("the map") + .35f);                          // sound, time, gain 1 = normal, pan -1..1
};
```
Effects and music go down by themselves while the voice speaks. `film sound out.wav` prints how far they sit below the voice and says TOO LOUD if they are not at least 8 dB under it.

## 2. Effects
All of them are made in code, so there are no licences to care about. Write `sfx::` in front of every call. Useful gains are .6 to 1.4. Use a new `seed` for every repeat, or they sound like a machine gun.

| Moment | Call |
|---|---|
| a cut to a new place, a heavy fact | `thump(strength, pitch, seed)`, `subDrop()` |
| the turn is coming | `riser(3)`, then silence |
| place and date are typed | `typeLine(letters, seconds)`, `carriageBell()` |
| signature, order, map work | `pencil(seconds)`, `stamp(strength, pitch, seed)`, `paper()`, `pageTurn()` |
| press photo, evidence | `shutter()` |
| pins, small metal | `tick(pitch)` |
| tension, one person | `heartbeat(beats, bpm)`, `waterDrop()` |
| rack focus, slow slide | `whoosh(1.4f)` at gain .3 |
| places and moods | `wind(seconds)`, `roomTone(seconds)` |

A frozen world needs a living sound: far wind, a room, a clock, an engine far away. The picture stands still and the sound goes on, and that is what makes it uneasy. Never use gunshots, screams or alarms as entertainment. One distant dull `thump` under a pause is enough.

Real recordings also work: `load("door.wav").level(-22)`. Take them from free libraries (Freesound CC0, BBC Sound Effects only under its own terms) and note the licence.

Shape a sound: `.gain() .fade(in, out) .lowpass(hz) .highpass(hz) .pitch(ratio) .reverb(size, wet) .cut(from, to) .reverse()`.

## 3. Music
`tune::groove(bpm, bars, root, mood, seed)` is a quiet bass, brushes and piano. Mood 0 curious, 1 tense, 2 warm, 3 playful; root is a MIDI note, 36 to 43 sits well. `tune::pad(seconds, root, mood)` holds long chords and suits this style best: root 34 to 38, mood 1. Choose the tempo so that cuts fall on beats: at 96 bpm a beat is 0.625 s. Music from the user: ask where it comes from and whether they may use it on YouTube.

## 4. Taste
- You cannot hear the result. Check the printed numbers, look at a spectrogram if something seems off (`ffmpeg -i out.wav -lavfi showspectrumpic a.png`), and ask the user to listen.
- A few good sounds beat many. Two or three per shot, and one of them leads.
- The sound starts on the frame where the thing happens; a whoosh starts earlier and peaks on the hit.
- Leave one moment of silence before the most important picture.
- Put a very quiet `roomTone` under the whole film, then silence never sounds like an error.
- The last sound ends naturally. Do not cut it off.
