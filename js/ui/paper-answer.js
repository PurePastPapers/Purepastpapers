// "Attach answer from paper": button, page thumbnails, full-size viewer and the file picker.
// Used by Practice (js/ui/views/practice.js), homework (views/homework.js) and the
// teacher's homework review. Storage lives in js/data/paper-answers.js.
import { html } from '../core/dom.js';
import { MAX_PAGES, pageUrl } from '../data/paper-answers.js';
import { icon } from './icons.js';
import { openModal } from './ui.js';

export const ACCEPT = 'application/pdf,.pdf,image/*';

export const attachButton = (attrs) => html`<button type="button" class="btn btn--sm" data-paper-attach ${attrs}>${icon('paperclip', { size: 15 })} Attach answer from paper</button>`;
export const attachHint = () => html`<p class="small paper-attach__hint">Did it on paper? Add a PDF or photos of your working, up to ${MAX_PAGES} pages.</p>`;

/**
 * Thumbnails of an answer's pages. `editable` adds remove buttons, "Add a page" and the
 * actions row; `status` is a short line under the pages (e.g. "Saved to your account").
 */
export function paperPanel(record, { editable = false, busy = '', status = '', note = '', title = 'Your paper answer', big = false } = {}) {
  const pages = record?.pages || [];
  if (!pages.length && !busy) return '';
  const count = pages.length === 1 ? '1 page' : `${pages.length} pages`;
  return html`<div class="paper-answer${big ? ' paper-answer--big' : ''}" aria-busy="${Boolean(busy)}">
    <div class="paper-answer__head"><h4 class="paper-answer__title">${title}${pages.length ? ` · ${count}` : ''}</h4></div>
    ${pages.length ? html`<div class="paper-answer__pages">
      ${pages.map((page, index) => html`<figure class="paper-answer__page">
        <button type="button" class="paper-answer__open" data-paper-view="${index}" aria-label="View page ${index + 1} full size"><img alt="Page ${index + 1} of your paper answer" data-paper-path="${page.path}" width="${page.width}" height="${page.height}"></button>
        ${editable && !busy ? html`<button type="button" class="paper-answer__x" data-paper-remove="${index}" aria-label="Remove page ${index + 1}">${icon('x', { size: 14 })}</button>` : ''}
        <figcaption>Page ${index + 1}</figcaption>
      </figure>`)}
      ${editable && !busy && pages.length < MAX_PAGES ? html`<button type="button" class="paper-answer__add" data-paper-add><b aria-hidden="true">+</b>Add a page</button>` : ''}
    </div>` : ''}
    ${busy ? html`<p class="small paper-answer__busy" role="status">${busy}</p>`
      : status ? html`<p class="paper-answer__status small" role="status">${icon('check', { size: 13 })} ${status}</p>`
        : note ? html`<p class="small muted paper-answer__note">${note}</p>` : ''}
    ${editable && !busy ? html`<div class="paper-answer__actions small">
      <button type="button" class="linkbtn" data-paper-view="0">View full size</button>
      <button type="button" class="linkbtn" data-paper-replace>Replace all</button>
      <button type="button" class="linkbtn" data-paper-clear>Remove paper answer</button>
    </div>` : ''}
  </div>`;
}

/** Fill in thumbnails under `root` that have no picture yet. */
export function hydratePaperImages(root) {
  for (const image of root.querySelectorAll('img[data-paper-path]:not([src])')) {
    const path = image.dataset.paperPath;
    image.src = 'data:image/gif;base64,R0lGODlhAQABAAAAACw=';
    pageUrl({ path }).then((url) => {
      if (image.isConnected && image.dataset.paperPath === path) image.src = url;
    }).catch(() => { image.alt = 'This page could not be loaded'; });
  }
}

/** Load local-only pages (guest/demo) by their object URL instead of downloading. */
export function hydrateRecordImages(root, record) {
  for (const page of record?.pages || []) {
    if (!page.url) continue;
    for (const image of root.querySelectorAll('img[data-paper-path]')) if (image.dataset.paperPath === page.path) image.src = page.url;
  }
  hydratePaperImages(root);
}

/** Full-size pages in a modal, starting at `start`. */
export async function openPaperViewer(record, { start = 0, title = 'Your paper answer' } = {}) {
  const pages = record?.pages || [];
  if (!pages.length) return;
  await openModal({
    title,
    wide: true,
    body: html`<div class="paper-viewer">${pages.map((page, index) => html`<figure class="paper-viewer__page" data-paper-page="${index}">
      <img alt="Page ${index + 1}" data-paper-path="${page.path}" width="${page.width}" height="${page.height}"><figcaption class="small muted">Page ${index + 1} of ${pages.length}</figcaption></figure>`)}</div>`,
    onOpen: (dialog) => {
      hydrateRecordImages(dialog, record);
      dialog.querySelector(`[data-paper-page="${start}"]`)?.scrollIntoView({ block: 'start' });
    },
  });
}

/** One hidden file input for a view; `pick(meta)` opens it and resolves with the chosen files. */
export function createFilePicker(root) {
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = ACCEPT;
  input.multiple = true;
  input.hidden = true;
  input.setAttribute('aria-hidden', 'true');
  root.append(input);
  let pending = null;
  input.addEventListener('change', () => {
    const files = [...(input.files || [])];
    input.value = '';
    const resolve = pending;
    pending = null;
    resolve?.(files);
  });
  input.addEventListener('cancel', () => { const resolve = pending; pending = null; resolve?.([]); });
  return {
    pick() {
      pending?.([]);
      return new Promise((resolve) => {
        pending = resolve;
        if (!input.isConnected) root.append(input);
        input.click();
      });
    },
    destroy() { pending?.([]); pending = null; input.remove(); },
  };
}
