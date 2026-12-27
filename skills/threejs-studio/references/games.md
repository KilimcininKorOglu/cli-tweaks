# Games

A game keeps state: where the player stands depends on every step before. `play.js` keeps it repeatable all the same. Every step has the same length, random numbers come from a seed, and in a test run a script presses the keys. To show second 12, the game starts again and replays each step up to second 12.

```js
import { createStage, seededRandom } from '/stage.js';
import { createGame } from '/play.js';

let state;
let random;

function reset() {
  random = seededRandom(42);
  state = { x: 0, before: 0, score: 0 };
}

function tick(step, input, time) {
  state.before = state.x;
  state.x += input.axis('ArrowLeft', 'ArrowRight') * 7 * step;
  if (input.pressed('Space')) state.score++;
}

const autopilot = (time) => ({ keys: time % 2 < 1 ? ['ArrowRight'] : ['ArrowLeft'] });

function update(T, { alpha }) {
  player.position.x = THREE.MathUtils.lerp(state.before, state.x, alpha);
}

const game = createGame({ reset, tick, autopilot, target: renderer.domElement });
await createStage({ renderer, scene, camera, update, game, hero: player });
```

## Division of work

- `tick` changes the state and touches no three.js object. `update` reads the state, places the objects and changes nothing.
- `reset` restores everything, the random generator included. A forgotten value makes `--verify` report `same: false`.
- `tick` reads no clock and no `Math.random`. It gets the step length and the step time.
- `alpha` tells how far the frame lies between two steps. Draw between the old and the new position, or motion stutters on a 120 Hz display.
- After a pause of the tab the game skips the lost time instead of computing it all at once.

## Input

| Call                         | Meaning                                                  |
|------------------------------|----------------------------------------------------------|
| `input.held('KeyW')`         | the key is down                                          |
| `input.pressed('Space')`     | the key went down in this step                           |
| `input.axis('KeyA', 'KeyD')` | -1, 0 or 1                                               |
| `input.pointer`              | `x` and `y` from -1 to 1 and `down`, for mouse and touch |

Names are `KeyboardEvent.code`, so WASD stays in place on every keyboard layout. A phone has no keys: give every action a touch way too, such as steering with `pointer.x` or buttons on the page.

## Movement and collision

- Write speeds per second and multiply by `step`.
- For a jump, choose the height `h` and the time `t` to the top. Then `gravity = 2h / t²` and `start speed = 2h / t`.
- Circles, boxes and distances are enough for most games. A fast object can pass a thin wall between two steps: test the path from the old to the new position, or make the wall thicker than `speed * step`.
- Make the hit area of a danger smaller than its picture and the area of a reward larger. Players feel this as fair.
- For stacks, ropes and vehicles use a physics engine. `three/addons/physics/RapierPhysics.js` loads its engine from a CDN, which the studio browser blocks. Ask the user, install `@dimforge/rapier3d-compat` with a fixed version, add it to the import map, and call its `step()` once in every `tick` with the same step length.

## Camera

Let the camera follow with a delay that does not depend on the frame rate. Keep its position in the state and move it in `tick`:

```js
state.cameraX += (state.x - state.cameraX) * (1 - Math.exp(-6 * step));
```

- Look ahead of the player in the direction of movement.
- Shake only for a strong event, for less than 0.3 seconds, and compute it from the time since the event.
- Keep the player and the next danger in the frame at 16:9 and on a vertical phone.

## Feel

- React to a key in the same step. Animation may follow, movement must not wait.
- Give every hit, jump and point an answer in picture and sound.
- Teach by the first ten seconds of play, not by a page of text.
- Raise the difficulty with the distance or the score, through one function that you can plot.
- Put score, start and game over in HTML above the canvas. It stays sharp and readable for a screen reader.
- After a loss, one key starts again at once.

## Test a game

1. **Autopilot.** It reads the state and plays: steer to the free lane, jump before the gap. It also gives a video of the game: `render <scene> --seconds 30 --query "auto=1"`.
2. **Frames.** `shoot <scene> --at 3,10,20 --verify --sheet`. Look at score, collisions and the difficulty later in the game.
3. **Real keys.** `shoot <scene> --live 1,2,4 --keys ArrowRight:600,Space:100`. The keys go down one after the other, and the time of `--live` runs meanwhile.
4. **The end.** Let the autopilot stand still, and check that a loss appears and a new start works.
5. **A person plays.** Only a player can tell whether it is fun, fair and smooth. Say in the report that nobody has played it yet.
