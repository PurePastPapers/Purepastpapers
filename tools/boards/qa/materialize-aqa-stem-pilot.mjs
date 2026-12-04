import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { constants, copyFileSync, existsSync, lstatSync, mkdirSync, readFileSync, realpathSync } from 'node:fs';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const review = join(root, 'data/imports/aqa-stem-first-pilot');
const manifest = JSON.parse(readFileSync(join(review, 'manifest.json'), 'utf8'));
const [specification = 'all', target] = process.argv.slice(2);
const matching = manifest.pilots.filter(pilot => specification === 'all' || pilot.specification === specification);
assert(matching.length, 'Select all or a specification present in the pilot manifest.');

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const destination = target ? realpathSync(resolve(target)) : undefined;
if (destination) {
  assert(destination !== realpathSync(root), 'Use a separate disposable app checkout.');
  assert(existsSync(join(destination, 'data/subjects.json')), 'Destination must be an app checkout.');
}

const verified = [];
for (const { specification: code, files } of matching) {
  for (const { path, sha256, bytes } of files) {
    assert(/^(data|docs|tools)\/[\w./-]+\.(json|md|mjs|cjs|py|txt)$/.test(path)
      && !path.split('/').some(part => part === '.' || part === '..' || part === ''), 'Unexpected pilot path.');
    const source = join(review, code, path);
    assert(lstatSync(source).isFile(), `Expected staged file at ${path}.`);
    const payload = readFileSync(source);
    assert.equal(payload.length, bytes, `${path} length`);
    assert.equal(digest(payload), sha256, `${path} SHA-256`);
    if (!destination) continue;
    const output = join(destination, path);
    let parent = dirname(output);
    while (!existsSync(parent)) parent = dirname(parent);
    const resolvedParent = realpathSync(parent);
    const inside = relative(destination, resolvedParent);
    assert(inside !== '..' && !inside.startsWith('..' + sep), `Unsafe destination for ${path}.`);
    if (existsSync(output)) {
      assert(lstatSync(output).isFile() && digest(readFileSync(output)) === sha256, `Conflicting destination for ${path}.`);
      continue;
    }
    verified.push({ source, output });
  }
}
for (const { source, output } of verified) {
  mkdirSync(dirname(output), { recursive: true });
  copyFileSync(source, output, constants.COPYFILE_EXCL);
}
console.log(`${matching.map(pilot => pilot.specification).join(', ')}: reviewed files passed digest verification.`);
