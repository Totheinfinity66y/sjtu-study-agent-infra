import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2).filter(Boolean);
const open = args.includes('--open');
const positional = args.filter(arg => arg !== '--open');
if (positional.length > 1 || positional.some(arg => arg.startsWith('--'))) {
  console.error('Usage: node render.mjs [input.md] [--open]');
  process.exit(2);
}
const input = positional[0]
  ? path.resolve(positional[0])
  : path.join(root, 'vault', '10-Mindmaps', '资料库整理流程.md');
if (!fs.existsSync(input) || !fs.statSync(input).isFile() || path.extname(input).toLowerCase() !== '.md') {
  console.error(`Expected an existing Markdown file: ${input}`);
  process.exit(2);
}
const cli = path.join(root, 'tools', 'node_modules', '@markmap', 'cli', 'dist', 'cli.js');
if (!fs.existsSync(cli)) {
  console.error('Markmap is missing. Restore dependencies with npm ci --prefix ai-workflows/tools.');
  process.exit(2);
}
const outputDir = path.join(root, 'vault', '20-Exports');
fs.mkdirSync(outputDir, { recursive: true });
const base = path.basename(input, '.md');
let name = base;
for (let suffix = 2; ['html', 'svg', 'png'].some(ext => fs.existsSync(path.join(outputDir, `${name}.${ext}`))); suffix++) {
  name = `${base}-${suffix}`;
}
const results = [];
for (const format of ['html', 'svg', 'png']) {
  const output = path.join(outputDir, `${name}.${format}`);
  const options = [cli, input, '--output', output];
  if (format !== 'html') options.push(`--${format}`);
  if (format !== 'html' || !open) options.push('--no-open');
  const result = spawnSync(process.execPath, options, {
    encoding: 'utf8', windowsHide: true, maxBuffer: 10 * 1024 * 1024,
  });
  if (result.error || result.status !== 0 || !fs.existsSync(output) || fs.statSync(output).size === 0) {
    console.error(result.error?.message || result.stderr || result.stdout || `Export failed: ${format}`);
    process.exit(result.status || 1);
  }
  results.push({ format, path: output, bytes: fs.statSync(output).size });
}
console.log(JSON.stringify({ input, createdAt: new Date().toISOString(), outputs: results }, null, 2));
