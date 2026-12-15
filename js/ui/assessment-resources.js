import { html, isSafeUrl } from '../core/dom.js';
import { isAqaFurtherMathsPaper3Option } from '../engine/paper-choice.js';

const isSynergyPaper4 = paper => /^AQA_8465_2025_JUNE_4[FH]$/.test(paper?.paper_id);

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

export function practiceFormulaeLinks(papers, { marking = false } = {}) {
  const includeTables = papers.some(usesPearsonTables);
  if (marking && !includeTables) return '';
  const resources = papers.flatMap(paper =>
    (paper?.assessment_resources || []).filter(resource => resource.kind === 'formulae_sheet'));
  if (includeTables) resources.unshift(pearsonTables);
  if (papers.some(isAqaFurtherMathsPaper3Option)) resources.unshift(fmfb16);
  const links = renderResourceLinks(resources, { className: 'btn btn--sm' });
  return links.length ? html`<div class="row row--tight">${links}</div>` : '';
}

export function assessmentResourceLinks(paper, { review = false, className = 'btn' } = {}) {
  const resources = (paper?.assessment_resources || []).filter(resource => (resource.kind === 'transcript') === review);
  if (!review) {
    if (usesPearsonTables(paper)) resources.unshift(pearsonTables);
    if (isAqaFurtherMathsPaper3Option(paper)) resources.unshift(fmfb16);
    resources.push(
      { url: paper?.insert_pdf_url, label: 'Official insert (PDF)' },
      { url: paper?.resource_booklet_pdf_url, label: 'Official resource booklet (PDF)' },
      { url: paper?.data_sheet_url, label: 'Official data sheet (PDF)' },
    );
  }
  return renderResourceLinks(resources, { className, paper });
}

function renderResourceLinks(resources, { className, paper }) {
  const seen = new Set();
  return resources.filter(({ url }) => {
    if (!isSafeUrl(url) || seen.has(url)) return false;
    seen.add(url);
    return true;
  }).map(({ kind, label, url }) => {
    const formulae = url === fmfb16.url ? ' btn--fmfb16' : '';
    const wrapInsert = kind === 'insert' && isSynergyPaper4(paper) ? ' btn--wrap-label' : '';
    return html`<a class="${className}${formulae}${wrapInsert}" href="${url}" target="_blank" rel="noopener">${label}</a>`;
  });
}

export function synergyPracticeResourcePanel(papers) {
  const unique = new Map(papers.filter(isSynergyPaper4).map(paper => [paper.paper_id, paper]));
  if (!unique.size) return '';
  return html`<section class="stack stack--sm" aria-label="Paper reference sheets" data-synergy-practice-inserts>
    ${[...unique.values()].map(paper => html`<div class="row row--tight">
      ${unique.size > 1 ? html`<span class="small muted">${paper.tier}</span>` : ''}
      ${assessmentResourceLinks(paper, { className: 'btn btn--sm' })}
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
