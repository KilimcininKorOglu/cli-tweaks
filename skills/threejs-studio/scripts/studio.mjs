#!/usr/bin/env node
import { parseArgs, UsageError } from './lib/args.mjs';
import { check } from './lib/check.mjs';
import { openProject } from './lib/project.mjs';
import { render, RENDER_OPTIONS } from './lib/render.mjs';
import { startServer } from './lib/server.mjs';
import { shoot, SHOOT_OPTIONS } from './lib/shoot.mjs';

const HELP = `Usage: node studio.mjs <command> [scene] [options]

check                       report what is installed; installs nothing
shoot [scene]               take pictures and print a JSON report
  --live 2,6,12             seconds after the start, in real time; also measures fps
  --at 4,9.5                exact scene times
  --views                   the hero from five fixed sides, on one sheet
  --reference image.png     put the reference next to the frames on one sheet
  --sheet                   put all frames on one sheet
  --verify                  draw each --at time again on a fresh page and compare
  --loop 20                 compare second 0 with second 20 (needs --at)
  --keys ArrowUp:1500,Space:100   keys and their time in milliseconds
  --click 640,360           click this point first
  --record 12               also record 12 seconds of what the browser shows (webm, no sound)
render [scene] --seconds 20 draw every frame and write an MP4
  --from 0 --fps 60 --crf 16 --silent
serve                       show the scene in your own browser
  --port 4981
All commands: --project folder. shoot and render: --size 1280x720 --query "auto=1" --out path --webgpu --browser path

Exit code: 0 clean, 1 the report shows a problem, 2 wrong command or missing setup, 3 unexpected error.`;

async function serve(root, _words, { port = 4981 }) {
  const server = await startServer(root, port).catch((error) => {
    throw new UsageError(`port ${port} cannot be opened (${error.code}). Pass another one with --port.`);
  });
  process.stdout.write(`${server.origin}/ serves ${root}. Stop it with Ctrl+C.\n`);
  await new Promise((resolve) => process.once('SIGINT', resolve));
  server.close();
  return null;
}

const COMMANDS = {
  check: { options: {}, run: check },
  shoot: { options: SHOOT_OPTIONS, run: shoot },
  render: { options: RENDER_OPTIONS, run: render },
  serve: { options: { port: 'number' }, run: serve },
};

async function main([name, ...rest]) {
  const command = Object.hasOwn(COMMANDS, name ?? '') ? COMMANDS[name] : null;
  if (!command) throw new UsageError(HELP);
  const { options, words } = parseArgs(rest, { ...command.options, project: 'text' });
  const report = await command.run(openProject(options.project ?? process.cwd()), words, options);
  if (!report) return 0;
  process.stdout.write(`${JSON.stringify(report, null, 2)}\n`);
  return report.ok ? 0 : 1;
}

try {
  process.exitCode = await main(process.argv.slice(2));
} catch (error) {
  process.stderr.write(`${error instanceof UsageError ? error.message : error.stack}\n`);
  process.exitCode = error instanceof UsageError ? 2 : 3;
}
