// Run with Node 24 from a checkout of PurePastPapers. This is an exhaustive automated inventory, never a review.
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, mkdirSync, writeFileSync, createWriteStream } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
if (!process.argv[2]) throw Error('Provide a new output directory outside the repository');
const out = resolve(process.argv[2]);
if (out === resolve('.') || out.startsWith(resolve('.') + '/'))
  throw Error('Inventory contains large local-only intermediate files');
mkdirSync(out);
const git = (...a) => execFileSync('git', a, { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 }).trim();
const paths = new Set(git('ls-tree', '-r', '--name-only', 'HEAD').split('\n'));
const mod = (path) => import(pathToFileURL(resolve(path)).href);
const read = (p) => JSON.parse(readFileSync(p, 'utf8'));
const sha = (s) => createHash('sha256').update(s).digest('hex');
globalThis.fetch = async (url) => {
  const p = url instanceof URL ? fileURLToPath(url) : resolve(url);
  return existsSync(p) ? { ok: true, json: async () => read(p) } : { ok: false, status: 404 };
};
const repo = await mod('js/data/content-repository.js');
const { scopeBundle, practicePool, practiceModes } = await mod('js/ui/student.js');
const { testPool, testEntries } = await mod('js/engine/practice-modes.js');
const { levelOf, qualificationCode } = await mod('js/engine/paper-identity.js');
const { questionTier } = await mod('js/engine/tiers.js');
const { sectionsFor } = await mod('js/engine/examiner-report.js');
const { publishedFilter } = await mod('tools/perf/assets-ignore.mjs');
const published = publishedFilter(readFileSync('.assetsignore', 'utf8'));
const reportIndex = read('data/reports/index.json');
const seen = new Set(),
  counts = {},
  banks = {},
  assets = new Map(),
  dup = new Map();
const f = createWriteStream(out + '/inventory.jsonl'),
  hash = createHash('sha256');
const index = await repo.getPackIndex(),
  subjects = await repo.getSubjects();
const tally = (key, val) => {
  counts[key] ??= {};
  counts[key][val] = (counts[key][val] || 0) + 1;
};
// Include broad report matches for review even if a more specific parent exists.
const groups = {};
const results = createWriteStream(out + '/flags.jsonl');
for (const s of subjects) {
  const sid = s.subject_id,
    bundle = await repo.getBundle(sid);
  // Use all routes, retaining the engine’s existing eligibility and linked-part rules.
  const scoped = scopeBundle(bundle, { preferences: { moduleRoutes: { [sid]: { showAll: true } } } });
  const modes = practiceModes(scoped).modes;
  const pool = testPool(practicePool(scoped), scoped.papersById).filter(
    (q) => q.source_type === 'real_past_paper',
  );
  const units = new Map();
  if (modes.length)
    for (const e of testEntries(pool, pool, scoped.questionsById))
      for (const id of e.part_ids || [e.question_id]) units.set(id, e.question_id);
  const bank = (banks[sid] = {
    subject: s.subject,
    board: s.board,
    level: s.level,
    eligible: 0,
    officialSamples: 0,
    flagged: 0,
    flags: {},
    reportScopes: {},
  });
  let reportCache = new Map();
  for (const q of pool.sort((a, b) => (a.question_id < b.question_id ? -1 : 1))) {
    const id = q.question_id;
    if (!units.has(id)) continue;
    if (seen.has(id)) throw Error('Duplicate ' + id);
    seen.add(id);
    const paper = scoped.papersById.get(q.paper_id),
      m = q.marks,
      tier = questionTier(q, scoped.papersById);
    const { content: c = {}, context: b = {} } = q;
    const format = c.question_image_url
      ? c.question_html
        ? 'image + HTML'
        : 'image'
      : c.question_html
        ? 'HTML'
        : 'resource';
    const sample = !!(
      paper.is_official_sample ||
      q.is_official_sample ||
      /sample|specimen|exemplar|(?:^|_)SAM(?:\d+)?(?:_|$)/i.test([paper.paper_id, paper.series].join(' '))
    );
    const row = {
      subject_id: sid,
      subject: s.subject,
      board: s.board,
      level: levelOf(paper, s),
      qualification: qualificationCode(paper, s),
      paper_id: q.paper_id,
      component: paper.paper_code,
      year: paper.year,
      series: paper.series,
      tier: tier || 'untiered',
      format,
      mark_band:
        m === 1 ? '1' : m <= 3 ? '2-3' : m <= 6 ? '4-6' : m <= 10 ? '7-10' : m <= 20 ? '11-20' : '21+',
      marks: m,
      question_number: q.question_number,
      part_label: q.part_label ?? null,
      question_id: id,
      parent_question_id: q.parent_question_id ?? null,
      card_id: units.get(id),
      official_sample: sample,
    };
    const line = JSON.stringify(row) + '\n';
    f.write(line);
    hash.update(line);
    bank.eligible++;
    bank.officialSamples += Number(sample);
    for (const k of [
      'subject_id',
      'subject',
      'board',
      'level',
      'qualification',
      'paper_id',
      'component',
      'tier',
      'format',
      'mark_band',
      'official_sample',
    ])
      tally(k, row[k]);
    const flags = [];
    if (!q.primary_spec_points?.length) flags.push('no primary tag');
    for (const tag of [...(q.primary_spec_points || []), ...(q.crossover_spec_points || [])]) {
      const node = repo.specIndex.get(tag);
      if (!node || node.subject_id !== sid) flags.push('unknown or foreign tag');
      if (node?.legacy) flags.push('legacy tag');
      if (tier === 'Foundation' && node?.tier === 'Higher') flags.push('tier tag mismatch');
    }
    if (!paper.question_ids?.includes(id)) flags.push('missing paper membership');
    if (q.historical_only) flags.push('historical in pool');
    if (!q.question_number || !q.question_id || !q.marks) flags.push('missing identity or marks');
    for (const k of ['year', 'board', 'series', 'level', 'subject_id', 'tier', 'qualification_code'])
      if (q[k] != null && paper[k] != null && q[k] !== paper[k]) flags.push('paper mismatch ' + k);
    for (const dep of q.depends_on_question_ids || [])
      if (
        !scoped.questionsById.has(dep) ||
        paper.question_ids.indexOf(dep) < 0 ||
        paper.question_ids.indexOf(dep) >= paper.question_ids.indexOf(id)
      )
        flags.push('prerequisite order');
    if (b.official_scheme_required && !q.provenance?.scheme_source_url) flags.push('missing scheme URL');
    // One catalogue entry may support multiple independently scored units.
    const refs = [
      ...new Set(JSON.stringify([b, c]).match(/assets\/[a-z0-9-]+\/[A-Z0-9_]+\/[a-zA-Z0-9_-]+\.webp/g) || []),
    ];
    for (const ref of refs) {
      const [, slug, pid, key] = ref.split('/'),
        path = 'data/' + slug + '-assets/' + pid + '.json';
      if (!paths.has(path)) flags.push('catalogue absent from Git');
      else if (!published(path.slice(5))) flags.push('catalogue excluded');
      if (!assets.has(path)) assets.set(path, new Map());
      const map = assets.get(path);
      if (!map.has(key)) map.set(key, []);
      map.get(key).push(id);
    }
    if (c.question_image_url) {
      const k = c.question_image_url;
      if (!dup.has(k)) dup.set(k, []);
      dup.get(k).push(id);
    }
    const info = reportIndex.papers[q.paper_id];
    let scope = reportIndex.unavailable?.[q.paper_id]
      ? 'listed unavailable'
      : paper.examiner_report_url
        ? 'paper link only'
        : 'no indexed source';
    if (info) {
      const path = 'data/reports/' + info.file;
      const disk = path;
      if (!paths.has(path)) flags.push('report file missing');
      if (!reportCache.has(path)) reportCache.set(path, existsSync(disk) ? read(disk) : null);
      const report = reportCache.get(path);
      if (report) {
        if (report.paper_id !== paper.paper_id || report.subject_id !== sid) flags.push('report identity');
        const r = sectionsFor(q, report);
        scope = r.scope;
        if (
          q.part_label &&
          r.matches.some((x) => x.relation === 'whole') &&
          !r.matches.some((x) => x.relation === 'own')
        ) {
          groups[id] = [
            scope,
            report.source_kind || 'examiner_report',
            r.matches.filter((x) => x.relation === 'whole').map((x) => x.section.pages),
          ];
        }
      } else scope = 'index only, file not locally inspected';
    }
    bank.reportScopes[scope] = (bank.reportScopes[scope] || 0) + 1;
    if (flags.length) {
      bank.flagged++;
      for (const k of new Set(flags)) bank.flags[k] = (bank.flags[k] || 0) + 1;
      results.write(JSON.stringify({ id, flags: [...new Set(flags)] }) + '\n');
    }
  }
  repo.invalidateContent();
}
const save = (k, v) => writeFileSync(out + '/' + k + '.json', JSON.stringify(v, null, 2) + '\n');
f.end();
results.end();
save('banks', banks);
save('counts', counts);
save('whole-scope-candidates', groups);
save('reused-prompt-paths', Object.fromEntries([...dup].filter(([, v]) => v.length > 1)));
const refs = createWriteStream(out + '/asset-refs.jsonl');
for (const [path, keys] of assets) refs.write(JSON.stringify([path, Object.fromEntries(keys)]) + '\n');
refs.end();
const summary = {
  kind: 'Automated eligible inventory only',
  sha: git('rev-parse', 'HEAD'),
  packIndex: sha(readFileSync('data/packs/index.json')),
  inventorySha256: hash.digest('hex'),
  registered: subjects.length,
  eligibleBanks: Object.values(banks).filter((x) => x.eligible).length,
  enabledPacks: index.packs.filter((x) => x.enabled !== false).length,
  units: seen.size,
  distinctPaperIds: Object.keys(counts.paper_id).length,
  assetCatalogues: assets.size,
  wholeScopeCandidates: Object.keys(groups).length,
  flags: Object.values(banks).reduce((n, b) => n + b.flagged, 0),
};
save('summary', summary);
console.log(summary);
if (summary.flags) process.exitCode = 1;
