/** A mistake in the command or the setup. The tool prints the message and exits with 2. */
export class UsageError extends Error {}

function toNumber(text, name) {
  const value = Number(text);
  if (text.trim() === '' || !Number.isFinite(value)) throw new UsageError(`--${name}: "${text}" is not a number`);
  return value;
}

function toSize(text, name) {
  const match = /^(\d+)x(\d+)$/.exec(text);
  if (!match) throw new UsageError(`--${name}: write a size such as 1280x720`);
  const [width, height] = [Number(match[1]), Number(match[2])];
  if (width < 16 || height < 16 || width > 7680 || height > 7680) throw new UsageError(`--${name}: each side must be 16 to 7680`);
  return { width, height };
}

const READERS = {
  text: (value) => value,
  number: toNumber,
  numbers: (value, name) => value.split(',').map((part) => toNumber(part, name)),
  size: toSize,
};

function readValue(type, name, value) {
  if (value === undefined || value.startsWith('--')) throw new UsageError(`--${name} needs a value`);
  return READERS[type](value, name);
}

/**
 * Reads `--name value` options and plain words. An unknown option is an error, because a typing mistake
 * would otherwise run the command with a default.
 */
export function parseArgs(argv, spec) {
  const options = {};
  const words = [];
  for (let i = 0; i < argv.length; i++) {
    if (!argv[i].startsWith('--')) {
      words.push(argv[i]);
      continue;
    }
    const name = argv[i].slice(2);
    if (!Object.hasOwn(spec, name)) throw new UsageError(`unknown option --${name}`);
    options[name] = spec[name] === 'flag' ? true : readValue(spec[name], name, argv[++i]);
  }
  return { options, words };
}
