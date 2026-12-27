/**
 * Fixed-step simulation and input for a game.
 *
 * A game keeps state from one step to the next, so a frame is not a function of the time alone.
 * It stays repeatable because every step has the same length and scripted input depends only on the step time:
 * to show second 12, the game restarts and replays all steps up to second 12.
 */

const LONGEST_CATCH_UP = 0.25;

/** One step of input. `held` and `pressed` take a KeyboardEvent.code, such as `ArrowLeft` or `Space`. */
class Input {
  constructor(keys, before, pointer) {
    this.keys = keys;
    this.before = before;
    this.pointer = pointer;
  }

  held(code) {
    return this.keys.has(code);
  }

  pressed(code) {
    return this.keys.has(code) && !this.before.has(code);
  }

  axis(negative, positive) {
    return Number(this.held(positive)) - Number(this.held(negative));
  }
}

/** Collects keyboard, mouse and touch events between two steps. */
class LiveInput {
  #held = new Set();
  #tapped = new Set();
  #pointer = { x: 0, y: 0, down: false };

  constructor(target) {
    addEventListener('keydown', (event) => {
      if (/^(Arrow|Space)/.test(event.code)) event.preventDefault();
      this.#held.add(event.code);
      this.#tapped.add(event.code);
    });
    addEventListener('keyup', (event) => this.#held.delete(event.code));
    addEventListener('blur', () => {
      this.#held.clear();
      this.#pointer.down = false;
    });
    target.style.touchAction = 'none';
    for (const type of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) {
      target.addEventListener(type, (event) => this.#point(event, target));
    }
  }

  #point(event, target) {
    const box = target.getBoundingClientRect();
    this.#pointer.x = ((event.clientX - box.left) / box.width) * 2 - 1;
    this.#pointer.y = 1 - ((event.clientY - box.top) / box.height) * 2;
    if (event.type === 'pointerdown') this.#pointer.down = true;
    if (event.type === 'pointerup' || event.type === 'pointercancel') this.#pointer.down = false;
  }

  /** A key that went down and up between two steps still counts for one step. */
  take() {
    const keys = new Set([...this.#held, ...this.#tapped]);
    this.#tapped.clear();
    return { keys, pointer: { ...this.#pointer } };
  }
}

/**
 * @param {object} options
 * @param options.reset        puts the whole game state back to the start; reseed the random generator here
 * @param options.tick         `(step, input, time) => void`; advances the state by one step
 * @param [options.autopilot]  `(time) => ({ keys: string[], pointer })`; plays the game in repeatable runs
 * @param [options.step]       seconds per step, 1/60 by default
 * @param [options.target]     the element that receives pointer events, usually the canvas
 */
export function createGame({ reset, tick, autopilot, step = 1 / 60, target = document.body }) {
  const live = new LiveInput(target);
  let steps = 0;
  let skipped = 0;
  let before = new Set();

  function restart() {
    reset();
    steps = 0;
    skipped = 0;
    before = new Set();
  }

  function readInput(time, scripted) {
    const source = scripted ? autopilot?.(time) : live.take();
    const input = new Input(new Set(source?.keys), before, source?.pointer ?? { x: 0, y: 0, down: false });
    before = input.keys;
    return input;
  }

  /** Runs the missing steps and returns how far the frame lies between the last step and the next one. */
  function advance(time, scripted) {
    if (!scripted) {
      const behind = time - skipped - steps * step;
      if (behind > LONGEST_CATCH_UP) skipped += behind - LONGEST_CATCH_UP;
    }
    const played = time - skipped;
    const wanted = Math.floor(played / step + 1e-6);
    if (wanted < steps) restart();
    while (steps < wanted) {
      tick(step, readInput(steps * step, scripted), steps * step);
      steps++;
    }
    return { alpha: Math.min(Math.max(played / step - steps, 0), 1), time: steps * step };
  }

  restart();
  return { advance, restart };
}
