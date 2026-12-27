# Video

```bash
node <skill>/scripts/studio.mjs render <scene> --seconds 20 --size 1920x1080 --fps 60
```

`render` asks the scene for each frame at its exact time and sends it to ffmpeg. A slow computer takes longer but gives the same smooth video. `shoot --record` is different: it films what the browser manages to show and is only for checking.

| Option      | Default               | Meaning                                                    |
|-------------|-----------------------|------------------------------------------------------------|
| `--seconds` | required              | length                                                     |
| `--from`    | 0                     | scene time of the first frame                              |
| `--size`    | 1920x1080             | even numbers; 1080x1920 for vertical, 1080x1080 for square |
| `--fps`     | 60                    | 24 or 30 for a film look                                   |
| `--crf`     | 16                    | quality; lower keeps more detail and gives a larger file   |
| `--query`   | none                  | scene parameters, such as `auto=1`                         |
| `--out`     | `renders/<scene>.mp4` | must stay inside the project                               |
| `--silent`  | off                   | leaves the score out                                       |

The result is H.264 with 4:2:0 color, which plays everywhere. Text and other HTML on the page are part of the picture.

A short test on an Apple M1 Max needed about 0.13 seconds per 1080p frame. Render two seconds first, look at a frame of the file, and calculate the full time from `minutes` before a long run.

## Rules

- Everything that moves reads `T`. CSS animations, `Date.now()`, `setTimeout` and `<video>` run in real time and break a rendered video.
- The camera sees less at the sides in a vertical picture, because the field of view is vertical. Frame it again for each format.
- Look at frames of the final format, not only at 1280x720: `shoot --size 1080x1920 --at 2,6`.

## A loop without a seam

The last frame must lead into the first one. Let every motion finish whole cycles in the loop time:

```js
const phase = (T % LOOP) / LOOP;            // 0 to 1
object.rotation.y = phase * Math.PI * 2;    // one full turn
object.position.y = 0.1 * Math.sin(phase * Math.PI * 2 * 3); // three full waves
```

- Round the frequency of every wave to whole cycles per loop. The water in `look.md` does this.
- Take noise from a circle, `noise(cos(phase * TAU), sin(phase * TAU))`, and not from a line.
- `shoot --at 0 --loop 20` compares second 0 with second 20. A scene that uses `T % LOOP` always passes this test, so also look at the frames just before and just after the seam: `--at 19.9,19.95,20,20.05`.
- Render exactly `LOOP` seconds. One more frame would show the first picture twice.
- Sound must loop too: a tone that rings over the end is cut there.

## Sound

Pass `score` to `createStage`. It schedules the sound with Web Audio, and the same function serves the live page and the video:

```js
function score(audio, destination, from) {
  // `from` is the scene time at audio.currentTime. An event at scene time s starts here:
  const when = (s) => audio.currentTime + s - from;
  for (let beat = Math.ceil(from / 2); beat < 60; beat++) {
    const start = when(beat * 2);
    const bell = new OscillatorNode(audio, { frequency: 660 });
    const envelope = new GainNode(audio, { gain: 0 });
    envelope.gain.setValueAtTime(0.25, start);
    envelope.gain.exponentialRampToValueAtTime(0.001, start + 1.5);
    bell.connect(envelope).connect(destination);
    bell.start(start);
    bell.stop(start + 1.6);
  }
}
```

- On the live page the first click or key starts the sound, because browsers require a gesture. From then on the picture follows the audio clock.
- `render` computes the sound without a speaker and adds it to the file. The report holds `peak` and `rms`. `clipped: true` means distortion: lower the gain.
- Numbers show level and clipping. They do not show tone, balance or whether a hit lands on the right picture. Write "sound not heard" in `BRIEF.md` until a person listened.

## Flashing light

Bright full-screen flashes can trigger a seizure. Allow at most three per second, and no flashes of saturated red. `render` counts large brightness changes of the whole picture as `flashesPerSecond` and sets `ok` to false above three. It does not see a flash in one corner, or red: look for those yourself.
