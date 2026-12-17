// Only for offline CLI checks, run from the repository root. No network requests.
import { existsSync, readFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve, sep } from 'node:path';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';

export const read = path => JSON.parse(readFileSync(path, 'utf8'));
export const hash = value => createHash('sha256').update(value).digest('hex');
export const revision = () => execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
export function privateDirectory(path) {
  if (!path) throw Error('Provide a local output directory outside the checkout');
  const out = resolve(path);
  if (out === resolve('.') || out.startsWith(resolve('.') + sep)) throw Error('Keep audit evidence outside the site');
  mkdirSync(out, { recursive: true });
  return out;
}

export function useLocalFiles() {
  globalThis.fetch = async url => {
    const path = url instanceof URL ? fileURLToPath(url) : resolve(url);
    if (!path.startsWith(resolve('.') + sep)) throw Error('Unexpected data path');
    return existsSync(path) ? { ok: true, json: async () => read(path) } : { ok: false, status: 404 };
  };
}

export function cropChecksums() {
  // Fingerprint an entire paper or set without loading all catalogues into memory.
  return async paths => {
    const byFile = Map.groupBy(paths, path => {
      const [, slug, id] = path.split('/');
      return 'data/' + slug + '-assets/' + id + '.json';
    });
    const result = new Map();
    for (const [file, refs] of byFile) {
      const assets = read(file).assets;
      for (const path of refs) {
        const sha = assets[path.split('/').at(-1)]?.sha256;
        if (!sha) throw Error('Missing asset ' + path);
        result.set(path, sha);
      }
    }
    return result;
  };
}

// Include indirect rule dependencies and versioned imports in the cache key.
export function ruleDigest(entry) {
  const files = new Map();
  function visit(file) {
    if (files.has(file)) return;
    const text = readFileSync(file, 'utf8');
    files.set(file, hash(text));
    for (const [, dependency] of text.matchAll(/(?:from\s+|import\s*[(]?\s*)['"](\.[^'"]+?\.(?:js|mjs))(?:\?[^'"]*)?['"]/g)) {
      visit(resolve(dirname(file), dependency));
    }
  }
  visit(entry);
  return hash([...files.values()].join());
}
