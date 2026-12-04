/** Validate staged native packs against separately reviewed source metadata. Reads no document bytes. */
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { officialResourceUrl } from '../../js/engine/question-resources.js';

const referenceKinds = new Set([
  'insert', 'data_booklet', 'formulae_sheet', 'equations_sheet', 'periodic_table', 'reference',
]);
const unique = (items) => new Set(items).size === items.length;
const digest = (value) => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);
const positive = (value) => Number.isInteger(value) && value > 0;
const key = ({ specification, series, component, edition, variant }) =>
  JSON.stringify([specification, series, component, edition, variant]);
const same = (left, right) => JSON.stringify(left) === JSON.stringify(right);
const hasPages = (pages, document) => Array.isArray(pages) && pages.length > 0
  && unique(pages) && pages.every((page, index) => positive(page)
    && page <= document?.page_count && (index === 0 || pages[index - 1] < page));
const sourcePages = (regions = []) => [...new Set(regions.map(({ page }) => page))];
const urls = (resources = []) => resources.map(({ url }) => url);
const byId = (rows, field) => new Map(rows.map((row) => [row[field], row]));

function matchesSourceLink(link, document, page) {
  if (!officialResourceUrl(link) || !officialResourceUrl(document?.url)) return false;
  const parsed = new URL(link);
  const fragment = parsed.hash;
  parsed.hash = '';
  return parsed.href === new URL(document.url).href
    && (page === undefined ? fragment === '' : fragment === `#page=${page}`);
}

export function validateImport({ specs, packs, documents, reviews }, qualifications) {
  const issues = [];
  const error = (id, message) => issues.push({ level: 'error', id, message });
  const components = new Map(qualifications.map(({ specification, components }) => [specification, components]));
  const formIsValid = (form) => components.get(form?.specification)?.includes(form.component)
    && /^(?:\d{4}-(?:0[1-9]|1[0-2])|sample-\d+|specimen)$/.test(form.series)
    && typeof form.edition === 'string' && form.edition.trim()
    && typeof form.variant === 'string' && form.variant.trim();
  const specIndex = createSpecIndex();
  for (const spec of specs) specIndex.add(spec);

  const papers = packs.flatMap((pack) => pack.papers);
  const questions = packs.flatMap((pack) => pack.questions);
  const papersById = byId(papers, 'paper_id');
  const questionMap = byId(questions, 'question_id');
  const documentMap = byId(documents, 'id');
  const reviewMap = byId(reviews, 'paper_id');
  for (const [name, rows, index] of [
    ['paper', papers, papersById], ['question', questions, questionMap],
    ['document', documents, documentMap], ['review', reviews, reviewMap],
  ]) {
    if (rows.length !== index.size) error(name, `Duplicate ${name} identities.`);
  }
  const fileUrls = new Set();
  for (const document of documents) {
    if (!document.id || !officialResourceUrl(document.url) || !digest(document.sha256)
      || !positive(document.page_count) || !Array.isArray(document.forms)
      || !document.forms.length || !document.forms.every(formIsValid)) {
      error(document.id, 'Document needs a public HTTPS URL, SHA-256, page count and explicit form applicability.');
    } else {
      const parsed = new URL(document.url);
      if (fileUrls.has(parsed.href)) error(document.id, 'Use one document identity per full-file URL and explicit form applicability.');
      fileUrls.add(parsed.href);
      if (parsed.hash || parsed.username || parsed.password || !unique(document.forms.map(key))) {
        error(document.id, 'Document must use its full-file URL and list each applicable form once.');
      }
      const commonComputingEvidence = ['mark_scheme', 'examiner_report'].includes(document.kind)
        && document.forms.every((form) => form.specification === '8525' && /^1[ABC]$/.test(form.component))
        && new Set(document.forms.map((form) => key({ ...form, component: '1' }))).size === 1;
      if (document.forms.length > 1 && !referenceKinds.has(document.kind) && !commonComputingEvidence) {
        error(document.id, 'Only explicit common 8525 Paper 1 schemes and reports may span assessment forms.');
      }
    }
  }

  function ref(id, form, kind, owner) {
    const document = documentMap.get(id);
    if (!document || document.kind !== kind || !(Array.isArray(document.forms) && document.forms.some((scope) => key(scope) === key(form)))) {
      error(owner, `Document ${id} does not match the reviewed ${kind} form.`);
      return undefined;
    }
    return document;
  }

  if (!papers.length) error('import', 'Supply at least one staged paper.');
  const subjectIds = new Set([...papers, ...questions].map((row) => row.subject_id));
  for (const subjectId of subjectIds) {
    const subjectPapers = papers.filter((paper) => paper.subject_id === subjectId);
    const units = questions.filter((question) => question.subject_id === subjectId);
    issues.push(...validateBundle({
      subject: { subject_id: subjectId }, papers: subjectPapers, questions: units,
      questionsById: byId(units, 'question_id'),
    }, specIndex));
  }

  const seenForms = new Set();
  const reviewedQuestions = new Set();
  const sharing = new Map();
  for (const review of reviews) {
    const paper = papersById.get(review.paper_id);
    const form = review.form;
    if (!paper || !formIsValid(form)) {
      error(review.paper_id, 'Review needs an existing paper and a known qualification, series, component, edition and variant.');
      continue;
    }
    const formKey = key(form);
    if (seenForms.has(formKey)) error(paper.paper_id, 'The reviewed assessment form is duplicated.');
    seenForms.add(formKey);
    const suffix = form.component.at(-1);
    const tier = suffix === 'F' ? 'Foundation' : suffix === 'H' ? 'Higher' : undefined;
    const month = String(paper.series).toLowerCase();
    const monthCode = { june: '06', november: '11', october: '10', january: '01', march: '03', may: '05' }[month];
    const packSeries = monthCode ? `${paper.year}-${monthCode}` : paper.series;
    if (paper.board !== 'AQA' || paper.level !== 'GCSE' || paper.spec_code !== form.specification
      || paper.qualification_code !== form.specification || String(paper.paper_code).replaceAll('/', '') !== form.component.replaceAll('/', '')
      || packSeries !== form.series || (paper.tier ?? undefined) !== tier) {
      error(paper.paper_id, 'Pack paper identity disagrees with the reviewed form.');
    }
    if (!positive(review.printed_marks) || review.printed_marks !== paper.total_marks) {
      error(paper.paper_id, 'Paper mark cap differs from reviewed source.');
    }
    const prompt = ref(review.question_document, form, 'question_paper', paper.paper_id);
    const scheme = ref(review.scheme_document, form, 'mark_scheme', paper.paper_id);
    if (!matchesSourceLink(paper.full_paper_pdf_url, prompt) || !matchesSourceLink(paper.full_mark_scheme_pdf_url, scheme)) {
      error(paper.paper_id, 'Full paper and scheme links must name the matched source files.');
    }

    const references = [];
    for (const { document: id, kind } of review.required_resources ?? []) {
      if (!referenceKinds.has(kind)) {
        error(paper.paper_id, `Document ${id} is not an unscored assessment reference.`);
        continue;
      }
      const document = ref(id, form, kind, paper.paper_id);
      const visible = [...urls(paper.assessment_resources), paper.data_sheet_url,
        paper.insert_pdf_url, paper.resource_booklet_pdf_url];
      if (!document || !visible.some((url) => matchesSourceLink(url, document))) {
        error(paper.paper_id, `Required ${kind} ${id} is absent from the paper resources.`);
      } else references.push(document);
    }
    const ids = review.units.map((unit) => unit.question_id);
    if (!unique(ids) || !same(ids, paper.question_ids)) {
      error(paper.paper_id, 'Reviewed unit IDs must match the pack in printed order, exactly once.');
    }
    const positions = new Map(ids.map((id, index) => [id, index]));
    const labels = new Set();
    for (const evidence of review.units) {
      const id = evidence.question_id;
      const unit = questionMap.get(id);
      if (!unit || reviewedQuestions.has(id) || unit.paper_id !== paper.paper_id) {
        error(id, 'Reviewed unit must identify one scored record in this paper.');
        continue;
      }
      reviewedQuestions.add(id);
      const label = unit.part_label ?? unit.question_number;
      if (!evidence.label || labels.has(evidence.label) || label !== evidence.label
        || unit.qualification_code !== form.specification || (unit.tier ?? undefined) !== tier) {
        error(id, 'Printed part, qualification or tier does not match, or this part is already scored.');
      }
      labels.add(evidence.label);
      if (!positive(evidence.marks) || evidence.marks !== unit.marks
        || evidence.scheme?.label !== evidence.label || evidence.scheme?.marks !== evidence.marks) {
        error(id, 'Question and scheme must agree on the exact printed part and mark cap.');
      }
      const provenance = unit.provenance ?? {};
      for (const [document, pages, link, checksum, regions] of [
        [prompt, evidence.pages, provenance.question_source_url, provenance.question_source_sha256, provenance.source_regions],
        [scheme, evidence.scheme?.pages, provenance.scheme_source_url, provenance.scheme_source_sha256, provenance.scheme_regions],
      ]) {
        if (!hasPages(pages, document) || !matchesSourceLink(link, document, pages?.[0])
          || checksum !== document?.sha256 || !same(sourcePages(regions), pages)) {
          error(id, 'Source or scheme provenance must match reviewed pages, file identity and checksum.');
        }
      }
      if (evidence.context_pages?.length && (!hasPages(evidence.context_pages, prompt)
        || !same(sourcePages(provenance.context_regions), evidence.context_pages)
        || !(unit.context?.stem_image_url || unit.context?.shared_stem_html || unit.context?.full_question_image_url))) {
        error(id, 'Required earlier question context or diagram pages are missing.');
      }
      if (unit.include_in_custom_pool !== false && (unit.context?.required_stimulus_unavailable
        || references.some((document) => !urls(unit.context?.official_resources).some((url) => matchesSourceLink(url, document))))) {
        error(id, 'An attemptable unit needs every required stimulus and learner reference link.');
      }
      const dependencies = unit.depends_on_question_ids ?? [];
      if (!same(dependencies, evidence.dependencies ?? []) || !dependencies.every((dependency, index) =>
        positions.get(dependency) < positions.get(id)
        && (index === 0 || positions.get(dependencies[index - 1]) < positions.get(dependency))
        && (unit.include_in_custom_pool === false
          || (questionMap.get(dependency)?.include_in_custom_pool !== false
            && !questionMap.get(dependency)?.context?.required_stimulus_unavailable)))) {
        error(id, 'Prerequisite answers must match review, be available, and occur earlier in printed order.');
      }
      if (evidence.report) {
        const { document, pages, scope, label: target, url } = evidence.report;
        const report = ref(document, form, 'examiner_report', id);
        const validTarget = scope === 'paper' ? target == null
          : scope === 'question' ? target === unit.question_number
          : scope === 'part' && target === label;
        if (!validTarget || !hasPages(pages, report) || !matchesSourceLink(url, report, scope === 'paper' ? undefined : pages?.[0])) {
          error(id, 'Report target, link or page range does not match its declared scope.');
        }
      }
      if (evidence.asset_group) {
        const group = sharing.get(evidence.asset_group) ?? [];
        group.push({ id, form, tier, marks: evidence.marks, assets: evidence.asset_digests });
        sharing.set(evidence.asset_group, group);
      }
    }
  }
  for (const [group, members] of sharing) {
    const [first] = members;
    if (members.length !== 2 || !first.assets || !['prompt', 'scheme', 'context'].every((name) => digest(first.assets[name]))
      || new Set(members.map(({ tier }) => tier)).size !== 2 || members.some((member) =>
        !member.tier || member.form.specification !== first.form.specification
        || member.form.series !== first.form.series || member.form.edition !== first.form.edition
        || member.form.variant !== first.form.variant || member.form.component.slice(0, -1) !== first.form.component.slice(0, -1)
        || member.marks !== first.marks || !['prompt', 'scheme', 'context'].every((name) => member.assets?.[name] === first.assets[name]))) {
      error(group, 'Shared scored assets require otherwise identical Foundation and Higher forms, reviewed marks and digests within one specification.');
    }
  }

  for (const paper of papers) {
    if (!reviewMap.has(paper.paper_id)) error(paper.paper_id, 'Missing source review.');
    const marks = (paper.question_ids ?? []).reduce((sum, id) => sum + (questionMap.get(id)?.marks ?? 0), 0);
    const eligible = (paper.question_ids ?? []).filter((id) => questionMap.get(id)?.include_in_custom_pool !== false)
      .reduce((sum, id) => sum + (questionMap.get(id)?.marks ?? 0), 0);
    if (paper.coverage_status === 'partial') {
      if (!(marks <= paper.total_marks && eligible < paper.total_marks
        && paper.available_marks === eligible && paper.practice_coverage_note?.trim())) {
        error(paper.paper_id, 'Partial paper needs the verified available marks and a coverage explanation.');
      }
    } else if (marks !== paper.total_marks || eligible !== marks) {
      error(paper.paper_id, 'Complete paper marks must reconcile to available scored units.');
    }
  }
  for (const question of questions) {
    if (!reviewedQuestions.has(question.question_id)) error(question.question_id, 'Missing reviewed scoring unit.');
  }
  return issues;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [input] = process.argv.slice(2);
  if (!input) {
    console.error('Usage: node tools/aqa-gcse-source-audit/validate-import.mjs <staged-import.json>');
    process.exitCode = 2;
  } else {
    const read = async (path) => JSON.parse(await readFile(path, 'utf8'));
    const [{ qualifications }, evidence] = await Promise.all([
      read(new URL('../../docs/audits/gcse-aqa-stem/release-holds.json', import.meta.url)),
      read(input),
    ]);
    const issues = validateImport(evidence, qualifications);
    console.log(JSON.stringify(issues, null, 2));
    process.exitCode = Number(issues.some(({ level }) => level === 'error'));
  }
}
