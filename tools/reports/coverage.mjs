// Reconcile the production question pool, report index and paper-level links.
// node tools/reports/coverage.mjs [subject ID or pack folder] [--all] [--json]
// node tools/reports/coverage.mjs --root /path/to/checkout --compare baseline.json --markdown
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { reportScopeReviewedFor } from '../../js/engine/examiner-report.js';

const coverageKinds = [
  'exact_inline', 'shared_inline', 'parent_inline', 'question_inline', 'section_inline', 'paper_inline',
  'targeted_page', 'full_pdf', 'unmentioned', 'published_unintegrated', 'verified_unpublished', 'availability_unverified',
];
const broaderKinds = ['shared_inline', 'parent_inline', 'question_inline', 'section_inline', 'paper_inline'];
const unpublishedStatuses = new Set(['absent', 'not_published']);
const samplePattern = /sample|specimen|exemplar|(?:^|_)SAM(?:\d+)?(?:_|$)/i;
const zero = (keys) => Object.fromEntries(keys.map((key) => [key, 0]));
const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));

const inline = (item) => item?.img?.length > 0
  || item?.paras?.some((para) => para.img?.length || (typeof para.t === 'string' && para.t.trim()));
const validPage = (page, source) => Number.isInteger(page) && page >= 1 && page <= source?.source_pages;
const validUrl = (url) => /^https:\/\//i.test(url);
const validProvenance = (source) => validUrl(source.source_url) && /^[a-f0-9]{64}$/.test(source.source_sha256)
  && Number.isInteger(source.source_pages) && source.source_pages > 0;

function sourceFor(report, url) {
  if (!url || url === report.source_url) return report;
  return report.sources?.find((source) => source.source_url === url);
}

const pagesOf = (section) => [
  ...(section.pages || []),
  ...(section.figures || []).flatMap((figure) => figure.pages || [figure.page]),
];

function inlineKind(match, parts) {
  if (match.relation === 'section') return 'section_inline';
  if (match.section.targets.length > 1) return 'shared_inline';
  if (match.relation === 'own' || (match.relation === 'whole' && !parts.length)) return 'exact_inline';
  return match.relation === 'parent' ? 'parent_inline' : 'question_inline';
}

export function isOfficialSample(paper) {
  return !paper.is_sample && (paper.is_official_sample === true
    || [paper.series, paper.paper_type, paper.paper_id].some((field) => samplePattern.test(field || '')));
}

/** Classify the strongest actually available feedback. Preserve secondary scopes separately. */
export function unitCoverage(unit, report, matches, source, evidence, status) {
  const inlineScopes = [...new Set(matches.matches.filter(({ section }) => inline(section))
    .map((match) => inlineKind(match, matches.parts)))];
  const strongestInline = coverageKinds.find((kind) => inlineScopes.includes(kind));
  const pagesByUrl = new Map();
  for (const { section } of matches.matches) {
    const metadata = sourceFor(report, section.source_url);
    for (const page of pagesOf(section)) {
      if (!validPage(page, metadata)) continue;
      if (!pagesByUrl.has(metadata.source_url)) pagesByUrl.set(metadata.source_url, new Set());
      pagesByUrl.get(metadata.source_url).add(page);
    }
  }
  const pages = [...(pagesByUrl.get(report?.source_url) || [])].sort((a, b) => a - b);
  const secondaryPages = [...pagesByUrl].filter(([url]) => url !== report?.source_url)
    .map(([source_url, numbers]) => ({ source_url, pages: [...numbers].sort((a, b) => a - b) }));
  const exemplarLinks = matches.matches.flatMap(({ section }) => section.exemplar_links || []);
  const confirmedUndiscussed = evidence?.verified_undiscussed_question_ids?.includes(unit.question_id);
  const reviewedScope = reportScopeReviewedFor(unit, report) || (report && evidence?.scope_verified_exhaustive) || confirmedUndiscussed;
  const noScopedFeedback = !strongestInline && !pagesByUrl.size && !exemplarLinks.length;
  const unresolvedMatch = noScopedFeedback && report && !reviewedScope;
  let kind = strongestInline;
  if (!kind && (pagesByUrl.size || exemplarLinks.length)) kind = 'targeted_page';
  if (!kind && inline(report?.general)) kind = 'paper_inline';
  if (!kind && reviewedScope) kind = 'unmentioned';
  if (!kind && source) kind = 'full_pdf';
  if (!kind && status === 'verified_published') kind = 'published_unintegrated';
  if (!kind && status === 'verified_unpublished') kind = 'verified_unpublished';
  return {
    kind: kind || 'availability_unverified',
    ...(inlineScopes.length ? { inline_scopes: inlineScopes } : {}),
    ...(pages.length ? { pages } : {}),
    ...(secondaryPages.length ? { secondary_page_links: secondaryPages } : {}),
    ...(exemplarLinks.length ? { sample_commentary_links: exemplarLinks } : {}),
    ...(unresolvedMatch ? { unresolved_match: true } : {}),
    ...(noScopedFeedback && reviewedScope ? { no_question_comment: true } : {}),
  };
}

function sourceAvailability(url, report, notice, evidence) {
  if (unpublishedStatuses.has(notice?.status) || evidence?.status === 'not_published') return 'verified_unpublished';
  if (report || evidence?.status === 'verified_published') return 'verified_published';
  if (evidence?.status === 'not_found') return 'searched_not_found';
  return url ? 'linked_unverified' : 'unverified';
}

function readEvidence(root, extraEvidence) {
  const directory = resolve(root, 'data/imports/reports');
  const shared = readJson(resolve(directory, 'availability.json'));
  const files = readdirSync(directory).filter((file) => /-(?:availability|source-audit)\.json$/.test(file)).sort()
    .map((file) => resolve(directory, file));
  const evidence = new Map();
  for (const file of [...new Set([...files, ...extraEvidence.map((path) => resolve(path))])]) {
    const source = readJson(file);
    const samples = Array.isArray(source.samples) ? {} : source.samples;
    for (const [id, entry] of Object.entries({ ...samples, ...source.papers })) {
      if (evidence.has(id)) throw new Error(`Multiple source-audit entries for ${id}`);
      evidence.set(id, entry);
    }
  }
  return { shared, evidence };
}

function validateReport(root, report, indexEntry, paper, source, issues) {
  const flag = (reason) => issues.push({ paper_id: paper.paper_id, reason });
  if (report.source_url !== source || !validProvenance(report)) flag('Invalid source provenance');
  const sources = new Set();
  for (const secondary of report.sources || []) {
    if (!validProvenance(secondary)) flag(`Invalid PDF provenance for ${secondary.source_url}`);
    if (sources.has(secondary.source_url)) flag(`Duplicate source declaration for ${secondary.source_url}`);
    sources.add(secondary.source_url);
  }
  if (report.sections.length !== indexEntry.sections) flag('Indexed section count differs from report');
  const undiscussed = report.verified_undiscussed_question_ids || [];
  const paperUnits = new Set(paper.question_ids);
  if (new Set(undiscussed).size !== undiscussed.length || undiscussed.some((id) => !paperUnits.has(id))) {
    flag('Verified undiscussed units must be unique questions from this paper');
  }
  const ids = new Set();
  for (const section of [report.general, ...report.sections].filter(Boolean)) {
    if (section !== report.general) {
      if (!section.id || ids.has(section.id) || !section.targets?.length) flag(`Missing or duplicate section identity for ${section.heading}`);
      ids.add(section.id);
    }
    const metadata = sourceFor(report, section.source_url);
    if (!metadata) flag(`Undeclared PDF source ${section.source_url} for ${section.heading || 'general feedback'}`);
    if (pagesOf(section).some((page) => !validPage(page, metadata))) flag(`Invalid PDF page for ${section.heading || 'general feedback'}`);
    const images = [...(section.img || []), ...(section.paras || []).flatMap((para) => para.img || [])];
    for (const image of images) {
      if (!/^[a-z][a-z0-9]*\/img\/[A-Za-z0-9_]+\.webp$/.test(image.src) || !existsSync(resolve(root, 'data/reports', image.src))) {
        flag(`Missing or invalid report image ${image.src}`);
      }
    }
    for (const link of section.exemplar_links || []) {
      const metadata = sourceFor(report, link.source_url);
      if (!validUrl(link.source_url) || !Number.isInteger(link.page) || link.page < 1
        || (metadata ? !validPage(link.page, metadata) : !indexEntry.file.startsWith('politics/'))) {
        flag(`Invalid sample-answer commentary link in ${section.heading}`);
      }
    }
  }
}

function summary() {
  return {
    papers: 0, scored_units: 0, cards: 0, source_urls: 0, verified_source_urls: 0, indexed_papers: 0,
    coverage: zero(coverageKinds),
    availability: zero(['verified_published', 'verified_unpublished', 'searched_not_found', 'linked_unverified', 'unverified']),
    verified_sources_by_kind: {},
    unresolved_matches: 0, no_question_comment: 0,
    inline_scopes: zero(coverageKinds.slice(0, 6)),
  };
}

function addStats(total, paper, units, cards) {
  total.papers++;
  total.scored_units += units.length;
  total.cards += cards;
  total.source_urls += Number(Boolean(paper.source_url));
  total.verified_source_urls += Number(paper.source_verified);
  total.indexed_papers += Number(Boolean(paper.report_file));
  total.availability[paper.availability]++;
  if (paper.source_verified) {
    const kind = paper.source_kind;
    total.verified_sources_by_kind[kind] = (total.verified_sources_by_kind[kind] || 0) + 1;
  }
  for (const unit of units) {
    total.coverage[unit.kind]++;
    total.unresolved_matches += Number(Boolean(unit.unresolved_match));
    total.no_question_comment += Number(Boolean(unit.no_question_comment));
    for (const kind of unit.inline_scopes || []) total.inline_scopes[kind]++;
  }
}

const bankOrder = (left, right) => left.level.localeCompare(right.level) || left.board.localeCompare(right.board)
  || left.subject.localeCompare(right.subject);
const fixturePriority = ['exact_inline', 'targeted_page', ...broaderKinds, 'full_pdf'];

function fixtureOrder(left, right) {
  return Number(left.linked) - Number(right.linked)
    || Number(Boolean(left.module && left.module !== 'CP')) - Number(Boolean(right.module && right.module !== 'CP'))
    || Number(left.sample) - Number(right.sample)
    || fixturePriority.indexOf(left.feedback) - fixturePriority.indexOf(right.feedback)
    || (right.year || 0) - (left.year || 0);
}

/** Run each checkout's actual loader, eligibility and report matcher against its files. */
async function buildCoverage(root, filter, extraEvidence) {
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url) => {
    const path = url instanceof URL ? fileURLToPath(url) : resolve(root, url);
    return existsSync(path) ? { ok: true, json: async () => readJson(path) } : { ok: false, status: 404 };
  };
  try {
    const fromCheckout = (path) => import(pathToFileURL(resolve(root, path)).href);
    const [
      { getSubjects, getPackIndex, getBundle, invalidateContent }, { practicePool, practiceModes, scopeBundle },
      { testPool, testEntries }, { qualificationCode, eligibleQualificationCodes, levelOf }, { questionTier },
      { loadReport, loadReportIndex, reportSourceUrl }, { sectionsFor }, { links },
    ] = await Promise.all([
      fromCheckout('js/data/content-repository.js'), fromCheckout('js/ui/student.js'),
      fromCheckout('js/engine/practice-modes.js'), fromCheckout('js/engine/paper-identity.js'),
      fromCheckout('js/engine/tiers.js'), fromCheckout('js/data/examiner-reports.js'),
      fromCheckout('js/engine/examiner-report.js'), fromCheckout('js/core/links.js'),
    ]);
    const [registry, packIndex, reportIndex] = await Promise.all([getSubjects(), getPackIndex(), loadReportIndex()]);
    if (reportIndex.failed) throw new Error('Unable to load the report index');
    const { shared, evidence } = readEvidence(root, extraEvidence);
    const issues = [];
    const seen = new Set();
    const subjects = {};
    const papers = [];
    const browserExamples = {};
    const folders = new Map(registry.map((subject) => [subject.subject_id, new Set()]));
    for (const pack of packIndex.packs.filter((entry) => entry.enabled !== false)) {
      const owners = pack.subject_id ? [pack.subject_id]
        : (readJson(resolve(root, 'data/packs', pack.file)).papers || []).map((paper) => paper.subject_id);
      for (const id of owners) {
        if (!folders.has(id)) throw new Error(`Enabled pack references unknown subject ${id}`);
        folders.get(id).add(pack.file.split('/')[0]);
      }
    }
    for (const subject of registry.sort(bankOrder)) {
      const subjectId = subject.subject_id;
      const packFolders = [...folders.get(subjectId)].sort();
      if (filter && subjectId !== filter && !packFolders.includes(filter)) continue;
      const bundle = await getBundle(subjectId);
      const scoped = scopeBundle(bundle, { preferences: { moduleRoutes: { [subjectId]: { showAll: true } } } });
      const modes = practiceModes(scoped).modes;
      const browserMode = modes.find((mode) => mode === 'individual' || mode === 'picker');
      const pool = testPool(practicePool(scoped), scoped.papersById).filter((unit) => unit.source_type === 'real_past_paper');
      const entries = modes.length ? testEntries(pool, pool, scoped.questionsById) : [];
      const cardsByUnit = new Map();
      for (const entry of entries) {
        for (const id of entry.part_ids || [entry.question_id]) {
          if (!cardsByUnit.has(id)) cardsByUnit.set(id, entry);
        }
      }
      const allPapers = new Map(bundle.papers.filter((paper) => !paper.is_sample && paper.paper_type === 'real_past_paper')
        .map((paper) => [paper.paper_id, { paper, cards: 0, questions: [] }]));
      // Practice resolves paper metadata from papersById even when a legacy catalogue
      // record has been superseded in the paper browser.
      for (const unit of pool) {
        if (!cardsByUnit.has(unit.question_id)) continue;
        const id = unit.paper_id;
        if (!allPapers.has(id)) allPapers.set(id, { paper: bundle.papersById.get(id), cards: 0, questions: [] });
        allPapers.get(id).questions.push(unit);
      }
      for (const entry of entries) allPapers.get(entry.paper_id).cards++;
      const bank = {
        subject: subject.subject, board: subject.board, level: subject.level, spec_code: subject.spec_code,
        status: null, practice_modes: modes, pack_folders: packFolders,
        practice: summary(), samples: summary(), catalogue: summary(), breakdown: {},
      };
      subjects[subjectId] = bank;
      for (const [id, { paper, questions, cards }] of [...allPapers].sort(([a], [b]) => a.localeCompare(b))) {
        if (seen.has(id)) throw new Error(`Duplicate active or catalogued paper ${id}`);
        seen.add(id);
        const population = isOfficialSample(paper) ? 'samples' : questions.length ? 'practice' : 'catalogue';
        const indexEntry = reportIndex.papers[id];
        const notice = reportIndex.unavailable?.[id] || shared.unavailable?.[id];
        const source = reportSourceUrl(paper);
        const finding = evidence.get(id) || (shared.outside_active_packs?.[id]
          ? { status: 'verified_published', ...shared.outside_active_packs[id] } : null);
        let report = null;
        if (indexEntry) {
          try {
            report = await loadReport(paper);
            validateReport(root, report, indexEntry, paper, source, issues);
          } catch (error) {
            issues.push({ paper_id: id, reason: error.message });
          }
        }
        if (notice && !unpublishedStatuses.has(notice.status)) {
          issues.push({ paper_id: id, reason: 'Index suppresses a source without a publisher non-publication notice' });
        }
        if (source && finding?.status === 'not_published') {
          issues.push({ paper_id: id, reason: 'Practice offers a link for a paper marked unpublished in publisher evidence' });
        }
        const availability = sourceAvailability(source, report, notice, finding);
        const qualification = qualificationCode(paper, subject);
        const row = {
          paper_id: id, subject_id: subjectId, population, qualification, level: levelOf(paper, subject),
          eligible_qualification_codes: eligibleQualificationCodes(paper, subject), component: paper.paper_code,
          official_paper_code: paper.official_paper_code || null, tier: paper.tier || null,
          modules: paper.module_ids || [], series: paper.series, year: paper.year,
          cards, scored_units: questions.length, availability, source_url: source,
          catalogue_source_url: paper.examiner_report_url || null,
          source_verified: Boolean(source && (report || finding?.source_url === source && finding?.status === 'verified_published')),
          source_kind: report?.source_kind || finding?.source_kind || 'examiner_report',
          report_file: indexEntry?.file || null,
          report_status: indexEntry && !report ? 'failed_check' : report?.coverage_status || (report ? 'integrated' : null),
          report_review_status: report?.review_status || null,
          source_sha256: report?.source_sha256 || null, source_pages: report?.source_pages || null,
          question_paper_url: paper.full_paper_pdf_url || null, evidence: finding || notice || null,
          units: [],
        };
        const unmatchedSections = new Set((report?.sections || []).map((section) => section.id));
        const groups = new Map();
        for (const unit of questions) {
          const matches = sectionsFor(unit, report);
          for (const match of matches.matches) unmatchedSections.delete(match.section.id);
          const detail = {
            question_id: unit.question_id, question_number: unit.question_number, part_label: unit.part_label,
            tier: questionTier(unit, bundle.papersById), section: unit.section || null, option: unit.option || null,
            route: unit.route || null, module: unit.module_id || (row.modules.length === 1 ? row.modules[0] : null),
            ...(matches.matches.length ? { sections: matches.matches.map(({ section, relation }) => ({ id: section.id, relation })) } : {}),
            ...unitCoverage(unit, report, matches, source, finding, availability),
          };
          row.units.push(detail);
          if (browserMode && row.source_verified && fixturePriority.includes(detail.kind)) {
            const card = cardsByUnit.get(unit.question_id);
            const linked = Boolean(card.is_linked_group);
            const direct = !linked && !unit.depends_on_question_ids?.length;
            if (direct || linked) {
              const fixture = {
                subject_id: subjectId, paper_id: id, question_id: unit.question_id, card_id: card.question_id,
                card_attribute: linked ? 'data-group' : 'data-card', linked, year: row.year,
                sample: population === 'samples', module: detail.module, tier: detail.tier,
                mode: browserMode, href: links.practice({ subject: subjectId, mode: browserMode, tier: detail.tier }),
                feedback: detail.kind, match_sections: detail.sections || [],
                source_kind: row.source_kind, source_url: row.source_url, pages: detail.pages || [],
                secondary_page_links: detail.secondary_page_links || [],
              };
              if (!browserExamples[subjectId] || fixtureOrder(fixture, browserExamples[subjectId]) < 0) {
                browserExamples[subjectId] = fixture;
              }
            }
          }
          const key = [population, row.level, qualification, detail.tier, row.component, detail.module, detail.option, detail.route]
            .filter(Boolean).join(' / ');
          if (!groups.has(key)) groups.set(key, []);
          groups.get(key).push(detail);
        }
        if (!questions.length) groups.set([population, row.level, qualification, row.tier, row.component, ...row.modules]
          .filter(Boolean).join(' / '), []);
        const nonPracticeSections = new Set();
        if (unmatchedSections.size) {
          const excluded = { ...report, sections: report.sections.filter((section) => unmatchedSections.has(section.id)) };
          for (const questionId of paper.question_ids || []) {
            if (cardsByUnit.has(questionId)) continue;
            for (const { section } of sectionsFor(bundle.questionsById.get(questionId), excluded).matches) {
              nonPracticeSections.add(section.id);
              unmatchedSections.delete(section.id);
            }
          }
        }
        row.sections_on_non_practice_units = [...nonPracticeSections];
        row.unmatched_sections = [...unmatchedSections];
        addStats(bank[population], row, row.units, cards);
        for (const [key, units] of groups) {
          addStats(bank.breakdown[key] ||= summary(), row, units, 0);
        }
        papers.push(row);
      }
      bank.status = subject.has_written_exam === false ? 'no_written_bank'
        : bank.practice.papers ? 'practice'
          : bank.samples.scored_units ? 'samples_only'
            : bank.samples.papers || bank.catalogue.papers ? 'catalogue_only' : 'empty';
      // The audit visits every bank once. Release its parsed papers before loading the next.
      invalidateContent();
    }
    if (filter && !Object.keys(subjects).length) throw new Error(`No subject or pack folder matches ${filter}`);
    if (!filter) {
      for (const id of Object.keys(reportIndex.papers)) {
        if (!seen.has(id)) issues.push({ paper_id: id, reason: 'Indexed report has no active or catalogued paper' });
      }
    }
    return {
      revision: spawnSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).stdout?.trim() || null,
      subjects, papers, issues, browser_examples: browserExamples,
      evidence_outside_inventory: Object.fromEntries(
        Object.entries({ ...shared.outside_active_packs, ...Object.fromEntries(evidence) }).filter(([id]) => !seen.has(id)),
      ),
    };
  } finally {
    globalThis.fetch = realFetch;
  }
}

function rowView(bank) {
  const { availability, coverage, papers, scored_units, cards, unresolved_matches, no_question_comment } = bank.practice;
  return {
    status: bank.status, papers, scored_units, cards,
    exact_inline: coverage.exact_inline,
    broader_inline: broaderKinds.reduce((sum, key) => sum + coverage[key], 0),
    targeted_page: coverage.targeted_page, full_pdf: coverage.full_pdf, unmentioned: coverage.unmentioned,
    published_unintegrated: coverage.published_unintegrated,
    verified_unpublished_units: coverage.verified_unpublished, unverified_units: coverage.availability_unverified,
    verified_unpublished_papers: availability.verified_unpublished, searched_not_found_papers: availability.searched_not_found,
    unverified_papers: availability.linked_unverified + availability.unverified,
    unresolved_matches, no_question_comment, sample_papers: bank.samples.papers, sample_units: bank.samples.scored_units,
    catalogue_papers: bank.catalogue.papers,
  };
}

const reportColumns = {
  papers: 'Papers', scored_units: 'Units', exact_inline: 'Exact inline', broader_inline: 'Broader inline',
  targeted_page: 'Page link', full_pdf: 'Full PDF', unmentioned: 'Undiscussed without overview',
  published_unintegrated: 'Published, missing integration', verified_unpublished_units: 'Unpublished',
  unverified_units: 'Unverified', unresolved_matches: 'Unresolved scope',
  sample_papers: 'Sample papers', sample_units: 'Sample units', catalogue_papers: 'Catalogue-only papers',
};
const transition = (before, after) => before === after ? String(after) : `${before ?? '—'} → ${after ?? '—'}`;
const markdownRow = (cells) => `| ${cells.map((cell) => String(cell).replaceAll('|', '\\|')).join(' | ')} |`;

function bankName(bank) {
  const suffix = { no_written_bank: ' (no written bank)', samples_only: ' (samples only)', catalogue_only: ' (catalogue only)' };
  return `${bank.board} ${bank.level} ${bank.subject} (${bank.spec_code})${suffix[bank.status] || ''}`;
}

function markdownBanks(audit, baseline, headings, view, keep = () => true) {
  const columns = Object.entries(headings);
  const ids = new Set([...Object.keys(audit.subjects), ...Object.keys(baseline?.subjects || {})]);
  const rows = [
    markdownRow(['Bank', ...columns.map(([, label]) => label)]),
    markdownRow(['---', ...columns.map(() => '---:')]),
  ];
  for (const id of ids) {
    const bank = audit.subjects[id] || baseline.subjects[id];
    const after = audit.subjects[id] && view(audit.subjects[id]);
    const before = baseline?.subjects[id] && view(baseline.subjects[id]);
    if (!keep(after) && !keep(before)) continue;
    rows.push(markdownRow([bankName(bank),
      ...columns.map(([key]) => baseline ? transition(before?.[key], after?.[key]) : after?.[key]),
    ]));
  }
  return rows;
}

function totalsOf(audit) {
  const keys = [...Object.keys(reportColumns), 'no_question_comment'];
  return Object.values(audit.subjects).reduce((sum, bank) => {
    const row = rowView(bank);
    for (const key of keys) sum[key] += row[key];
    return sum;
  }, zero(keys));
}

function printMarkdown(audit, baseline) {
  const availabilityColumns = {
    verified_published: 'Verified published', verified_unpublished: 'Publisher confirmed unpublished',
    searched_not_found: 'Searched, no report found', linked_unverified: 'Configured, unverified link',
    unverified: 'Availability unverified', no_question_comment: 'Units without scoped commentary',
  };
  const after = totalsOf(audit);
  const before = baseline ? totalsOf(baseline) : null;
  const count = (key) => {
    const afterShown = after[key].toLocaleString('en-GB');
    return before ? transition(before[key].toLocaleString('en-GB'), afterShown) : afterShown;
  };
  const rows = [
    '# Examiner-report coverage',
    '',
    ...(baseline?.revision ? [`Baseline \`${baseline.revision}\`.`] : []),
    ...(audit.revision ? [`Comparison \`${audit.revision}\`.`] : []),
    ...(baseline ? ['Changed figures show before → after.'] : []),
    '',
    `${Object.keys(audit.subjects).length} registered subjects cover ${count('papers')} administered Practice papers and ${count('scored_units')} scored units. The official sample inventory covers ${count('sample_papers')} papers and ${count('sample_units')} scored units.`,
    '',
    `Exact inline feedback covers ${count('exact_inline')} units, broader inline feedback covers ${count('broader_inline')}, page-specific links cover ${count('targeted_page')}, and ${count('full_pdf')} units have a full-PDF link as their strongest available feedback.`,
    '',
    'Papers are unique administered Practice paper IDs. Units are individual scored question IDs. Linked parts can appear on one card and each scored part counts once.',
    'Sample papers and scored units are included in the separate specimen columns. Catalogue-only entries have no eligible scored units.',
    '',
    'The unit coverage columns are exclusive from Exact inline through Unverified. Broader inline covers shared questions, parent parts, whole questions on split cards, sections and paper overviews.',
    'Unresolved scope counts units without a scoped match on incomplete reports. It can overlap with paper overviews and full-PDF links. A configured full-PDF link can still need publisher verification.',
    '',
    ...markdownBanks(audit, baseline, reportColumns, rowView),
    '',
    '## Broader inline feedback on administered papers',
    '',
    'Each unit counts once at its strongest inline scope. Whole question includes feedback on split cards. Paper overview is the broadest scope.',
    '',
    ...markdownBanks(audit, baseline, {
      shared_inline: 'Shared', parent_inline: 'Parent part', question_inline: 'Whole question',
      section_inline: 'Section', paper_inline: 'Paper overview',
    }, ({ practice }) => practice.coverage, (row) => row && broaderKinds.some((key) => row[key] > 0)),
    '',
    '## Publisher availability for administered Practice papers',
    '',
    'Units without scoped commentary counts units from reports marked complete, including units whose panel offers a general overview. A publisher notice confirms that a report was unpublished. An unsuccessful source search leaves publication unconfirmed.',
    '',
    ...markdownBanks(audit, baseline, availabilityColumns, ({ practice }) => ({
      ...practice.availability, no_question_comment: practice.no_question_comment, papers: practice.papers,
    }), (row) => row?.papers > 0),
    '',
    '## Official specimen, sample and exemplar papers',
    '',
    'Sample papers can appear here without scored Practice units. Publisher answer commentary, when separately documented, appears in the paper-level JSON audit.',
    '',
    ...markdownBanks(audit, baseline, {
      papers: 'Sample papers', scored_units: 'Sample units', ...availabilityColumns,
      exact_inline: 'Exact inline', broader_inline: 'Broader inline', targeted_page: 'Page link',
      full_pdf: 'Full PDF', unmentioned: 'Undiscussed without overview',
    }, ({ samples }) => ({
      ...samples.availability, papers: samples.papers, scored_units: samples.scored_units,
      no_question_comment: samples.no_question_comment,
      exact_inline: samples.coverage.exact_inline,
      broader_inline: broaderKinds.reduce((sum, key) => sum + samples.coverage[key], 0),
      targeted_page: samples.coverage.targeted_page, full_pdf: samples.coverage.full_pdf, unmentioned: samples.coverage.unmentioned,
    }), (row) => row?.papers > 0),
  ];
  console.log(rows.join('\n'));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: {
      all: { type: 'boolean' }, json: { type: 'boolean' }, markdown: { type: 'boolean' },
      root: { type: 'string' }, compare: { type: 'string' }, evidence: { type: 'string', multiple: true },
    },
  });
  if (positionals.length > 1) throw new Error('Supply at most one subject ID or pack folder');
  if (values.compare && !values.markdown) throw new Error('--compare requires --markdown');
  const root = values.root ? resolve(values.root) : fileURLToPath(new URL('../../', import.meta.url));
  const { papers, ...audit } = await buildCoverage(root, positionals[0], values.evidence || []);
  if (values.json) console.log(JSON.stringify({ ...audit, ...(values.all ? { papers } : {}) }, null, 2));
  else if (values.markdown) printMarkdown(audit, values.compare ? readJson(resolve(values.compare)) : null);
  else {
    if (values.all) console.table(papers.map(({ units, ...paper }) => ({
      paper_id: paper.paper_id, population: paper.population, scored_units: units.length,
      availability: paper.availability, report_status: paper.report_status,
    })));
    console.table(Object.fromEntries(Object.entries(audit.subjects).map(([id, bank]) => [id, rowView(bank)])));
  }
  if (audit.issues.length) {
    if (!values.json) console.error(audit.issues);
    process.exitCode = 1;
  }
}
