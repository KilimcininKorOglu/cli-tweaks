import * as THREE from 'three';

/**
 * The stage owns the clock, the canvas size and the inspection views of a scene.
 * The scene owns `update(T)`, which places every object from the time alone.
 *
 * URL parameters:
 *   ?t=6.5        freeze the time at 6.5 seconds
 *   ?auto=1       the scene plays itself, with scripted input in a game
 *   ?raw=1        skip the composer, to judge what the post effects add
 *   ?view=front   show only the hero: turntable, front, side, back, top, quarter
 *   ?close=1      move the view close to `closeUp`
 *   ?silhouette=1 show the hero as a black shape on white
 *   ?capture=1    no animation loop: the studio tool asks for each frame
 */

const params = new URLSearchParams(location.search);

function readTime() {
  if (!params.has('t')) return null;
  const value = Number.parseFloat(params.get('t'));
  return Number.isFinite(value) ? value : 0;
}

export const flags = {
  time: readTime(),
  auto: params.has('auto'),
  raw: params.has('raw'),
  view: params.get('view'),
  close: params.has('close'),
  silhouette: params.has('silhouette'),
  capture: params.has('capture'),
};

/** True when input must come from the script, so that a frame can be repeated. */
export const scripted = flags.auto || flags.capture || flags.time !== null;

/** Returns a repeatable random generator (mulberry32) for layout and noise. */
export function seededRandom(seed = 1) {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let mixed = Math.imul(state ^ (state >>> 15), state | 1);
    mixed ^= mixed + Math.imul(mixed ^ (mixed >>> 7), mixed | 61);
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 2 ** 32;
  };
}

function reportErrorsOnPage() {
  const panel = document.createElement('output');
  Object.assign(panel.style, {
    position: 'fixed', inset: '0 0 auto 0', padding: '12px 16px', whiteSpace: 'pre-wrap',
    font: '13px/1.5 ui-monospace, monospace', color: '#fff', background: '#8f1d1d', zIndex: 1000,
  });
  const show = (text) => {
    panel.append(`${text}\n`);
    document.body.append(panel);
  };
  addEventListener('error', (event) => show(event.message));
  addEventListener('unhandledrejection', (event) => show(event.reason?.message ?? String(event.reason)));
}
reportErrorsOnPage();

/** Wall clock until sound starts, then the audio clock, so picture and sound cannot drift apart. */
class Clock {
  #origin = performance.now();
  #audio = null;
  #shift = 0;

  now() {
    if (flags.time !== null) return flags.time;
    if (this.#audio) return this.#audio.currentTime + this.#shift;
    return (performance.now() - this.#origin) / 1000;
  }

  follow(audio) {
    this.#shift = this.now() - audio.currentTime;
    this.#audio = audio;
  }
}

const VIEWS = {
  front: { azimuth: 0, elevation: 6 },
  side: { azimuth: 90, elevation: 6 },
  back: { azimuth: 180, elevation: 6 },
  top: { azimuth: 0, elevation: 84 },
  quarter: { azimuth: 38, elevation: 22 },
};

/** Puts the hero alone in neutral light. Fog, set dressing and post cannot hide a flaw there. */
class Turntable {
  #hero;
  #closeUp;
  #sphere = new THREE.Sphere();
  #box = new THREE.Box3();
  #target = new THREE.Vector3();

  constructor(hero, closeUp) {
    this.#hero = hero;
    this.#closeUp = closeUp;
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(28, 1, 0.01, 1000);
    const key = new THREE.DirectionalLight(0xffffff, 2.4);
    key.position.set(2, 4, 3);
    this.scene.add(key, new THREE.HemisphereLight(0xe6ebf2, 0x44413c, 1.3));
    this.scene.background = new THREE.Color(flags.silhouette ? 0xffffff : 0x63666b);
    if (flags.silhouette) this.scene.overrideMaterial = new THREE.MeshBasicMaterial({ color: 0x000000 });
    this.scene.attach(hero);
  }

  frame(time) {
    this.#box.setFromObject(this.#hero).getBoundingSphere(this.#sphere);
    this.#target.copy(this.#sphere.center);
    if (flags.close && this.#closeUp) this.#closeUp.getWorldPosition(this.#target);
    const { azimuth, elevation } = VIEWS[flags.view] ?? { azimuth: time * 30, elevation: 14 };
    const fit = this.#sphere.radius / Math.sin(THREE.MathUtils.degToRad(this.camera.fov / 2));
    const polar = THREE.MathUtils.degToRad(90 - elevation);
    this.camera.position
      .setFromSphericalCoords(fit * (flags.close ? 0.35 : 1.1), polar, THREE.MathUtils.degToRad(azimuth))
      .add(this.#target);
    this.camera.lookAt(this.#target);
  }
}

const sampler = document.createElement('canvas');
sampler.width = 64;
sampler.height = 36;
const samplerContext = sampler.getContext('2d', { willReadFrequently: true });

/** Measures the canvas. It must run in the same task as the render, before the browser clears the buffer. */
function measureLuma(canvas) {
  samplerContext.drawImage(canvas, 0, 0, sampler.width, sampler.height);
  const { data } = samplerContext.getImageData(0, 0, sampler.width, sampler.height);
  const luma = new Float32Array(data.length / 4);
  for (let i = 0; i < luma.length; i++) {
    luma[i] = (0.2126 * data[i * 4] + 0.7152 * data[i * 4 + 1] + 0.0722 * data[i * 4 + 2]) / 255;
  }
  luma.sort();
  const at = (share) => luma[Math.floor(share * (luma.length - 1))];
  const mean = luma.reduce((sum, value) => sum + value, 0) / luma.length;
  return { mean, dark: at(0.01), bright: at(0.99) };
}

/** Browsers start sound only after a user gesture. The first one starts the score and hands over the clock. */
function startSoundOnGesture(score, clock) {
  const controller = new AbortController();
  const start = async () => {
    controller.abort();
    const audio = new AudioContext();
    await audio.resume();
    clock.follow(audio);
    await score(audio, audio.destination, clock.now());
  };
  for (const type of ['pointerdown', 'keydown']) addEventListener(type, start, { signal: controller.signal });
}

/** Runs the live loop and measures its rate once per second. */
function runLoop(renderer, clock, renderAt, state) {
  let counted = 0;
  let since = performance.now();
  renderer.setAnimationLoop(() => {
    renderAt(clock.now());
    counted++;
    const elapsed = performance.now() - since;
    if (elapsed < 1000) return;
    state.fps = Math.round((counted * 1000) / elapsed);
    counted = 0;
    since = performance.now();
  });
}

/**
 * Starts the scene.
 *
 * @param {object} options
 * @param options.renderer       a WebGLRenderer or a WebGPURenderer
 * @param options.scene          the scene
 * @param options.camera         the perspective camera of the scene
 * @param options.update         `(T, play) => void`; reads the time, never the previous frame
 * @param [options.composer]     an EffectComposer or a RenderPipeline
 * @param [options.hero]         the object that `?view=` shows alone
 * @param [options.closeUp]      the object that `?close=1` looks at, such as a hand
 * @param [options.game]         the result of `createGame` from `play.js`
 * @param [options.score]        `(audio, destination, from) => void`; schedules the sound from scene time `from`
 * @param [options.maxPixelRatio] limits the buffer size on dense displays, 1.5 by default
 */
export async function createStage(options) {
  const { renderer, update, game, score } = options;
  await renderer.init?.();
  const turntable = flags.view && options.hero ? new Turntable(options.hero, options.closeUp) : null;
  const { scene, camera } = turntable ?? options;
  const composer = turntable || flags.raw ? null : options.composer;
  const clock = new Clock();
  const state = { ready: false, time: 0, frames: 0, fps: 0, flags, hasScore: Boolean(score) };
  renderer.info.autoReset = false;

  function resize() {
    const ratio = Math.min(devicePixelRatio, options.maxPixelRatio ?? 1.5);
    for (const target of [renderer, composer]) {
      target?.setPixelRatio?.(ratio);
      target?.setSize?.(innerWidth, innerHeight);
    }
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  }

  function renderAt(time) {
    update(time, game?.advance(time, scripted));
    turntable?.frame(time);
    renderer.info.reset();
    if (composer) composer.render();
    else renderer.render(scene, camera);
    state.time = time;
    state.frames++;
  }

  state.renderAt = renderAt;
  state.probe = (time) => {
    renderAt(time);
    const { render } = renderer.info;
    return { time, luma: measureLuma(renderer.domElement), drawCalls: render.drawCalls ?? render.calls, triangles: render.triangles };
  };
  state.renderAudio = async (from, seconds, sampleRate = 48000) => {
    const audio = new OfflineAudioContext(2, Math.ceil(seconds * sampleRate), sampleRate);
    await score(audio, audio.destination, from);
    return audio.startRendering();
  };
  window.__stage = state;

  resize();
  addEventListener('resize', () => {
    resize();
    if (flags.capture) renderAt(state.time);
  });
  if (score && !scripted) startSoundOnGesture(score, clock);
  await renderer.compileAsync(scene, camera);
  renderAt(clock.now());
  if (!flags.capture) runLoop(renderer, clock, renderAt, state);
  state.ready = true;
  return state;
}
