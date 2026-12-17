import { isPaperMaterial, isReferenceSheet, isReviewResource } from '../engine/question-resources.js';
import { html, isSafeUrl } from '../core/dom.js';
import { isAqaFurtherMathsPaper3Option } from '../engine/paper-choice.js';

const isSynergyPaper4 = paper => /^AQA_8465_2025_JUNE_4[FH]$/.test(paper?.paper_id);

// Keep the explanation with the paper, including for students using a PDF.
// Choices omitted by the school's route are handled by the set text controls.
export function paperCoverageDetails(paper) {
  const reasons = new Map();
  for (const item of paper.excluded_questions || []) {
    if (item.reason_type === 'option_not_in_route' || !item.reason || !item.question_number) continue;
    const missing = item.missing_stimulus?.join(', ');
    const reason = missing ? `${missing}. ${item.reason}` : item.reason;
    const marks = Number.isFinite(item.marks) ? ` (${item.marks} ${item.marks === 1 ? 'mark' : 'marks'})` : '';
    if (!reasons.has(reason)) reasons.set(reason, []);
    reasons.get(reason).push(`Q${item.question_number}${item.part_label || ''}${marks}`);
  }
  let coverage = paper.practice_coverage_note;
  // Some earlier imports already enumerate each question in the summary.
  // Shorten only when the entire list is reproduced by the details below.
  const list = (paper.excluded_questions || []).map(q => `Q${q.question_number}: ${q.reason}`).join(' ');
  if (reasons.size && coverage?.endsWith(list) && paper.excluded_questions.every(q => reasons.has(q.reason))) {
    coverage = coverage.slice(0, -list.length).trim();
  }
  const notes = new Set([!paper.is_sample && paper.sample_note, paper.source_note, paper.pre_release_article_note,
    paper.specification_note, paper.marks_note, coverage, paper.coverage_note].filter(Boolean));
  if (!notes.size && !reasons.size) return '';
  return html`${[...notes].map(note => html`<p class="small muted">${note}</p>`)}
    ${reasons.size ? html`<details class="small">
      <summary>Which questions are left out and why?</summary>
      ${[...reasons].map(([reason, parts]) => html`<p><strong>${parts.join(', ')}</strong> · ${reason}</p>`)}
    </details>` : ''}`;
}

const fmfb16 = {
  url: 'https://filestore.aqa.org.uk/resources/mathematics/AQA-AS-A-FMATHS-FORMULAE.PDF',
  label: 'Formulae booklet (FMFB16)',
};

// Pearson booklet P54458A covers both UK qualifications at AS and A level.
const pearsonTables = {
  url: 'https://qualifications.pearson.com/content/dam/pdf/A%20Level/Mathematics/2017/specification-and-sample-assesment/pearson-edexcel-a-level-gce-in-mathematics-formulae-book.pdf',
  label: 'Mathematical formulae and statistical tables (PDF)',
};

function usesPearsonTables(paper) {
  return (paper?.subject_id === 'EDX_ALEVEL_MATH_9MA0' && /^[89]MA0$/.test(paper.spec_code))
    || (paper?.subject_id === 'EDX_ALEVEL_FMATH_9FM0' && /^[89]FM0$/.test(paper.spec_code));
}

// Combined papers put this in Section B. Standalone Mechanics papers put it on the cover.
function edexcelMechanicsNote(papers) {
  const mechanics = papers.some(paper => paper?.subject_id === 'EDX_ALEVEL_MATH_9MA0'
    && ((paper.spec_code === '9MA0' && ['03', '32'].includes(paper.paper_code))
      || (paper.spec_code === '8MA0' && ['02', '22'].includes(paper.paper_code))));
  return mechanics ? html`<span class="small" data-mechanics-instruction>For Edexcel Maths mechanics questions that require a numerical value of <i>g</i>, use 9.8 m s⁻² and give your answer to 2 or 3 significant figures unless otherwise stated.</span>` : '';
}

export function practiceFormulaeLinks(papers, { marking = false } = {}) {
  const includeTables = papers.some(usesPearsonTables);
  if (marking && !includeTables) return '';
  const resources = papers.flatMap(paper =>
    (paper?.assessment_resources || []).filter(resource => !isSynergyPaper4(paper) && isReferenceSheet(resource)));
  if (includeTables) resources.unshift(pearsonTables);
  if (papers.some(isAqaFurtherMathsPaper3Option)) resources.unshift(fmfb16);
  const links = renderResourceLinks(resources, { className: 'btn btn--sm' });
  return links.length ? html`<div class="row row--tight">${links}${edexcelMechanicsNote(papers)}</div>` : '';
}

export function assessmentResourceLinks(paper, { review = false, className = 'btn' } = {}) {
  const resources = (paper?.assessment_resources || []).filter(resource => isReviewResource(resource) === review);
  if (!review) {
    if (usesPearsonTables(paper)) resources.unshift(pearsonTables);
    if (isAqaFurtherMathsPaper3Option(paper)) resources.unshift(fmfb16);
    resources.push(
      { url: paper?.insert_pdf_url, label: 'Official insert (PDF)' },
      { url: paper?.resource_booklet_pdf_url, label: 'Official resource booklet (PDF)' },
      { url: paper?.data_sheet_url, label: 'Official data sheet (PDF)' },
    );
  }
  const links = renderResourceLinks(resources, { className, paper });
  const instruction = !review && edexcelMechanicsNote([paper]);
  if (instruction) links.push(instruction);
  return links;
}

function renderResourceLinks(resources, { className, paper }) {
  const seen = new Set();
  return resources.filter(({ url }) => {
    if (!isSafeUrl(url) || seen.has(url)) return false;
    seen.add(url);
    return true;
  }).map(({ kind, label, url }) => {
    const formulae = url === fmfb16.url ? ' btn--fmfb16' : '';
    const wrapLabel = url === pearsonTables.url || kind === 'question_archive' || kind === 'science_sheet' || (kind === 'insert' && isSynergyPaper4(paper)) ? ' btn--wrap-label' : '';
    return html`<a class="${className}${formulae}${wrapLabel}" href="${url}" target="_blank" rel="noopener">${label}</a>`;
  });
}

// These Geography inserts are shared by a whole paper rather than indexed on each part.
const isEduqasGeography = paper => /^EDUQAS_GCSE_GEOG_C11[12]QS$/.test(paper?.subject_id);
const embeddedBooklet = (resource, paper) => resource.kind === 'resource_booklet'
  && resource.url?.startsWith(paper.full_paper_pdf_url?.split('#')[0] + '#page=');

export function practiceReferencePanel(papers, { questions = [], includeSynergy = true } = {}) {
  const selected = new Set(questions.map(q => q.paper_id));
  const unique = new Map(papers.filter(paper => paper && (isSynergyPaper4(paper) ? includeSynergy
    : isEduqasGeography(paper) || selected.has(paper.paper_id)
      || paper.assessment_resources?.some(resource => embeddedBooklet(resource, paper))))
    .map(paper => [paper.paper_id, paper]));
  const rows = [...unique.values()].flatMap(paper => {
    if (isSynergyPaper4(paper)) return [{ paper, links: assessmentResourceLinks(paper, { className: 'btn btn--sm' }) }];
    const parts = questions.filter(question => question.paper_id === paper.paper_id);
    const inserts = (paper.assessment_resources || []).filter(resource => isPaperMaterial(resource)
      && !(parts.length && parts.every(part => (part.context?.official_resources || [])
        // The generic question-paper link opens the cover. A resource
        // booklet in that same PDF can start dozens of pages later.
        .some(item => embeddedBooklet(resource, paper) ? item.url === resource.url
          : item.url?.split('#')[0] === resource.url?.split('#')[0]))));
    const links = renderResourceLinks(inserts, { className: 'btn btn--sm', paper });
    return links.length ? [{ paper, links }] : [];
  });
  if (!rows.length) return '';
  return html`<section class="stack stack--sm" aria-label="Paper reference sheets" data-synergy-practice-inserts>
    ${rows.map(({ paper, links }) => html`<div class="row row--tight">
      ${!isSynergyPaper4(paper) ? html`<span class="small muted">${paper.subject} · ${paper.title}</span>`
        : rows.length > 1 ? html`<span class="small muted">${paper.tier}</span>` : ''}
      ${links}
    </div>`)}
  </section>`;
}

export function installAssessmentAudioBounds(root = document) {
  let active;
  const removed = new MutationObserver(() => {
    if (!active?.isConnected) {
      active?.pause();
      active = null;
      removed.disconnect();
    }
  });
  root.addEventListener('play', ({ target }) => {
    if (!target.matches?.('audio[data-assessment-audio]')) return;
    if (active && active !== target) active.pause();
    active = target;
    removed.observe(root, { childList: true, subtree: true });
  }, true);
  root.addEventListener('pause', ({ target }) => {
    if (active !== target || !target.paused) return;
    active = null;
    removed.disconnect();
  }, true);

  function enforce(event) {
    const audio = event.target;
    if (!audio.matches?.('audio[data-clip-start]') || audio.readyState < 1) return;
    const start = Number(audio.dataset.clipStart);
    const end = audio.dataset.clipEnd === '' ? Infinity : Number(audio.dataset.clipEnd);
    if (audio.currentTime + 0.05 < start) audio.currentTime = start;
    if (audio.currentTime < end) return;
    if (event.type !== 'play') audio.pause();
    audio.currentTime = start;
  }
  for (const event of ['play', 'seeking', 'timeupdate']) root.addEventListener(event, enforce, true);
}
