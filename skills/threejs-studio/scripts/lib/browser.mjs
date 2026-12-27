import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { UsageError } from './args.mjs';
import { isInside } from './project.mjs';

const TEXT_LIMIT = 600;

/** Loads playwright-core from the project alone. Node would also accept a copy from a parent folder or NODE_PATH. */
async function loadPlaywright(root) {
  const folder = path.join(root, 'node_modules', 'playwright-core');
  const entry = path.join(folder, 'index.mjs');
  if (!fs.existsSync(entry) || !isInside(fs.realpathSync(entry), root)) {
    throw new UsageError(`playwright-core is not installed in ${root}. Ask the user, then run: npm install three playwright-core`);
  }
  // Its WebSocket library looks for these optional native modules outside the project too.
  process.env.WS_NO_BUFFER_UTIL = '1';
  process.env.WS_NO_UTF_8_VALIDATE = '1';
  return import(pathToFileURL(entry).href);
}

function launchArguments(webgpu) {
  const list = [
    '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--autoplay-policy=no-user-gesture-required',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
    '--webrtc-ip-handling-policy=disable_non_proxied_udp',
  ];
  if (process.platform === 'darwin') list.push('--use-angle=metal');
  if (webgpu) list.push('--enable-unsafe-webgpu');
  if (webgpu && process.platform === 'linux') list.push('--enable-features=Vulkan');
  return list;
}

/** Starts an installed Chrome or Edge without a window. It downloads no browser. */
export async function launchBrowser(root, { browser, webgpu }) {
  const { chromium } = await loadPlaywright(root);
  const choices = browser ? [{ executablePath: browser }] : [{ channel: 'chrome' }, { channel: 'msedge' }];
  const failures = [];
  for (const choice of choices) {
    try {
      return await chromium.launch({ ...choice, headless: true, args: launchArguments(webgpu) });
    } catch (error) {
      failures.push(`${choice.channel ?? choice.executablePath}: ${error.message.split('\n')[0]}`);
    }
  }
  throw new UsageError(`no browser started. Install Chrome or Edge, or pass a Chromium with --browser.\n${failures.join('\n')}`);
}

/** Collects what the page says about itself. */
export function createLog() {
  const lists = { consoleErrors: new Set(), consoleWarnings: new Set(), pageErrors: new Set(), failedRequests: new Set() };
  return {
    add: (list, text) => lists[list].add(String(text).slice(0, TEXT_LIMIT)),
    clean: () => !lists.consoleErrors.size && !lists.pageErrors.size && !lists.failedRequests.size,
    report: () => Object.fromEntries(Object.entries(lists).map(([name, texts]) => [name, [...texts]])),
  };
}

function watch(page, log) {
  page.on('console', (message) => {
    if (message.type() === 'error') log.add('consoleErrors', message.text());
    if (message.type() === 'warning') log.add('consoleWarnings', message.text());
  });
  page.on('pageerror', (error) => log.add('pageErrors', error.stack ?? error.message));
  page.on('requestfailed', (request) => log.add('failedRequests', `${request.url()} ${request.failure()?.errorText ?? ''}`));
  page.on('response', (response) => {
    if (response.status() >= 400) log.add('failedRequests', `${response.url()} HTTP ${response.status()}`);
  });
}

function removeWebRtc() {
  for (const name of Object.getOwnPropertyNames(globalThis)) {
    if (/^(webkit)?RTC/.test(name)) delete globalThis[name];
  }
}

/** Opens a page that reaches only `origin`. Requests to any other address end here and show in the report. */
export async function openPage(browser, origin, size, log, recordTo) {
  const context = await browser.newContext({
    viewport: size,
    deviceScaleFactor: 1,
    ...(recordTo && { recordVideo: { dir: recordTo, size } }),
  });
  await context.addInitScript(removeWebRtc);
  await context.route((url) => url.origin !== origin && url.protocol.startsWith('http'), (route) => route.abort('blockedbyclient'));
  await context.routeWebSocket(/.*/, (socket) => {
    log.add('failedRequests', `${socket.url()} WebSocket blocked`);
    socket.close();
  });
  const page = await context.newPage();
  watch(page, log);
  return { page, close: () => context.close() };
}

/** Waits up to 30 seconds for the first frame. After a page error two more seconds are enough to know. */
async function waitUntilReady(page, failed) {
  const isReady = (timeout) => page.waitForFunction(() => window.__stage?.ready, null, { timeout }).then(() => true, () => false);
  return await Promise.race([isReady(30000), failed.then(() => null)]) ?? isReady(2000);
}

/** Opens a scene and waits until its stage has drawn the first frame. */
export async function openStage(browser, origin, scene, query, size, log) {
  const opened = await openPage(browser, origin, size, log);
  const failed = new Promise((resolve) => { opened.page.once('pageerror', resolve); });
  await opened.page.goto(`${origin}${scene.urlPath}?${query}`, { waitUntil: 'load', timeout: 60000 });
  if (await waitUntilReady(opened.page, failed)) return opened;
  const { pageErrors, consoleErrors, failedRequests } = log.report();
  const reasons = [...pageErrors, ...consoleErrors, ...failedRequests].join('\n') || 'It must start with createStage from stage.js.';
  throw new UsageError(`the scene did not become ready. The text below comes from the scene.\n${reasons}`);
}

/** Builds the query of a scene URL from the user's text and the parameters of this run. */
export function buildQuery(text = '', extra = {}) {
  const query = new URLSearchParams(text.replace(/^\?/, ''));
  for (const [name, value] of Object.entries(extra)) query.set(name, String(value));
  return query.toString();
}
