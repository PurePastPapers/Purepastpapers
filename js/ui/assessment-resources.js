import { html, isSafeUrl } from '../core/dom.js';
import { isAqaFurtherMathsPaper3Option } from '../engine/paper-choice.js';

const fmfb16 = {
  url: 'https://filestore.aqa.org.uk/resources/mathematics/AQA-AS-A-FMATHS-FORMULAE.PDF',
  label: 'Formulae booklet (FMFB16)',
};

export function furtherMathsOptionBooklet(papers) {
  return papers.some(isAqaFurtherMathsPaper3Option)
    ? html`<div class="row row--tight"><a class="btn btn--sm btn--fmfb16" href="${fmfb16.url}" target="_blank" rel="noopener">${fmfb16.label}</a></div>`
    : '';
}

export function assessmentResourceLinks(paper, { review = false, className = 'btn' } = {}) {
  const resources = (paper?.assessment_resources || []).filter(resource => (resource.kind === 'transcript') === review);
  if (!review) {
    if (isAqaFurtherMathsPaper3Option(paper)) resources.unshift(fmfb16);
    resources.push(
      { url: paper?.insert_pdf_url, label: 'Official insert (PDF)' },
      { url: paper?.resource_booklet_pdf_url, label: 'Official resource booklet (PDF)' },
      { url: paper?.data_sheet_url, label: 'Official data sheet (PDF)' },
    );
  }
  const seen = new Set();
  return resources.filter(({ url }) => {
    if (!isSafeUrl(url) || seen.has(url)) return false;
    seen.add(url);
    return true;
  }).map(({ label, url }) => html`<a class="${className}${url === fmfb16.url ? ' btn--fmfb16' : ''}" href="${url}" target="_blank" rel="noopener">${label}</a>`);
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
