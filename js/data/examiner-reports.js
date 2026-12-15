// The "Examiner's report" panel: the official report's comments on one question or part.
// Report text is split per paper by tools/reports/extract.py into data/reports/<slug>/<PAPER>.json
// and listed in data/reports/index.json. Excerpts load when a panel opens.
// Views render a placeholder with reportPanel(); observeExaminerReports() fills it in, the
// same way source images are hydrated, so opening a report never redraws the page.
import { html, setHtml } from '../core/dom.js';
import { groupSections, pageLink, reportScopeReviewedFor, sectionsFor } from '../engine/examiner-report.js';
import { icon } from '../ui/icons.js';
import { zoomButton } from '../ui/zoom.js';

let indexPromise = null;
let indexed = null;
const reports = new Map();
const resolved = new Map(); // paper id -> report or null, once loaded (lets a redraw show it at once)
const panels = new Map(); // panel key -> { units, paper, view, label, group }

async function getJson(path) {
  const response = await fetch(path, { cache: 'no-cache' });
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}

/** Load the report catalogue before drawing links and controls. */
export function loadReportIndex() {
  // A failed fetch is not cached: the next visit asks again. Until then the index reads as
  // `failed`, so a missing report is reported as "couldn't load", never as "no comments".
  indexPromise ||= getJson('data/reports/index.json').then((index) => {
    indexed = index;
    return index;
  }, () => {
    indexPromise = null;
    return { papers: {}, failed: true };
  });
  return indexPromise;
}

export function reportSourceUrl(paper) {
  if (!paper || indexed?.unavailable?.[paper.paper_id]) return null;
  return pageLink(indexed?.papers?.[paper.paper_id]?.source_url || paper.examiner_report_url);
}

export function reportArchiveDetails(paper) {
  const entry = indexed?.papers?.[paper?.paper_id];
  return entry?.source_host === 'public_archive' ? { publisherSummaryUrl: pageLink(entry.publisher_summary_url) } : null;
}

export async function loadReport(paper) {
  const id = paper.paper_id;
  if (!reports.has(id)) {
    const pending = loadReportIndex().then(async (index) => {
      if (index.failed) throw new Error('The examiner report catalogue could not load');
      const entry = index.papers?.[id];
      if (!entry) return null;
      if (!/^[a-z][a-z0-9]*\/[A-Z0-9_]+\.json$/.test(entry.file)) throw new Error('Invalid examiner report path');
      const report = await getJson(`data/reports/${entry.file}`);
      if (report.format !== 'examiner-report-text-v1' || report.paper_id !== id ||
          report.subject_id !== paper.subject_id || report.source_url !== reportSourceUrl(paper) ||
          !Array.isArray(report.sections) || (report.verified_undiscussed_question_ids !== undefined &&
            !Array.isArray(report.verified_undiscussed_question_ids))) {
        throw new Error('Examiner report does not match this paper');
      }
      return report;
    }).then((report) => {
      resolved.set(id, report);
      return report;
    }).catch((error) => {
      reports.delete(id);
      throw error;
    });
    reports.set(id, pending);
  }
  return reports.get(id);
}

export const hasExaminerReport = (paper) => Boolean(reportSourceUrl(paper));

export function reportLabel(paper, report) {
  const kind = report?.source_kind || indexed?.papers?.[paper?.paper_id]?.source_kind;
  return kind === 'sample_commentary' ? 'Sample-answer commentary' : 'Examiner’s report';
}

/**
 * Placeholder for a question's (or a linked group's) report comments.
 * view: 'question' when the question is showing (adds a "contains answers" note),
 * 'scheme' when the mark scheme is. A verified inline report lets demos show an
 * exact excerpt without adding a paper to the site-wide report catalogue.
 */
export function reportPanel({ key, units, paper, view = 'question', label = '', group = false, closeAttr = null, lazy = false, verifiedReport = null }) {
  if (!verifiedReport && !hasExaminerReport(paper)) return '';
  const panel = { units, paper, view, label, group };
  panels.set(key, panel);
  const ready = !lazy && (verifiedReport || resolved.has(paper.paper_id));
  const title = reportLabel(paper, verifiedReport);
  return html`<section class="erpanel" data-er-panel="${key}" ${ready ? html`data-er-bound="true"` : ''} aria-label="${title}${label ? ` for ${label}` : ''}" tabindex="-1">
    <header class="erpanel__head">
      <span class="erpanel__title">${icon('book', { size: 15 })} ${title}${label ? html`<span class="muted"> · ${label}</span>` : ''}</span>
      ${closeAttr ? html`<button type="button" class="erpanel__close" ${closeAttr} aria-label="Close the ${title.toLowerCase()}">${icon('x', { size: 16 })}</button>` : ''}
    </header>
    ${view === 'question' ? html`<p class="erpanel__warn small">${icon('info', { size: 13 })} Examiners discuss the answers here. Try the question first.</p>` : ''}
    <div class="erpanel__body" data-er-body aria-live="polite">${ready ? render(panel, verifiedReport || resolved.get(paper.paper_id)) : html`<p class="small muted">Loading the examiners’ comments…</p>`}</div>
  </section>`;
}

export function reportQuestionLabel(question) {
  const number = String(question.question_number ?? '').trim();
  const part = String(question.part_label || '').replace(/\s+/g, '');
  const decimal = part.match(/^(\d+)\.(\d+)$/);
  if (decimal && Number(decimal[1]) === Number(number)) return `Q${decimal[1].padStart(2, '0')}.${decimal[2]}`;
  const numberedPart = part.match(/^(\d+)(?=\()/)?.[1];
  return `Q${number}${numberedPart && Number(numberedPart) === Number(number) ? part.slice(numberedPart.length) : part}`;
}
const partName = (part) => part.part_label || `Question ${part.question_number}`;
const displayOrder = { own: 0, whole: 1, parent: 2, section: 3 };
const ordered = (matches) => [...matches].sort((a, b) => displayOrder[a.relation] - displayOrder[b.relation]);
const wholeQuestionNote = 'The examiner report comments on the whole question.';
const otherWholeQuestionNote = 'The report gives feedback on the whole question. It has no separate comment for this part here.';
const wholeQuestionFallbackNote = (report) => ['sample_commentary', 'qualification_summary'].includes(report?.source_kind)
  ? otherWholeQuestionNote : wholeQuestionNote;

const SAFE_IMG = /^[a-z][a-z0-9]*\/img\/[A-Za-z0-9_]+\.webp$/;

/** Crops of the printed report, used where equations would not survive as text. The
 *  "Enlarge" button opens them in the site's zoom viewer (js/ui/zoom.js), which phones need. */
function crops(images, alt, title = 'Examiner’s report') {
  const shown = (images || []).filter((image) => SAFE_IMG.test(image.src));
  if (!shown.length) return '';
  return html`<div class="er-crops" data-zoom-src="${title}">
    <div data-zoom-body>${shown.map((image) => html`<img class="er-crop" src="data/reports/${image.src}" width="${image.w}" height="${image.h}" loading="lazy" decoding="async" alt="${alt}">`)}</div>
    ${zoomButton('examiner’s comment')}
  </div>`;
}

function paragraphs(paras) {
  const out = [];
  let list = null;
  for (const para of paras || []) {
    if (para.img?.length) {
      if (list) { out.push(html`<ul>${list}</ul>`); list = null; }
      out.push(crops(para.img, para.t));
      continue;
    }
    if (para.k === 'li') { (list ||= []).push(html`<li>${para.t}</li>`); continue; }
    if (list) { out.push(html`<ul>${list}</ul>`); list = null; }
    out.push(para.k === 'h' ? html`<p class="er-sec__sub">${para.t}</p>` : html`<p>${para.t}</p>`);
  }
  if (list) out.push(html`<ul>${list}</ul>`);
  return out;
}

function sourceForSection(report, section) {
  if (section?.source_url && section.source_url !== report.source_url) {
    return report.sources?.find((source) => source.source_url === section.source_url)?.source_url;
  }
  return report.source_url;
}

function sectionBlock(section, report, { relation = 'own', showSource = false } = {}) {
  const paras = section.paras || [];
  const unique = (kind) => [...new Map(paras.filter((para) => para.k === kind).map((para) => [para.t, para])).values()];
  const tips = unique('tip');
  const examples = unique('ex');
  const figures = section.figures || [];
  const pagesFor = (type) => [...new Set(figures.filter((figure) => (figure.kind || 'candidate_response') === type)
    .flatMap((figure) => figure.pages || [figure.page]))];
  const source = sourceForSection(report, section);
  const links = (pages) => source ? pages.map((page, i) => html`${i ? ' · ' : ''}<a href="${pageLink(source, page)}" target="_blank" rel="noopener">Page ${page}</a>`) : [];
  const figurePages = pagesFor('candidate_response');
  const responseLinks = links(figurePages.length ? figurePages : section.pages?.slice(0, 1) || []);
  const responseLabel = report.source_kind === 'sample_commentary' ? 'Example responses' : 'Candidate responses';
  const diagramLinks = links(pagesFor('examiner_diagram'));
  const sectionNames = [...new Set((section.targets || []).map((target) => target.section).filter(Boolean))];
  const sectionScope = sectionNames.length === 1 ? `Section ${sectionNames[0]}` : `Sections ${sectionNames.join(' and ')}`;
  const badge = section.feedback_scope === 'question_type' ? 'On this question type'
    : relation === 'whole' ? 'On the whole question' : relation === 'parent' ? 'On a broader part'
    : relation === 'section' ? `On ${sectionScope} as a whole` : '';
  const shared = section.targets?.length > 1;
  const page = section.pages?.[0];
  const pageOnly = !paras.length && !section.img?.length && page;
  const sourceAdjective = report.source_host === 'public_archive' ? 'archived' : 'official';
  const exemplars = (section.exemplar_links || []).map((entry) => ({...entry, url: pageLink(entry.source_url, entry.page)})).filter((entry) => entry.url);
  return html`<article class="er-sec">
    <p class="er-sec__head">${section.heading}${badge ? html`<span class="er-sec__badge">${badge}</span>` : ''}${shared ? html`<span class="er-sec__badge">Shared feedback</span>` : ''}</p>
    ${section.img?.length
      ? crops(section.img, paras.filter((para) => para.k !== 'tip' && para.k !== 'ex').map((para) => para.t).join(' '), `Examiner’s report · ${section.heading}`)
      : paragraphs(paras.filter((para) => para.k !== 'tip' && para.k !== 'ex'))}
    ${pageOnly && source ? html`<p class="small">Read in the ${sourceAdjective} ${reportLabel(null, report).toLowerCase()} · ${links(section.pages)}</p>` : ''}
    ${tips.map((tip) => tip.img?.length
      ? html`<div class="er-tip"><strong>Examiner tips</strong>${crops(tip.img, tip.t)}</div>`
      : html`<p class="er-tip"><strong>Examiner tip</strong> ${tip.t}</p>`)}
    ${examples.length
      ? html`<details class="er-ex"><summary>Comments on example responses</summary>
          <ul>${examples.map((example) => html`<li>${example.img?.length ? crops(example.img, example.t) : example.t}</li>`)}</ul>
          ${responseLinks.length ? html`<p class="small muted">${responseLabel} in the ${sourceAdjective} PDF · ${responseLinks}</p>` : ''}
        </details>`
      : figurePages.length ? html`<p class="small er-sec__fig">${icon('file', { size: 13 })} ${responseLabel} in the ${sourceAdjective} PDF · ${responseLinks}</p>` : ''}
    ${diagramLinks.length ? html`<p class="small er-sec__fig">Examiner diagram in the ${sourceAdjective} PDF · ${diagramLinks}</p>` : ''}
    ${exemplars.length ? html`<p class="small muted">Sample-answer commentary · ${exemplars.map((entry, i) => html`${i ? ' · ' : ''}<a href="${entry.url}" target="_blank" rel="noopener">Page ${entry.page}</a>`)}</p>` : ''}
    ${page && source && !pageOnly && (relation === 'section' || showSource) ? html`<p class="small muted">Official source · ${links(section.pages)}</p>` : ''}
  </article>`;
}

function sourceLine(report, paper, section) {
  const page = section?.pages?.[0];
  const link = pageLink(report ? sourceForSection(report, section) : reportSourceUrl(paper), page);
  const board = paper.board === 'Edexcel' ? 'Pearson Edexcel' : paper.board;
  const label = report?.source_kind === 'qualification_summary' ? 'qualification-wide examiner summary' : reportLabel(paper, report).toLowerCase();
  const who = [board, label].filter(Boolean).join(' ');
  const fullLabel = reportLabel(paper, report) === 'Sample-answer commentary' ? 'Open the full commentary' : 'Open the full report';
  const reproduced = Boolean(section?.img?.length || section?.paras?.length)
    && !['page_only', 'pdf_only', 'unreadable'].includes(report?.coverage_status);
  const archived = report?.source_host === 'public_archive';
  const publisherSummary = pageLink(report?.publisher_summary_url);
  return html`<p class="erpanel__src small muted">From the ${archived ? 'archived' : 'official'} ${who}${paper.year ? `, ${paper.series && paper.series !== 'Demo' ? `${paper.series} ` : ''}${paper.year}` : ''}${reproduced ? ', reproduced as printed' : ''}.
    ${link ? html`<a href="${link}" target="_blank" rel="noopener">${page ? `Open page ${page}` : fullLabel} ${icon('external', { size: 12 })}</a>` : ''}
    ${publisherSummary ? html` · <a href="${publisherSummary}" target="_blank" rel="noopener">Open OCR’s qualification summary</a>` : ''}</p>`;
}

function noComment(report, paper, units) {
  const overviewPage = report.general?.pages?.[0];
  const overviewUrl = overviewPage ? pageLink(sourceForSection(report, report.general), overviewPage) : null;
  const overviewLabel = report.source_kind === 'qualification_summary'
    ? 'General feedback on this qualification' : 'General feedback on this paper';
  const general = report.general?.paras?.length ? html`<details class="er-general"><summary>${overviewLabel}</summary>${paragraphs(report.general.paras)}</details>`
    : overviewUrl ? html`<p class="small"><a href="${overviewUrl}" target="_blank" rel="noopener">${overviewLabel} · Page ${overviewPage}</a></p>` : '';
  const paperOnly = ['page_only', 'pdf_only', 'unreadable'].includes(report.coverage_status);
  const selection = units.length === 1 ? (units[0].part_label ? 'this part' : 'this question') : 'these parts';
  const omission = report.source_kind === 'sample_commentary' ? `The published sample-answer commentary gives no separate feedback for ${selection}.`
    : `The examiners gave no separate feedback for ${selection} in their report.`;
  const message = report.source_kind === 'qualification_summary' ? 'The board published a summary for the whole qualification.'
    : report.coverage_status === 'general_only' ? 'This report gives general feedback on the paper.'
    : report.coverage_status === 'pdf_only' ? 'The report is available as a full PDF.'
    : units.every((unit) => reportScopeReviewedFor(unit, report)) ? omission
    : `Open the ${report.source_host === 'public_archive' ? 'archived' : 'official'} PDF for any further feedback on this question.`;
  return html`<p>${message}</p>${general}${sourceLine(report, paper, paperOnly ? null : report.general)}`;
}

function render(panel, report) {
  const { units, paper, group } = panel;
  if (!report) {
    return html`<p>The report is available as a full PDF.</p>${sourceLine(null, paper)}`;
  }
  if (group) {
    const { whole, sectionWide, perPart } = groupSections(units, report);
    const matches = ordered([...perPart.values()].flatMap((entry) => entry.matches));
    const sourceSection = matches.find((match) => match.relation === 'own')?.section || whole[0]
      || matches[0]?.section || sectionWide[0];
    if (!sourceSection) return noComment(report, paper, units);
    const sourceUrl = pageLink(report.source_url);
    const blocks = [];
    for (const part of units) {
      const entry = perPart.get(part.question_id);
      const partMatches = ordered(entry.matches);
      const partFeedback = partMatches.some((match) => match.relation === 'own' || match.relation === 'parent');
      const wholeFeedback = whole.length || partMatches.some((match) => match.relation === 'whole');
      blocks.push(html`<p class="er-part">${part.part_label ? `Part ${partName(part)}` : partName(part)}</p>`);
      if (part.part_label && !partFeedback && wholeFeedback) {
        blocks.push(html`<p class="small muted">${wholeQuestionFallbackNote(report)}</p>`);
      } else if (!partMatches.length) {
        blocks.push(html`<p class="small muted">${sourceUrl && !reportScopeReviewedFor(part, report)
          ? html`<a href="${sourceUrl}" target="_blank" rel="noopener">Check the full PDF for this part</a>`
          : 'No separate feedback for this part.'}</p>`);
      }
      for (const match of partMatches) {
        const first = match.firstShownWith && units.find((unit) => unit.question_id === match.firstShownWith);
        blocks.push(first
          ? html`<p class="small muted er-sec">The comment on ${match.section.heading} is shown with part ${partName(first)} above.</p>`
          : sectionBlock(match.section, report, { relation: match.relation, showSource: match.section !== sourceSection }));
      }
    }
    for (const section of whole) blocks.push(sectionBlock(section, report, { relation: 'whole', showSource: section !== sourceSection }));
    for (const section of sectionWide) blocks.push(sectionBlock(section, report, { relation: 'section' }));
    return html`${blocks}${sourceLine(report, paper, sourceSection)}`;
  }
  const [unit] = units;
  const { matches, parts } = sectionsFor(unit, report);
  if (!matches.length) return noComment(report, paper, units);
  const inDisplayOrder = ordered(matches);
  const [first] = inDisplayOrder;
  const hasOwnFeedback = matches.some((match) => match.relation === 'own');
  const hasParentFeedback = matches.some((match) => match.relation === 'parent');
  const note = unit.part_label && !hasOwnFeedback && hasParentFeedback ? 'The report covers the broader part that includes this one.'
    : unit.part_label && !hasOwnFeedback && !hasParentFeedback && matches.some((match) => match.relation === 'whole')
      ? wholeQuestionFallbackNote(report) : '';
  return html`${note ? html`<p class="small muted">${note}</p>` : ''}
    ${inDisplayOrder.map((match) => sectionBlock(match.section, report, {
      relation: !parts.length && !unit.part_label && match.relation === 'whole' ? 'own' : match.relation,
      showSource: match !== first,
    }))}
    ${sourceLine(report, paper, first.section)}`;
}

async function hydrate(element) {
  const panel = panels.get(element.dataset.erPanel);
  const body = element.querySelector('[data-er-body]');
  if (!panel || !body) return;
  try {
    setHtml(body, render(panel, await loadReport(panel.paper)));
  } catch {
    setHtml(body, html`<p>The examiners’ comments couldn’t load. Check your connection and try again.</p>${sourceLine(null, panel.paper)}`);
  }
}

export function observeExaminerReports(root = document) {
  const run = () => {
    for (const element of root.querySelectorAll('[data-er-panel]')) {
      if (element.dataset.erBound || element.closest('details.erfold:not([open])')) continue;
      element.dataset.erBound = 'true';
      hydrate(element);
    }
  };
  const observer = new MutationObserver(run);
  observer.observe(root, { childList: true, subtree: true });
  root.addEventListener('toggle', run, true);
  run();
  return () => {
    observer.disconnect();
    root.removeEventListener('toggle', run, true);
  };
}

/** After a view redraws, bring a newly opened panel into view without jumping if it is visible. */
export function revealPanel(root, key) {
  requestAnimationFrame(() => {
    const panel = [...root.querySelectorAll('[data-er-panel]')].find((element) => element.dataset.erPanel === key);
    if (!panel) return;
    panel.querySelector('.erpanel__close')?.focus({ preventScroll: true });
    const box = panel.getBoundingClientRect();
    if (box.top < 0 || box.top > window.innerHeight - 80) panel.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  });
}

/**
 * Closed-by-default report for screens that already show the mark scheme (a session after
 * "Mark scheme", the marking step and the results review). It only appears once the scheme
 * is revealed, never while a test is running.
 */
export function reportFold({ key, units, paper, group = false }) {
  if (!hasExaminerReport(paper)) return '';
  return html`<details class="erfold" data-er-fold="${key}">
    <summary>${icon('book', { size: 15 })} ${reportLabel(paper)}</summary>
    ${reportPanel({ key: `fold:${key}`, units, paper, view: 'scheme', label: group ? '' : reportQuestionLabel(units[0]), group, lazy: true })}
  </details>`;
}
