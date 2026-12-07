// Question IDs that shipped must keep a record (docs/curriculum-and-question-tagging.md,
// "Identity, hierarchy and order"): saved tests and attempts resolve a part only by its ID or
// a `legacy_ids` alias (js/engine/test-snapshot.js). A QA rebuild that replaces split parts
// with whole questions keeps the old parts as `historical_only: true` records instead.
//
// This compares the question records under data/packs and data/questions at a base revision
// with the working tree, and reports every base ID that is neither a record nor a legacy_ids
// alias any more. IDs added and dropped on the same branch never shipped, so they are not
// reported. The base is, in order: PPP_QUESTION_ID_BASE; in GitHub Actions, HEAD^1 (the PR's
// base branch for a pull_request merge commit, the previous main for a push); otherwise the
// merge base of HEAD and origin/main. With no base available the check is skipped.

import { execFileSync, spawn } from 'node:child_process';
import { readdir, readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../', import.meta.url));
const DIRS = ['data/packs', 'data/questions'];

/** Question records in one parsed pack (`{ questions }`) or data/questions file (an array). */
export function questionRecords(data) {
  const list = Array.isArray(data) ? data : Array.isArray(data?.questions) ? data.questions : [];
  return list.filter(record => record && typeof record.question_id === 'string');
}

/** IDs that still resolve: record IDs plus every legacy_ids alias. */
export function resolvableIds(records) {
  const ids = new Set();
  for (const record of records) {
    ids.add(record.question_id);
    for (const alias of Array.isArray(record.legacy_ids) ? record.legacy_ids : []) ids.add(alias);
  }
  return ids;
}

/** Base IDs that no current record or alias keeps, sorted. */
export function droppedIds(baseIds, currentRecords) {
  const kept = resolvableIds(currentRecords);
  return [...baseIds].filter(id => !kept.has(id)).sort();
}

const git = (...args) => execFileSync('git', args, { cwd: ROOT, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
const tryGit = (...args) => { try { return git(...args); } catch { return null; } };

export function resolveBase(env = process.env) {
  if (env.PPP_QUESTION_ID_BASE) {
    const base = tryGit('rev-parse', '--verify', `${env.PPP_QUESTION_ID_BASE}^{commit}`);
    if (!base) throw new Error(`PPP_QUESTION_ID_BASE=${env.PPP_QUESTION_ID_BASE} is not a commit in this clone.`);
    return base;
  }
  if (env.GITHUB_ACTIONS === 'true') return tryGit('rev-parse', '--verify', 'HEAD^1');
  return tryGit('merge-base', 'HEAD', 'origin/main');
}

/** Question IDs (record IDs only) in every JSON file under DIRS at `rev`. */
async function idsAtRevision(rev) {
  const blobs = git('ls-tree', '-r', rev, '--', ...DIRS).split('\n')
    .map(line => line.match(/^\d+ blob ([0-9a-f]+)\t(.+\.json)$/)).filter(Boolean);
  const child = spawn('git', ['cat-file', '--batch'], { cwd: ROOT, stdio: ['pipe', 'pipe', 'inherit'] });
  child.stdin.end(blobs.map(([, sha]) => sha).join('\n') + '\n');
  const chunks = [];
  for await (const chunk of child.stdout) chunks.push(chunk);
  const out = Buffer.concat(chunks);
  const ids = new Set();
  let at = 0;
  for (const [, sha, path] of blobs) {
    const eol = out.indexOf(10, at);
    const [got, , size] = out.toString('utf8', at, eol).split(' ');
    if (got !== sha) throw new Error(`git cat-file returned ${got} for ${path}`);
    const body = out.toString('utf8', eol + 1, eol + 1 + Number(size));
    at = eol + 1 + Number(size) + 1;
    for (const record of questionRecords(JSON.parse(body))) ids.add(record.question_id);
  }
  return ids;
}

async function currentRecords() {
  const records = [];
  for (const dir of DIRS) {
    for (const entry of await readdir(new URL(`../${dir}/`, import.meta.url), { recursive: true })) {
      if (!entry.endsWith('.json')) continue;
      records.push(...questionRecords(JSON.parse(await readFile(new URL(`../${dir}/${entry}`, import.meta.url), 'utf8'))));
    }
  }
  return records;
}

/** `{ base, dropped }`, or `{ base: null }` when no base revision is available. */
export async function checkDroppedQuestionIds({ base = resolveBase() } = {}) {
  if (!base) return { base: null, dropped: [] };
  return { base, dropped: droppedIds(await idsAtRevision(base), await currentRecords()) };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { base, dropped } = await checkDroppedQuestionIds();
  if (!base) console.log('No base revision (set PPP_QUESTION_ID_BASE or fetch origin/main): dropped-ID check skipped.');
  else console.log(`${dropped.length} question ID(s) at ${base.slice(0, 12)} have no record now.`);
  for (const id of dropped) console.log(id);
  process.exit(dropped.length ? 1 : 0);
}
