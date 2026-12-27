import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { findProgram, packageVersion } from './project.mjs';

const TESTED_THREE = '0.188';
const INSTALL = 'Ask the user, then run in the project folder: npm install three playwright-core';

const BROWSERS = {
  darwin: () => [path.join('/Applications'), path.join(os.homedir(), 'Applications')].flatMap((folder) => [
    path.join(folder, 'Google Chrome.app/Contents/MacOS/Google Chrome'),
    path.join(folder, 'Microsoft Edge.app/Contents/MacOS/Microsoft Edge'),
  ]),
  win32: () => ['PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'].map((name) => process.env[name]).filter(Boolean).flatMap((folder) => [
    path.join(folder, 'Google/Chrome/Application/chrome.exe'),
    path.join(folder, 'Microsoft/Edge/Application/msedge.exe'),
  ]),
  linux: () => ['/opt/google/chrome/chrome', '/opt/microsoft/msedge/msedge'],
};

function checkNode() {
  const major = Number(process.versions.node.split('.')[0]);
  return { name: 'node', found: process.version, ok: major >= 20, hint: 'Install Node.js 20 or newer from https://nodejs.org' };
}

function checkThree(root) {
  const version = packageVersion(root, 'three');
  const item = { name: 'three', found: version, ok: Boolean(version), hint: INSTALL };
  if (version && !version.startsWith(TESTED_THREE)) item.warning = `the skill was tested with ${TESTED_THREE}; read node_modules/three when an API differs`;
  return item;
}

function checkPlaywright(root) {
  const version = packageVersion(root, 'playwright-core');
  return { name: 'playwright-core', found: version, ok: Boolean(version), hint: INSTALL };
}

function checkBrowser() {
  const found = (BROWSERS[process.platform]?.() ?? []).find((file) => fs.existsSync(file)) ?? null;
  return { name: 'browser', found, ok: Boolean(found), hint: 'Install Google Chrome or Microsoft Edge, or pass a Chromium with --browser' };
}

function checkFfmpeg(root) {
  const found = findProgram('ffmpeg', root);
  return { name: 'ffmpeg', found, ok: Boolean(found), optional: true, hint: 'Only the render command needs it. On macOS: brew install ffmpeg' };
}

/** Looks at the computer and the project. It installs nothing and uses no network. */
export function check(root) {
  const items = [checkNode(), checkThree(root), checkPlaywright(root), checkBrowser(), checkFfmpeg(root)];
  const parts = items.map(({ hint, ...item }) => (item.ok ? item : { ...item, hint }));
  return { ok: parts.every((item) => item.ok || item.optional), project: root, parts };
}
