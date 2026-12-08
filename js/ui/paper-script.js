// Whole-paper scripts: a pupil who sat a past paper on paper attaches the whole script once,
// then says which questions are on each page. Marking shows each question's pages beside its
// mark scheme (views/session.js) and the Data Hub opens the script from the paper's row
// (views/hub.js). Storage: js/data/paper-answers.js (key script|<session id>|paper).
import { html } from '../core/dom.js';
import { scriptExpiry } from '../data/paper-answers.js';
import { hydrateRecordImages, openPaperViewer } from './paper-answer.js';
import { icon } from './icons.js';
import { openModal } from './ui.js';

const plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;
const fmtDay = (date) => date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });

/** "Kept until 27 Feb 2027" for a saved script. */
export const keptUntil = (record) => {
  const expiry = scriptExpiry(record);
  return expiry ? `Kept until ${fmtDay(expiry)}. Your marks stay after that.` : 'Kept for 90 days. Your marks stay after that.';
};

const pageImage = (page, index, urls) => html`<img alt="Page ${index + 1} of your script" ${page.blob ? html`src="${urls.get(page)}"` : html`data-paper-path="${page.path}"`} width="${page.width}" height="${page.height}">`;

/**
 * Ask which questions are on each page. `pages` are pages already saved ({ path, q }) or new
 * ({ blob }); `questions` is [{ id, label }] in paper order. Resolves with the pages, each
 * with its `q` list, or null when cancelled.
 */
export async function openScriptTagger({ pages, questions, title = 'Attach your written answers', subtitle = '' }) {
  const urls = new Map(pages.filter((page) => page.blob).map((page) => [page, URL.createObjectURL(page.blob)]));
  const tags = pages.map((page) => [...(page.q || [])].filter((id) => questions.some((question) => question.id === id)));
  if (!tags.some((list) => list.length) && questions.length) tags[0] = [questions[0].id];
  const labelOf = new Map(questions.map((question) => [question.id, question.label]));
  const order = new Map(questions.map((question, index) => [question.id, index]));
  let selected = 0;

  // A page with nothing on it yet starts where the page before it ended.
  const select = (index) => {
    selected = index;
    if (!tags[index].length) {
      const before = tags.slice(0, index).reverse().find((list) => list.length);
      if (before) tags[index] = [before.reduce((last, id) => (order.get(id) > order.get(last) ? id : last))];
    }
  };
  const summary = () => {
    const missing = questions.filter((question) => !tags.some((list) => list.includes(question.id)));
    return `${plural(pages.length, 'page')} · ${missing.length
      ? `${plural(missing.length, 'question')} with no page yet${missing.length <= 6 ? `: ${missing.map((question) => question.label).join(', ')}` : ''} (fine if you left them out)`
      : `all ${plural(questions.length, 'question')} have a page ✓`}`;
  };
  const tile = (page, index) => html`<div class="script-tag__page${index === selected ? ' is-selected' : ''}">
    <button type="button" class="script-tag__open" data-tag-page="${index}" aria-pressed="${index === selected}" aria-label="Page ${index + 1}: choose its questions">${pageImage(page, index, urls)}</button>
    <span class="script-tag__n small">Page ${index + 1}</span>
    <span class="script-chips">${tags[index].length
      ? [...tags[index]].sort((a, b) => order.get(a) - order.get(b)).map((id) => html`<span class="script-chip is-on">${labelOf.get(id)}</span>`)
      : html`<span class="small muted">No questions yet</span>`}</span>
  </div>`;
  const picker = () => html`<p class="small"><b>Page ${selected + 1}:</b> which questions are on it?</p>
    <div class="script-chips">${questions.map((question) => html`<button type="button" class="script-chip${tags[selected].includes(question.id) ? ' is-on' : ''}" data-tag-q="${question.id}" aria-pressed="${tags[selected].includes(question.id)}">${question.label}</button>`)}</div>`;

  try {
    return await openModal({
      title,
      wide: true,
      body: html`<div class="script-tag">
        ${subtitle ? html`<p class="small muted script-tag__sub">${subtitle}</p>` : ''}
        <p class="small">Tap a page, then tap the questions on it. Each page starts where the last one ended, so usually you only fix the odd one.</p>
        <div class="script-tag__grid" data-tag-grid>${pages.map(tile)}</div>
        <div class="script-tag__picker" data-tag-picker>${picker()}</div>
        <p class="small muted" data-tag-summary>${summary()}</p>
      </div>`,
      actions: [
        { label: 'Cancel', cancel: true },
        { label: 'Save pages', variant: 'primary', collect: () => pages.map((page, index) => Object.assign(page, { q: [...tags[index]].sort((a, b) => order.get(a) - order.get(b)) })) },
      ],
      onOpen: (dialog) => {
        const grid = dialog.querySelector('[data-tag-grid]');
        const redraw = () => {
          const scroll = grid.scrollTop;
          grid.innerHTML = '';
          grid.insertAdjacentHTML('beforeend', String(html`${pages.map(tile)}`));
          dialog.querySelector('[data-tag-picker]').innerHTML = String(picker());
          dialog.querySelector('[data-tag-summary]').textContent = summary();
          hydrateRecordImages(grid, { pages: pages.filter((page) => !page.blob) });
          grid.scrollTop = scroll;
        };
        dialog.addEventListener('click', (event) => {
          const open = event.target.closest('[data-tag-page]');
          const chip = event.target.closest('[data-tag-q]');
          if (open) { select(Number(open.dataset.tagPage)); redraw(); }
          else if (chip) {
            const id = chip.dataset.tagQ;
            const list = tags[selected];
            tags[selected] = list.includes(id) ? list.filter((item) => item !== id) : [...list, id];
            redraw();
          }
        });
        hydrateRecordImages(grid, { pages: pages.filter((page) => !page.blob) });
      },
    });
  } finally {
    for (const url of urls.values()) URL.revokeObjectURL(url);
  }
}

/**
 * The script card. `sitting`: on the paper while it is being sat (attach now, tag at the
 * end); otherwise at the top of the marking and results screens.
 */
export function scriptCard(record, { busy = '', tagged = true, sitting = false } = {}) {
  const pages = record?.pages || [];
  if (sitting) {
    return html`<section class="script-sit${pages.length ? ' script-sit--done' : ''}" data-script-card>
      ${pages.length ? html`<div class="script-sit__thumbs">${pages.slice(0, 3).map((page, index) => html`<img alt="Page ${index + 1} of your script" data-paper-path="${page.path}" width="${page.width}" height="${page.height}">`)}</div>` : ''}
      <p class="script-sit__text">
        <b>${pages.length ? `Script attached · ${plural(pages.length, 'page')}` : 'Writing on paper?'}</b>
        <span class="small">${busy || (pages.length
          ? tagged ? 'When you finish, you\u2019ll say which questions are on each page, then see each answer beside its mark scheme.' : 'It is saved with this attempt.'
          : `Attach a PDF or photos of your script, now or when you finish (up to 40 pages).${tagged ? ' Each answer then shows beside its mark scheme, and AI can mark it.' : ''}`)}</span>
      </p>
      ${busy ? '' : pages.length
        ? html`<button type="button" class="btn btn--sm" data-script-add>Add pages</button><button type="button" class="btn btn--sm btn--ghost" data-script-view>View</button>`
        : html`<button type="button" class="btn" data-script-attach>${icon('paperclip', { size: 15 })} Attach your script</button>`}
    </section>`;
  }
  return html`<section class="card ruled stack script-card" data-script-card>
    <i class="tape tape--c" aria-hidden="true"></i>
    <div class="card__head"><h2 class="card__title">Your written answers</h2>${pages.length ? html`<span class="small muted">${plural(pages.length, 'page')}</span>` : ''}</div>
    ${busy ? html`<p class="small" role="status">${busy}</p>`
      : pages.length ? html`<p class="small">${tagged ? 'Each question shows its pages beside the mark scheme below.' : 'Your script is saved with this attempt.'} ${keptUntil(record)}</p>
        <div class="row row--tight">
          <button type="button" class="btn btn--sm" data-script-view>View pages</button>
          ${tagged ? html`<button type="button" class="btn btn--sm" data-script-tag>Change which questions are on each page</button>` : ''}
          <button type="button" class="btn btn--sm" data-script-add>Add pages</button>
          <button type="button" class="btn btn--sm btn--ghost" data-script-remove>Remove script</button>
        </div>`
        : html`<p class="small">Did this paper on paper? Add a PDF or photos of your script (up to 40 pages)${tagged ? ', say which questions are on each page, and see each answer beside its mark scheme while you mark' : ''}. Pages are kept for 90 days; your marks stay for good.</p>
        <div class="row row--tight"><button type="button" class="btn" data-script-attach>${icon('paperclip', { size: 15 })} Attach your script</button></div>`}
  </section>`;
}

/** A question's pages from the script, for a marking or review card. */
export function scriptPagesBlock(pages, questionId) {
  if (!pages.length) return '';
  return html`<div class="script-pages" data-script-pages="${questionId}">
    <p class="label">Your answer (${pages.length === 1 ? `page ${pages[0].number}` : `pages ${pages.map((page) => page.number).join(', ')}`})</p>
    ${pages.map((page) => html`<button type="button" class="script-pages__page" data-script-page="${page.number - 1}" aria-label="Open page ${page.number} full size"><img alt="Page ${page.number} of your script" data-paper-path="${page.path}" width="${page.width}" height="${page.height}"></button>`)}
  </div>`;
}

export const viewScript = (record, start = 0) => openPaperViewer(record, { start, title: `Your script · ${plural(record?.pages?.length || 0, 'page')}` });

/**
 * The Data Hub's script viewer: the questions with their marks down the side, the chosen
 * question's pages beside them. `questions` is [{ id, label, marks, max }].
 */
export async function openScriptViewer({ record, subtitle = '', questions = [], reviewHref = '' }) {
  const pages = (record?.pages || []).map((page, index) => ({ ...page, number: index + 1 }));
  const tagged = questions.filter((question) => pages.some((page) => (page.q || []).includes(question.id)));
  let current = tagged[0]?.id || '';
  const shown = () => (current ? pages.filter((page) => (page.q || []).includes(current)) : pages);
  const labelOf = new Map(questions.map((question) => [question.id, question.label]));
  const caption = (page) => `Page ${page.number}${(page.q || []).length ? ` · ${page.q.map((id) => labelOf.get(id)).filter(Boolean).join(', ')}` : ''}`;
  const list = () => html`<span class="small muted script-view__hint">Pick a question to see its page</span>${tagged.map((question) => html`<button type="button" class="script-view__q${question.id === current ? ' is-on' : ''}" data-view-q="${question.id}" aria-pressed="${question.id === current}">
      <b>${question.label}</b><small>page ${pages.filter((page) => (page.q || []).includes(question.id)).map((page) => page.number).join(', ')}</small><span>${question.marks == null ? '–' : question.marks}/${question.max}</span></button>`)}
    <button type="button" class="script-view__q${current ? '' : ' is-on'}" data-view-q="" aria-pressed="${!current}"><b>All pages</b><small></small><span>${pages.length}</span></button>`;
  const figures = () => html`${shown().map((page) => html`<figure><img alt="${caption(page)}" data-paper-path="${page.path}" width="${page.width}" height="${page.height}"><figcaption class="small muted">${caption(page)}</figcaption></figure>`)}`;
  await openModal({
    title: `Your script · ${plural(pages.length, 'page')}`,
    wide: true,
    body: html`<p class="small muted">${subtitle}</p>
      <div class="script-view">
        ${tagged.length ? html`<div class="script-view__list" data-view-list>${list()}</div>` : ''}
        <div class="script-view__pages" data-view-pages>${figures()}</div>
      </div>
      <p class="small muted">${keptUntil(record)}</p>
      ${reviewHref ? html`<p><a class="btn btn--sm btn--wrap-label" href="${reviewHref}">Review each question with its mark scheme</a></p>` : ''}`,
    onOpen: (dialog) => {
      hydrateRecordImages(dialog, record);
      dialog.addEventListener('click', (event) => {
        if (event.target.closest('a[href]')) { dialog.querySelector('[data-dismiss]')?.click(); return; }
        const button = event.target.closest('[data-view-q]');
        if (!button) return;
        current = button.dataset.viewQ;
        dialog.querySelector('[data-view-list]').innerHTML = String(list());
        dialog.querySelector('[data-view-pages]').innerHTML = String(figures());
        hydrateRecordImages(dialog, record);
      });
    },
  });
}
