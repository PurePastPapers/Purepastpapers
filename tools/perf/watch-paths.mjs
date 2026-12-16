// Build watch paths for Cloudflare Workers Builds (dashboard: Workers & Pages >
// purepastpapers > Settings > Build > Build watch paths). These are dashboard settings,
// not read from the repo: this file is the reviewed copy, and tests/watch-paths.test.mjs
// checks that no published file and no input of the publish build is ever skipped.
//
// Cloudflare's rules: excludes are applied first, then includes; a push builds if any
// remaining path matches an include. "*" may only start or end a rule and matches any
// characters, "/" included. A push with no changed files, 3,000+ files or 20+ commits
// always builds. GitHub's Verify workflow is separate and runs on every push either way.
//
//   node tools/perf/watch-paths.mjs                 print the lists to paste
//   node tools/perf/watch-paths.mjs <from>..<to>    say which first-parent commits would build

import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(fileURLToPath(new URL('../..', import.meta.url)));

export const WATCH_INCLUDE = ['*'];

// Only paths that are neither published (.assetsignore keeps them off the site) nor read
// by the publish build. tools/ and the rest of supabase/ stay watched on purpose:
// tools/perf/ builds the deployed data cache, and new tools may join it.
export const WATCH_EXCLUDE = [
  'docs/*',
  'tests/*',
  'designs/*',
  '.github/*',
  '.claude/*',
  '.agents/*',
  'supabase/migrations/*',
  'supabase/tests/*',
  'supabase/functions/*',
  '*README.md',
  'PROJECT_NOTES.md',
  'PPP MANIFESTO.md',
  'Ideas 4 humans.md',
  '*.py',
];

export function matchesRule(rule, path) {
  if (rule === '*') return true;
  const start = rule.startsWith('*');
  const end = rule.endsWith('*');
  const core = rule.slice(start ? 1 : 0, end ? -1 : undefined);
  if (start && end) return path.includes(core);
  if (start) return path.endsWith(core);
  if (end) return path.startsWith(core);
  return path === core;
}

export const isExcluded = (path) => WATCH_EXCLUDE.some(rule => matchesRule(rule, path));

export function wouldBuild(paths, commits = 1) {
  if (paths.length === 0 || paths.length >= 3000 || commits >= 20) return true;
  return paths.some(path => !isExcluded(path) && WATCH_INCLUDE.some(rule => matchesRule(rule, path)));
}

// Files the publish build reads besides published files: the build command's module graph
// (its dynamic imports of site code included) and the config Workers Builds acts on.
export function buildInputs(root = ROOT) {
  const entry = join(root, 'tools/perf/build-data-cache.mjs');
  const stack = [entry];
  for (const [, path] of readFileSync(entry, 'utf8').matchAll(/['"](js\/[\w/.-]+\.js)['"]/g)) stack.push(join(root, path));
  const seen = new Set();
  while (stack.length) {
    const file = stack.pop();
    if (seen.has(file)) continue;
    seen.add(file);
    const source = readFileSync(file, 'utf8');
    for (const match of source.matchAll(/(?:from\s*|import\s*\(\s*|import\s+)['"](\.{1,2}\/[^'"?#]+)/g)) {
      const target = resolve(dirname(file), match[1]);
      if (!existsSync(target)) throw new Error(`${relative(root, file)} imports missing ${match[1]}`);
      stack.push(target);
    }
  }
  const config = ['wrangler.jsonc', '.assetsignore', 'package.json', 'package-lock.json', '_headers', '_redirects']
    .filter(name => existsSync(join(root, name)));
  return [...[...seen].map(file => relative(root, file)), ...config].sort();
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const range = process.argv[2];
  if (!range) {
    console.log(`Include paths: ${WATCH_INCLUDE.join(', ')}`);
    console.log(`Exclude paths: ${WATCH_EXCLUDE.join(', ')}`);
  } else {
    const git = (...args) => execFileSync('git', args, { cwd: ROOT, encoding: 'utf8' });
    let built = 0, skipped = 0;
    for (const sha of git('rev-list', '--first-parent', '--reverse', range).split('\n').filter(Boolean)) {
      const paths = git('diff-tree', '--no-commit-id', '--name-only', '-r', '-m', '--first-parent', sha).split('\n').filter(Boolean);
      const build = wouldBuild(paths);
      if (build) built++; else skipped++;
      console.log(`${build ? 'build' : 'skip '} ${sha.slice(0, 8)} ${git('log', '-1', '--format=%s', sha).trim()}`);
    }
    console.log(`${built} would build, ${skipped} would skip`);
  }
}
