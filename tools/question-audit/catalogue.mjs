// Reconcile authored records with the student's scoped pool. Store one private file per course.
import { writeFileSync, renameSync, readdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { read, useLocalFiles, privateDirectory, hash, revision } from './local-bank.mjs';
import { getBundle, getSubjects, invalidateContent, specIndex } from '../../js/data/content-repository.js';
import { practicePool, scopeBundle, practiceModes } from '../../js/ui/student.js';
import { testPool, testEntries } from '../../js/engine/practice-modes.js';
import { eligibleQualificationCodes } from '../../js/engine/paper-identity.js';
import { setTextConfig } from '../../js/engine/set-texts.js';
import { questionResourceUrl, isReviewResource, paperReferenceSheets, isReferenceSheet } from '../../js/engine/question-resources.js';
import { assessmentResourceLinks, practiceFormulaeLinks, practiceReferencePanel } from '../../js/ui/assessment-resources.js';

useLocalFiles();
const out = privateDirectory(process.argv[2]);
const write = (key, obj) => {
  const file = out + '/' + key + '.json';
  writeFileSync(file + '.tmp', JSON.stringify(obj));
  renameSync(file + '.tmp', file);
};
const unique = list => [...new Set(list.filter(x => x !== undefined && x !== null && x !== ''))];
const occurrences = list => Object.fromEntries([...Map.groupBy(list, x => x)].map(([key, values]) => [key, values.length]));
const index = read('data/packs/index.json').packs;
const disabled = index.filter(r => r.enabled === false).map(r => r.file);
const unindexed = readdirSync('data/packs', { recursive: true }).filter(f => f.endsWith('.json') && f !== 'index.json');
const counts = {};
const count = (k, value = 1) => counts[k] = (counts[k] ?? 0) + value;
const raw = new Map();
function register(q, file) {
  const id = q.question_id;
  const rows = raw.get(id) || [];
  rows.push({ file, sid: q.subject_id, pid: q.paper_id, source: q.source_type, sample: !!q.is_sample,
    historical: !!q.historical_only, signature: hash(JSON.stringify(q)) });
  raw.set(id, rows);
}
const publishedPacks = new Set();
for (const item of index) {
  publishedPacks.add(item.file);
  if (item.enabled === false) continue;
  count('packs');
  const pack = read('data/packs/' + item.file);
  for (const q of pack.questions || []) { count('rawPackRows'); register(q, 'packs/' + item.file); }
}
const all = await getSubjects();
for (const {subject_id: sid} of all) for (const q of read('data/questions/' + sid + '.json')) {
  count('rawBaseRows'); register(q, 'questions/' + sid + '.json');
}
const collisions = [...raw].filter(([, rows]) => rows.length > 1);
const summary = { revision: revision(), counts, disabled, unindexed: unindexed.filter(f => !publishedPacks.has(f)),
  collisions: Object.fromEntries(collisions), subjects: {}, unreachable: {}, flags: [] };
// A pack in the checkout can be staged or intentionally withdrawn. Confirm
// that such files and their image catalogues are excluded from publication.
const inactive = [...summary.unindexed,...disabled].map(file => {
  const pack = read('data/packs/' + file);
  return {file, papers:(pack.papers || []).map(p => p.paper_id),
    subjects:unique((pack.questions || []).map(q => q.subject_id)), rows:pack.questions?.length || 0,
    paths:['data/packs/' + file, 'data/' + file.replace('/', '-assets/')]};
});
if (inactive.length) {
  const result = spawnSync('git', ['-c', 'core.excludesFile=.assetsignore', 'check-ignore', '--no-index', '-z', '--stdin'],
    {input: inactive.flatMap(pack => pack.paths).join('\0') + '\0', encoding:'utf8'});
  if (![0,1].includes(result.status)) throw Error(result.stderr || 'Could not inspect publication rules');
  const ignored = new Set(result.stdout.split('\0'));
  for (const pack of inactive) {
    count('unindexedRows',pack.rows);
    for (const path of pack.paths) if (!ignored.has(path)) summary.flags.push([path,'review unindexed asset']);
  }
}
summary.inactive = inactive;
for (const [id,rows] of collisions) {
  if (rows.length === 2 && rows[0].pid === rows[1].pid && !rows[0].historical && rows[1].historical) {
    count('historicalOverlays');
  } else summary.flags.push([id,'review overlapping IDs']);
}
const seen = new Set();
for (const subject of all) {
  const sid = subject.subject_id;
  const bundle = await getBundle(sid);
  const scoped = scopeBundle(bundle, { preferences: { moduleRoutes: { [sid]: { showAll: true } } } });
  const modes = practiceModes(scoped).modes;
  const custom = practicePool(scoped).filter(q => q.source_type === 'real_past_paper' && !q.is_sample);
  const pool = testPool(custom, bundle.papersById);
  const entries = modes.length ? testEntries(pool, pool, bundle.questionsById) : [];
  const editions = testPool(practicePool(scoped, {includeAi:true}), bundle.papersById)
    .filter(q => q.source_type === 'ai_past_paper' && !q.is_sample);
  const aiEntries = modes.length ? testEntries(editions, editions, bundle.questionsById) : [];
  const selectable = new Set([...entries, ...aiEntries].flatMap(e => e.part_ids || [e.question_id]));
  const state = new Map();
  const visibility = new Set(bundle.papers.map(p => p.paper_id));
  const groups = Map.groupBy([...bundle.questionsById.values()], q => q.paper_id);
  const papers = {};
  const includes = (str, url) => typeof url === 'string' && (str.includes(url) || str.includes(url.replaceAll('&', '&amp;')));
  const baseIds = new Set([...custom, ...editions].map(q => q.question_id));
  const attemptable = new Set([...pool, ...editions].map(q => q.question_id));
  const resourceStats = [];
  const allParts = [...bundle.questionsById.values()];
  for (const q of allParts) {
    const id = q.question_id;
    const p = bundle.papersById.get(q.paper_id);
    const status = q.is_sample || p?.is_sample ? 'demo' : q.historical_only ? 'historical' :
      !p ? 'no paper' : selectable.has(id) ? (q.source_type === 'ai_past_paper' ? 'AI selectable' : 'selectable') :
      !visibility.has(q.paper_id) ? 'suppressed paper' :
      !modes.length ? 'no practice' : !baseIds.has(id) ? 'outside custom pool' :
      !attemptable.has(id) ? 'not attemptable' : 'excluded group';
    state.set(id, status);
    count(status); seen.add(id);
    if (status === 'no paper' || !raw.has(id)) summary.flags.push([sid, id, status]);
    for (const r of q.context?.official_resources || []) {
      if (isReviewResource(r)) {
        count('reviewLinks');
        if (questionResourceUrl(r)) summary.flags.push([sid, id, 'review source shown before marking']);
      }
    }
  }
  for (const [pid, paper] of bundle.papersById) {
    if (paper.is_sample) continue;
    const qs = (groups.get(pid) || []).filter(q => !q.is_sample && !q.historical_only);
    const display = qs.filter(q => selectable.has(q.question_id));
    const order = (paper.question_ids || []).filter(id => selectable.has(id));
    const resources = [...paper.assessment_resources || []];
    for (const sheet of paperReferenceSheets(paper)) {
      if (!resources.some(r => r.url === sheet.url)) resources.push(sheet);
    }
    const scopes = resources.map(resource => {
      const url = resource.url;
      const sitting = includes(assessmentResourceLinks(paper).join(''), url);
      const review = includes(assessmentResourceLinks(paper, {review:true}).join(''), url);
      const inPractice = includes(String(practiceFormulaeLinks([paper])) +
        String(practiceReferencePanel([paper], { questions: display })), url);
      const inContext = display.filter(q => q.context?.official_resources?.some(r =>
        questionResourceUrl(r) && r.url?.split('#')[0] === url?.split('#')[0])).length;
      const row = [resource.kind, sitting, review, inPractice, inContext, display.length];
      if (sitting && isReviewResource(resource)) summary.flags.push([pid, resource.kind, 'available before marking']);
      if (isReferenceSheet(resource) && (!sitting || (display.length && !inPractice))) {
        summary.flags.push([pid, resource.kind, 'reference inaccessible',sitting,inPractice]);
      }
      resourceStats.push(row);
      return row;
    });
    const record = papers[pid] = {
      display: visibility.has(pid), title: paper.title, code: paper.paper_code, official: paper.official_paper_code,
      qualification: paper.qualification_code || paper.spec_code, year: paper.year, series: paper.series,
      tier: paper.tier, level: paper.level, specimen: !!paper.is_official_sample, resource: !!paper.resources_only,
      type: paper.paper_type, units: qs.length, pool: display.length, scopes, component: unique(display.map(q => q.component)),
      topics: unique(display.flatMap(q => q.practice_work_options?.map(o=>o.point) || q.primary_spec_points)),
      first: display[0]?.question_number, last: display.at(-1)?.question_number,
    };
    if (display.length && order.join() !== display.map(q => q.question_id).join()) {
      record.orderIssue = { expected: order, data: display.map(q => q.question_id) };
      count('authoredOrderDifferences');
    }
  }
  const labels = {}, parents = {}, kinds = {}, ownership = {}, topicIds = [];
  for (const section of scoped.spec?.sections || []) {
    labels[section.id] = section.title;
    for (const topic of section.topics || []) {
      topicIds.push(topic.id);
      labels[topic.id] = topic.title; parents[topic.id] = section.id; kinds[topic.id] = topic.kind || 'topic';
      for (const point of topic.points || []) {
        labels[point.id] = point.title || point.label || specIndex.label(point.id);
        parents[point.id] = topic.id;
      }
    }
  }
  const eligible = pool.filter(q => selectable.has(q.question_id));
  for (const q of eligible) for (const id of q.practice_work_options?.map(o=>o.point) || q.primary_spec_points || []) {
    const key = specIndex.topicOf(id)?.id || id;
    (ownership[key] ??= []).push(q.question_id);
  }
  const result = summary.subjects[sid] = {
    modes, papers: Object.keys(papers).length, visible: Object.values(papers).filter(p => p.display).length,
    cards: entries.length, aiCards: aiEntries.length, counts: occurrences([...state.values()]), topics: topicIds.length, usedTopics: Object.keys(ownership).length,
    qualifications: unique(eligible.flatMap(eligibleQualificationCodes)),
    tiers: unique(eligible.map(q => q.tier ?? bundle.papersById.get(q.paper_id)?.tier)),
    codes: unique(Object.values(papers).filter(p => p.pool).map(p => p.code)),
    choices: setTextConfig(subject)?.slots?.length || 0, module: !!subject.module_routes,
    perResource: occurrences(resourceStats.map(r => r[0])),
  };
  write(sid, { ...result, id: sid, labels, parents, kinds, ownership, state: Object.fromEntries(state),
    papers, choices: setTextConfig(subject), modules: subject.module_routes, subject: subject.subject, level: subject.level,
    routeKeys: occurrences(eligible.flatMap(q => Object.keys(q).filter(s => /audio|choice|option|text|calculator|practical|route|topic|skill|section|component|task/.test(s)))) });
  invalidateContent();
}
for (const [id, rows] of raw) if (!seen.has(id)) summary.unreachable[id] = rows;
write('scope', summary);
console.log(counts, 'unindexed', summary.unindexed.length, 'unreachable', Object.keys(summary.unreachable).length,
  'collisions', collisions.length, 'flags', summary.flags.length);
