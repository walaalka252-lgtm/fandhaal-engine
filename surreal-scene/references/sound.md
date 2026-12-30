# Sound: narration, quiet, silence

People hear that something is wrong before they see it. Here that means less sound, not more.

## 1. Voice first
The voice sets the times, so get it before you fix the shot lengths.
- **Own recording:** any format works. Find the pauses and move the shots to them:
  `ffmpeg -hide_banner -i voice.wav -af silencedetect=noise=-35dB:d=0.25 -f null -`
  For the time of every word use Whisper if it is installed (`whisper voice.wav --word_timestamps True --output_format json`). Update the times in `shotplan.md`.
- **AI voice:** use the tool the user already has (they may need to make the file themselves). Ask for a calm, near voice, slower than normal, without drama. Never imitate a real person's voice. Say in `credits.md` that the voice is AI.
- **No voice:** the narration goes into the captions file.

```cpp
film.sound = [&](Mix& m) {
  m.voice(load("assets/voice.wav").level(-18), .8f);                        // start time in seconds
  m.add(hush::hum(film.seconds(), 50), 0);                                  // sound, time, gain 1 = normal, pan -1..1
  m.add(hush::drone(9, 31), film.start("room") + when - 1);                 // comes in under the reveal
};
```
Effects and music go down by themselves while the voice speaks. `film sound out.wav` prints how far they sit below the voice and says TOO LOUD if they are not at least 8 dB under it.

## 2. Quiet sounds
| What | Call |
|---|---|
| a room, a fridge, tubes, an empty house | `hush::hum(seconds, 50)`; 60 in America |
| one low tone that breathes | `hush::drone(seconds, root, dark)`; root 26 deep .. 38, dark 0 open .. 1 |
| the sea, near | `hush::waves(seconds, every)` |
| a field in summer | `hush::insects(seconds)` |
| a clock in the next room | `hush::clock(seconds)` |
| outside, winter, high places | `sfx::wind(seconds, .4f)` |
| a drop, paper, a switch, steps | `sfx::waterDrop()`, `sfx::paper()`, `sfx::tick()`, `sfx::thump(.2f)` |

All of them are made in code, so there are no licences to care about. Use a new `seed` for every repeat. Real recordings also work: `load("fridge.wav").level(-34)`. Take them from free libraries (Freesound CC0) and note the licence. A real recording of the real place is the best sound this style can have.

Shape a sound: `.gain() .fade(in, out) .lowpass(hz) .highpass(hz) .pitch(ratio) .reverb(size, wet) .cut(from, to) .reverse()`.

## 3. The sound of the reveal
Choose one, never two:
- **A sound stops.** The clock, the insects, the fridge. End it one second before the frame opens: `hush::clock(when - 1)`. This is the strongest one.
- **A sound arrives that belongs to the other place.** Waves in a kitchen, very quiet, before we see why.
- **One low tone** comes in over three seconds and stays under the last picture.
- **Nothing.** The room goes on as if nothing had happened.

No hit, no riser, no whoosh, no reversed cymbal, no choir.

## 4. Music
Usually none. If the user wants it: `tune::pad(seconds, root, mood)` very low, or a single instrument that they bring. It ends before the last picture, not with it. Music from the user: ask where it comes from and whether they may use it on YouTube.

## 5. Taste
- You cannot hear the result. Check the printed numbers, look at a spectrogram if something seems off (`ffmpeg -i out.wav -lavfi showspectrumpic a.png`), and ask the user to listen with headphones.
- `render` lifts the whole film to about -14 LUFS. In a very quiet film without a voice that makes the room loud. Then render with `--silent` and add the sound yourself: `ffmpeg -i out.mp4 -i out.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -af loudnorm=I=-22:TP=-2:LRA=12 -ar 48000 film.mp4`
- Never complete digital silence: a very quiet `hum` goes through the whole film, or it sounds like an error.
- Two layers are enough. Low tones under 60 Hz are lost on phones: `drone` has upper tones for them.
- The last sound ends two seconds after the last movement.
