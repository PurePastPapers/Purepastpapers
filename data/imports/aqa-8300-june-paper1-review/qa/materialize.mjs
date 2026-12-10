import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { constants, copyFileSync, existsSync, lstatSync, mkdirSync, readFileSync, realpathSync } from 'node:fs';
import { dirname, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const review = fileURLToPath(new URL('../', import.meta.url));
const checkout = fileURLToPath(new URL('../../../../', import.meta.url));
const fileList = JSON.parse(readFileSync(join(review, 'manifest.json'), 'utf8')).files;
const target = process.argv[2] ? realpathSync(resolve(process.argv[2])) : null;
if (target) {
  assert(target !== realpathSync(checkout), 'Use a separate disposable app checkout.');
  assert(existsSync(join(target, 'data/subjects.json')), 'Destination must be an app checkout.');
}
const changes = [];
for (const { path, sha256, bytes } of fileList) {
  assert(/^(data|tools)\/[\w./-]+\.(json|mjs|py|tsv)$/.test(path)
    && !path.split('/').some(part => ['.', '..', ''].includes(part)), `Unexpected path ${path}`);
  const source = join(review, 'overlay', path);
  const payload = readFileSync(source);
  assert(lstatSync(source).isFile(), path);
  assert.equal(payload.length, bytes, `${path} length`);
  assert.equal(createHash('sha256').update(payload).digest('hex'), sha256, `${path} SHA-256`);
  if (!target) continue;
  const output = join(target, path);
  let parent = dirname(output);
  while (!existsSync(parent)) parent = dirname(parent);
  const inside = relative(target, realpathSync(parent));
  assert(inside !== '..' && !inside.startsWith('..' + sep), `Unsafe destination for ${path}`);
  if (existsSync(output)) {
    assert(lstatSync(output).isFile() && readFileSync(output).equals(payload), `Conflicting destination for ${path}`);
  } else {
    changes.push({ source, output });
  }
}
for (const { source, output } of changes) {
  mkdirSync(dirname(output), { recursive: true });
  copyFileSync(source, output, constants.COPYFILE_EXCL);
}
console.log(`${fileList.length} Maths review files passed digest verification.`);
