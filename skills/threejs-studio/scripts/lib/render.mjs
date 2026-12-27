import { spawn } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs';
import path from 'node:path';
import { UsageError } from './args.mjs';
import { buildQuery, createLog, launchBrowser, openStage } from './browser.mjs';
import { findProgram, openOutput, openScene } from './project.mjs';
import { startServer } from './server.mjs';

export const RENDER_OPTIONS = {
  seconds: 'number', from: 'number', fps: 'number', size: 'size', crf: 'number', query: 'text', out: 'text', silent: 'flag',
  webgpu: 'flag', browser: 'text',
};

/** Counts pairs of opposite brightness changes of 10 % or more inside one second, for the whole picture. */
export function worstFlashRate(luma, fps) {
  const turns = [];
  let extreme = luma[0];
  let direction = 0;
  luma.forEach((value, frame) => {
    const change = value - extreme;
    if (Math.sign(change) === direction) extreme = value;
    else if (Math.abs(change) >= 0.1 && Math.min(value, extreme) < 0.8) {
      turns.push(frame);
      direction = Math.sign(change);
      extreme = value;
    } else if (direction === 0 && Math.abs(change) >= 0.1) extreme = value;
  });
  const perSecond = turns.map((start) => turns.filter((frame) => frame >= start && frame < start + fps).length);
  return Math.floor(Math.max(0, ...perSecond) / 2);
}

/** Renders the score faster than real time and returns a 16-bit WAV file with its level. */
async function encodeScore([from, seconds]) {
  const buffer = await window.__stage.renderAudio(from, seconds);
  const [left, right] = [buffer.getChannelData(0), buffer.getChannelData(1)];
  const view = new DataView(new ArrayBuffer(44 + buffer.length * 4));
  const text = (offset, value) => [...value].forEach((letter, i) => view.setUint8(offset + i, letter.charCodeAt(0)));
  text(0, 'RIFF'); text(8, 'WAVEfmt '); text(36, 'data');
  view.setUint32(4, view.byteLength - 8, true);
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 2, true);
  view.setUint32(24, buffer.sampleRate, true);
  view.setUint32(28, buffer.sampleRate * 4, true);
  view.setUint16(32, 4, true);
  view.setUint16(34, 16, true);
  view.setUint32(40, buffer.length * 4, true);
  let peak = 0;
  let power = 0;
  const put = (sample, offset) => {
    peak = Math.max(peak, Math.abs(sample));
    power += sample * sample;
    view.setInt16(offset, Math.max(-1, Math.min(1, sample)) * 32767, true);
  };
  for (let i = 0; i < buffer.length; i++) {
    put(left[i], 44 + i * 4);
    put(right[i], 46 + i * 4);
  }
  const url = await new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.readAsDataURL(new Blob([view]));
  });
  return { base64: url.slice(url.indexOf(',') + 1), peak, rms: Math.sqrt(power / (buffer.length * 2)) };
}

function ffmpegArguments({ fps, crf, sound, file }) {
  const input = ['-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', 'pipe:0'];
  const audio = sound ? ['-i', sound, '-c:a', 'aac', '-b:a', '256k'] : ['-an'];
  return ['-v', 'error', '-y', ...input, ...audio,
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', String(crf),
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-movflags', '+faststart', '-f', 'mp4', file];
}

/** Starts ffmpeg and returns functions to feed frames and to finish the file. */
function startEncoder(program, options) {
  const process = spawn(program, ffmpegArguments(options), { stdio: ['pipe', 'ignore', 'pipe'] });
  let messages = '';
  process.stderr.on('data', (chunk) => { messages += chunk; });
  process.stdin.on('error', () => {});
  const closed = once(process, 'close');
  return {
    async write(frame) {
      if (process.exitCode !== null) throw new Error(`ffmpeg stopped: ${messages}`);
      if (!process.stdin.write(frame)) await Promise.race([once(process.stdin, 'drain'), closed]);
    },
    async finish() {
      process.stdin.end();
      const [code] = await closed;
      if (code !== 0) throw new Error(`ffmpeg failed: ${messages}`);
    },
    stop: () => process.kill('SIGKILL'),
  };
}

function readPlan(given) {
  const plan = { from: 0, fps: 60, crf: 16, size: { width: 1920, height: 1080 }, ...given };
  if (!(plan.seconds > 0)) throw new UsageError('--seconds is required, for example --seconds 20');
  if (!Number.isInteger(plan.fps) || plan.fps < 1 || plan.fps > 240) throw new UsageError('--fps must be a whole number from 1 to 240');
  if (plan.crf < 0 || plan.crf > 51) throw new UsageError('--crf must be 0 to 51; a lower value keeps more detail');
  if (plan.size.width % 2 || plan.size.height % 2) throw new UsageError('--size: both sides must be even for an MP4');
  return { ...plan, total: Math.round(plan.seconds * plan.fps) };
}

async function renderSound(page, plan, file) {
  const hasScore = await page.evaluate(() => window.__stage.hasScore);
  if (plan.silent || !hasScore) return null;
  const { base64, peak, rms } = await page.evaluate(encodeScore, [plan.from, plan.seconds]);
  fs.writeFileSync(file, Buffer.from(base64, 'base64'), { flag: 'wx' });
  return { peak, rms, clipped: peak > 1 };
}

async function renderFrames(page, plan, encoder) {
  const luma = [];
  // Chrome's fast PNG mode is lossless too and takes a fraction of the time of page.screenshot().
  const session = await page.context().newCDPSession(page);
  const capture = async () => Buffer.from((await session.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64');
  for (let frame = 0; frame < plan.total; frame++) {
    const probe = await page.evaluate((T) => window.__stage.probe(T), plan.from + frame / plan.fps);
    luma.push(probe.luma.mean);
    await encoder.write(await capture());
    if (frame % Math.max(1, Math.floor(plan.total / 10)) === 0) process.stderr.write(`frame ${frame} of ${plan.total}\n`);
  }
  return luma;
}

function openTarget(root, name) {
  const target = path.resolve(root, name);
  if (path.extname(target) !== '.mp4') throw new UsageError('--out must end with .mp4');
  return { target, folder: openOutput(root, path.dirname(target)) };
}

function requireFfmpeg(root) {
  const program = findProgram('ffmpeg', root);
  if (!program) throw new UsageError('ffmpeg is not installed. Ask the user to install it, for example with: brew install ffmpeg');
  return program;
}

/** Draws every frame at its exact time, so a slow computer gives the same smooth video as a fast one. */
export async function render(root, words, given) {
  const plan = readPlan(given);
  const program = requireFfmpeg(root);
  const scene = openScene(root, words[0]);
  const { target, folder } = openTarget(root, plan.out ?? path.join('renders', `${scene.label}.mp4`));
  const partial = path.join(folder, `.${process.pid}-video`);
  const soundFile = path.join(folder, `.${process.pid}-sound`);
  const log = createLog();
  const started = performance.now();
  const server = await startServer(root);
  let browser;
  let encoder;
  try {
    browser = await launchBrowser(root, plan);
    const { page } = await openStage(browser, server.origin, scene, buildQuery(plan.query, { capture: 1 }), plan.size, log);
    const sound = await renderSound(page, plan, soundFile);
    encoder = startEncoder(program, { ...plan, sound: sound && soundFile, file: partial });
    const luma = await renderFrames(page, plan, encoder);
    await encoder.finish();
    fs.renameSync(partial, target);
    const flashes = worstFlashRate(luma, plan.fps);
    return {
      ok: log.clean() && flashes <= 3 && !sound?.clipped,
      video: path.relative(root, target).split(path.sep).join('/'), frames: plan.total, fps: plan.fps,
      size: `${plan.size.width}x${plan.size.height}`, sound, flashesPerSecond: flashes,
      minutes: Number(((performance.now() - started) / 60000).toFixed(2)), ...log.report(),
    };
  } finally {
    encoder?.stop();
    await browser?.close();
    server.close();
    for (const file of [partial, soundFile]) fs.rmSync(file, { force: true });
  }
}
