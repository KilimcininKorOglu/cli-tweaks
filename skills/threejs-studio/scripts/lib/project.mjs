import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { UsageError } from './args.mjs';

const SKILL_DIR = fs.realpathSync(fileURLToPath(new URL('../..', import.meta.url)));

/** True when `target` is `parent` or lies below it. Both paths must be absolute and resolved the same way. */
export function isInside(target, parent) {
  const relative = path.relative(parent, target);
  return relative === '' || (!relative.startsWith(`..${path.sep}`) && relative !== '..' && !path.isAbsolute(relative));
}

function ancestorsOf(directory) {
  const parent = path.dirname(directory);
  return parent === directory ? [directory] : [directory, ...ancestorsOf(parent)];
}

/**
 * Returns the real path of the project folder. The scene server hands out every file below it, so a folder that
 * holds the home directory, this skill or a notes vault is refused.
 */
export function openProject(directory) {
  if (!fs.statSync(directory, { throwIfNoEntry: false })?.isDirectory()) throw new UsageError(`no such folder: ${directory}`);
  const root = fs.realpathSync(directory);
  if (isInside(fs.realpathSync(os.homedir()), root)) throw new UsageError(`${root} contains the home directory. Pass a scene folder with --project.`);
  if (isInside(SKILL_DIR, root)) throw new UsageError(`${root} contains the installed skill. Pass a scene folder with --project.`);
  const vault = ancestorsOf(root).find((folder) => fs.existsSync(path.join(folder, '.obsidian')));
  if (vault) throw new UsageError(`${root} lies in the notes vault ${vault}. Keep the scene outside it.`);
  return root;
}

/** Turns the scene argument into a folder below the project and its URL path. */
export function openScene(root, name = '.') {
  const directory = path.resolve(root, name);
  if (!isInside(directory, root)) throw new UsageError(`the scene must lie inside the project: ${name}`);
  if (!fs.existsSync(path.join(directory, 'index.html'))) throw new UsageError(`no index.html in ${directory}`);
  const relative = path.relative(root, directory).split(path.sep).join('/');
  return { urlPath: relative ? `/${relative}/` : '/', label: relative ? relative.replaceAll('/', '-') : path.basename(root) };
}

/** Creates an output folder and refuses one that leaves the project, also through a symbolic link. */
export function openOutput(root, directory) {
  const target = path.resolve(root, directory);
  const existing = ancestorsOf(target).find((folder) => fs.lstatSync(folder, { throwIfNoEntry: false }));
  const resolved = fs.existsSync(existing) ? fs.realpathSync(existing) : null;
  if (!isInside(target, root) || !resolved || !isInside(resolved, root)) throw new UsageError(`the output must stay inside the project: ${directory}`);
  fs.mkdirSync(target, { recursive: true });
  return target;
}

/** Writes a new file next to the target and renames it, so a reader never sees half a frame. */
export function writeFile(file, data) {
  const partial = path.join(path.dirname(file), `.${process.pid}-${path.basename(file)}`);
  fs.writeFileSync(partial, data, { flag: 'wx' });
  fs.renameSync(partial, file);
}

/** Finds a program in the absolute PATH entries outside the project, so a planted copy in it never runs. */
export function findProgram(name, root) {
  const suffixes = process.platform === 'win32' ? ['.exe'] : [''];
  const folders = (process.env.PATH ?? '').split(path.delimiter).filter((folder) => path.isAbsolute(folder) && !isInside(folder, root));
  const candidates = folders.flatMap((folder) => suffixes.map((suffix) => path.join(folder, name + suffix)));
  return candidates.find((file) => fs.statSync(file, { throwIfNoEntry: false })?.isFile()) ?? null;
}

/** Reads the version of a package in the project's own node_modules, or null. */
export function packageVersion(root, name) {
  const file = path.join(root, 'node_modules', name, 'package.json');
  if (!fs.existsSync(file)) return null;
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8')).version ?? null;
  } catch (error) {
    throw new UsageError(`${file} is damaged (${error.message}). Delete node_modules/${name} and install it again.`);
  }
}
