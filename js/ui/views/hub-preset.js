// "Create a new preset" for the Data Hub: pick the tabs, what each tab shows, and name it.
// A live preview beside the choices draws the real Data Hub with the unsaved preset
// (#/hub?preview=…), so the student sees the page change as they tick things.
// #/hub/preset makes a new one; #/hub/preset?id=my-… edits or deletes one.

import { $, $$, html, on, setHtml } from '../../core/dom.js';
import { links } from '../../core/links.js';
import * as api from '../../data/api.js';
import { icon } from '../icons.js';
import { confirmDialog, pageHead, toast } from '../ui.js';
import {
  BUILDER_GROUPS, BUILDER_LABELS, FLASHCARD_MODULES, HUB_PRESETS, MAX_CUSTOM_PRESETS, ORDER_DEFAULTS, customPresets, encodePreview, normaliseModules, normaliseOrder, orderOf,
} from '../hub-presets.js?v=hub-builder-4';

const NAME_MAX = 24;
const RECENT_COUNTS = [3, 5, 8, 12];
const VIEW_LABELS = { topics: 'By topic', papers: 'By paper type', spec: 'By spec point', all: 'All three together' };
const VIEW_MODULE = { topics: 'breakdown.topics', papers: 'breakdown.papers', spec: 'breakdown.spec' };

export async function mount(element, context) {
  const progress = api.getProgress();
  const mine = customPresets(progress.preferences);
  const editing = mine.find((item) => item.id === context.query.id) || null;
  context.setTitle(editing ? `Edit ${editing.name}` : 'Create a new preset');

  if (!editing && mine.length >= MAX_CUSTOM_PRESETS) {
    setHtml(element, html`${pageHead({ title: 'Create a new preset', crumbs: [{ label: 'Data Hub', href: links.hub() }, { label: 'New preset' }] })}
      <section class="card ruled"><p>You already have ${MAX_CUSTOM_PRESETS} presets of your own. Open one in the Data Hub and use its pencil to change or delete it.</p>
      <p><a class="btn" href="${links.hub()}">Back to the Data Hub</a></p></section>`);
    return () => {};
  }

  // The preset being built. New ones start from Default, the view most students know.
  const state = editing
    ? { name: editing.name, start: null, modules: new Set(editing.modules), recentCount: editing.recentCount || 5, breakdownView: editing.breakdownView || 'topics', order: freshOrder(editing) }
    : { name: '', start: 'default', ...fromStart('default') };

  function fromStart(start) {
    if (start === 'blank') return { modules: new Set(), recentCount: 5, breakdownView: 'topics', order: freshOrder() };
    const base = HUB_PRESETS[start];
    return { modules: new Set(base.modules), recentCount: base.recentCount || 5, breakdownView: base.breakdownView || 'topics', order: freshOrder() };
  }
  function freshOrder(preset) {
    return Object.fromEntries(Object.keys(ORDER_DEFAULTS).map((list) => [list, orderOf(preset, list)]));
  }

  const has = (id) => state.modules.has(id);
  const tabOn = (group) => !group.tab || has(group.tab);
  const breakdownChoices = () => [...state.order.breakdown.map((id) => Object.keys(VIEW_MODULE).find((view) => VIEW_MODULE[view] === id)).filter((view) => has(VIEW_MODULE[view])), ...(has('breakdown.picker') ? ['all'] : [])];
  // The preview opens on the tab you last changed, so you see the change straight away.
  let previewTab = 'overview';
  const GROUP_TABS = { questions: 'questions', breakdown: 'topics', papers: 'papers', flashcards: 'flashcards' };
  function follow(node) {
    const groupId = node?.closest('[data-group]')?.dataset.group;
    if (!groupId) return;
    const item = BUILDER_GROUPS.find((entry) => entry.id === groupId);
    previewTab = item?.tab && has(item.tab) ? GROUP_TABS[groupId] : 'overview';
  }
  const previewHash = () => `#/hub?${previewTab !== 'overview' ? `tab=${previewTab}&` : ''}preview=${encodeURIComponent(encodePreview(snapshot()))}`;
  function snapshot() {
    const views = breakdownChoices();
    return { modules: normaliseModules([...state.modules]), recentCount: state.recentCount, breakdownView: views.includes(state.breakdownView) ? state.breakdownView : views[0], order: normaliseOrder(state.order) };
  }

  // ─────────────────────────── one tick box ───────────────────────────
  const grip = (label, disabled) => html`<button type="button" class="grip" data-grip aria-label="Move ${label}. Drag, or use the up and down arrow keys." title="Drag to move" ${disabled ? 'disabled' : ''}>${icon('grip', { size: 16 })}</button>`;
  function option(id, disabled, { sortable = false, children = [] } = {}) {
    const fixed = id === 'papers.history';
    const extra = id === 'overview.recent'
      ? html`<select class="select select--sm builder__count" data-recent aria-label="How many to show" ${disabled || !has(id) ? 'disabled' : ''}>
          ${RECENT_COUNTS.map((count) => html`<option value="${count}" ${count === state.recentCount ? 'selected' : ''}>last ${count}</option>`)}
        </select>`
      : '';
    const box = fixed
      ? html`<span class="check builder__fixed"><span class="builder__always">${icon('check', { size: 13 })}</span><span>${BUILDER_LABELS[id]} <span class="small muted">(always shown)</span></span></span>`
      : html`<label class="check"><input type="checkbox" data-module="${id}" ${has(id) ? 'checked' : ''} ${disabled ? 'disabled' : ''}><span>${BUILDER_LABELS[id]}</span></label>`;
    return html`<li class="builder__opt" ${sortable ? html`data-id="${id}"` : ''}>
      <div class="builder__row">${sortable ? grip(BUILDER_LABELS[id], disabled) : ''}${box}${extra}</div>
      ${children.length ? html`<ul class="builder__opts builder__opts--sub">${children.map((child) => option(child, disabled))}</ul>` : ''}
    </li>`;
  }
  const sortList = (list, disabled, children = {}) => html`<ul class="builder__opts" data-sort="${list}">${state.order[list].map((id) => option(id, disabled, { sortable: true, children: children[id] || [] }))}</ul>`;

  function group(item) {
    const on = tabOn(item);
    const views = breakdownChoices();
    return html`<section class="card ruled builder__group ${on ? '' : 'is-off'}" data-group="${item.id}" ${item.tab ? html`data-id="${item.tab}"` : ''}>
      <header class="builder__head">
        ${item.tab ? grip(`the ${item.title} tab`) : ''}
        <div class="builder__head-text">
          <h2 class="card__title">${item.tab ? html`${item.title} tab` : item.title}</h2>
          <p class="small muted">${item.note}</p>
        </div>
        ${item.tab
          ? html`<label class="switch"><input type="checkbox" role="switch" data-module="${item.tab}" ${on ? 'checked' : ''}><span class="switch__track" aria-hidden="true"></span><span class="sr-only">Show the ${item.title} tab</span></label>`
          : ''}
      </header>
      ${item.sections
        ? item.sections.map((section) => html`<h3 class="builder__sub">${section.title}</h3>${sortList(section.sort, Boolean(item.tab) && !on)}`)
        : item.sort
          ? html`${sortList(item.sort, !on, item.children)}${item.after ? html`<ul class="builder__opts">${item.after.map((id) => option(id, !on))}</ul>` : ''}`
          : item.options.length
            ? html`<ul class="builder__opts">${item.options.map((id) => option(id, !on))}</ul>`
            : html`<p class="small muted builder__nothing">${on ? 'Nothing else to choose: the tab shows everything.' : 'Off: this tab is hidden.'}</p>`}
      ${item.id === 'breakdown' && on && views.length
        ? html`<label class="builder__opens small"><span>Opens on</span>
            <select class="select select--sm" data-opens>${views.map((view) => html`<option value="${view}" ${view === snapshot().breakdownView ? 'selected' : ''}>${VIEW_LABELS[view]}</option>`)}</select>
          </label>`
        : ''}
      ${item.id === 'breakdown' && on && !views.length ? html`<p class="small form-error">Tick at least one breakdown, or switch the tab off.</p>` : ''}
    </section>`;
  }

  function startHint() {
    if (state.start === 'blank') return 'Nothing is ticked yet: add only what you want.';
    if (state.start) return `Everything ${HUB_PRESETS[state.start].label} shows is ticked. Untick what you don’t need.`;
    return 'Pick one to replace your choices below.';
  }
  function tabSummary() {
    const tabs = ['Overview', ...state.order.tabs.filter(has).map((id) => BUILDER_GROUPS.find((item) => item.tab === id).title)];
    return tabs.length === 1 ? 'One page, no tabs' : `${tabs.length} tabs: ${tabs.join(', ')}`;
  }

  function render() {
    setHtml(element, html`${pageHead({
        title: editing ? `Edit “${editing.name}”` : 'Create a new preset',
        sub: 'choose the tabs and what each one shows. The preview updates as you go.',
        crumbs: [{ label: 'Home', href: links.home() }, { label: 'Data Hub', href: links.hub() }, { label: editing ? 'Edit preset' : 'New preset' }],
      })}
      <div class="builder">
        <form class="builder__form" data-builder novalidate>
          <section class="card ruled builder__group builder__intro">
            <label class="field"><span class="field__label">Name</span>
              <input class="input" name="name" maxlength="${NAME_MAX}" placeholder="For example: Revision mode" value="${state.name}" autocomplete="off" required>
              <span class="field__hint">This is the name on its button, next to Light, Default and Advanced.</span>
            </label>
            <div class="field">
              <span class="field__label" id="start-label">${editing ? 'Start again from' : 'Start from'}</span>
              <div class="seg builder__start" role="radiogroup" aria-labelledby="start-label">
                ${[['blank', 'Blank'], ['light', 'Light'], ['default', 'Default'], ['advanced', 'Advanced']].map(([id, label]) => html`<button type="button" class="seg__opt" role="radio" aria-checked="${state.start === id}" data-start="${id}">${label}</button>`)}
              </div>
              <span class="field__hint" data-start-hint>${startHint()}</span>
            </div>
            <p class="small builder__tabs">${icon('layers', { size: 15 })} <span data-tab-summary>${tabSummary()}</span></p>
          </section>
          ${BUILDER_GROUPS.filter((item) => !item.tab).map(group)}
          <div class="builder__tabs-head"><h2 class="builder__sub">Tabs</h2><span class="small muted">${icon('grip', { size: 14 })} Drag a tab, or anything with this handle, to change the order.</span></div>
          <div class="builder__tablist" data-sort="tabs">${state.order.tabs.map((id) => group(BUILDER_GROUPS.find((item) => item.tab === id)))}</div>
          <div class="builder__bar">
            <button type="button" class="btn builder__preview-btn" data-open-preview>${icon('eye', { size: 15 })} Preview</button>
            ${editing ? html`<button type="button" class="btn btn--ghost builder__delete" data-delete>${icon('trash', { size: 15 })} Delete</button>` : ''}
            <a class="btn btn--ghost" href="${links.hub()}">Cancel</a>
            <button type="submit" class="btn btn--primary">${editing ? 'Save changes' : 'Save preset'}</button>
          </div>
        </form>
        <aside class="builder__preview" aria-label="Preview">
          <div class="builder__preview-head">
            <span class="label">Preview</span>
            <span class="small muted">This is your real Data Hub. Click the tabs to look round.</span>
            <button type="button" class="btn btn--sm builder__close" data-close-preview>Back to editing</button>
          </div>
          <div class="builder__frame-wrap" data-frame-wrap><iframe class="builder__frame" title="Data Hub preview" data-frame src="${previewHash()}"></iframe></div>
        </aside>
      </div>`);
    fit();
  }

  // The frame is drawn at desktop width and scaled down to fit the column.
  const FRAME_WIDTH = 1280;
  const ZOOM = typeof CSS !== 'undefined' && CSS.supports('zoom', '0.5');
  function fit() {
    const wrap = $('[data-frame-wrap]', element);
    const frame = $('[data-frame]', element);
    if (!wrap || !frame) return;
    const full = element.querySelector('.builder')?.classList.contains('is-previewing') && innerWidth < 900;
    const scale = full ? 1 : Math.min(1, wrap.clientWidth / FRAME_WIDTH);
    if (!wrap.clientWidth || !wrap.clientHeight) return; // hidden (the phone layout before Preview is pressed)
    frame.style.width = full ? '100%' : `${FRAME_WIDTH}px`;
    frame.style.height = `${wrap.clientHeight / scale}px`;
    // CSS zoom shrinks the frame's real box, so every browser lays it out at the scaled
    // size. A scale transform left Safari drawing the frame at full size, cut off.
    if (ZOOM) frame.style.zoom = String(scale);
    else frame.style.transform = `scale(${scale})`;
  }
  function refreshPreview() {
    const frame = $('[data-frame]', element);
    if (frame?.contentWindow) frame.contentWindow.location.replace(new URL(previewHash(), location.href).href);
    const summary = $('[data-tab-summary]', element);
    if (summary) summary.textContent = tabSummary();
    const hint = $('[data-start-hint]', element);
    if (hint) hint.textContent = startHint();
  }
  // Ticking redraws only the groups (so the name keeps its focus) and then the preview.
  function redrawGroups() {
    for (const item of BUILDER_GROUPS) {
      const old = $(`[data-group="${item.id}"]`, element);
      const fresh = document.createElement('div');
      setHtml(fresh, group(item));
      old.replaceWith(fresh.firstElementChild);
    }
    refreshPreview();
  }

  // ───────────────────── drag to reorder (mouse, touch and keyboard) ─────────────────────
  function saveOrder(list) {
    const box = $(`[data-sort="${list}"]`, element);
    state.order[list] = [...box.children].map((child) => child.dataset.id).filter(Boolean);
    follow(box);
    state.start = null;
    $('[data-start][aria-checked="true"]', element)?.setAttribute('aria-checked', 'false');
    // The Breakdown "Opens on" list follows the order of the views.
    if (list === 'breakdown') { const old = $('[data-group="breakdown"]', element); const fresh = document.createElement('div'); setHtml(fresh, group(BUILDER_GROUPS.find((item) => item.id === 'breakdown'))); old.replaceWith(fresh.firstElementChild); }
    refreshPreview();
  }
  let drag = null;
  function onPointerMove(event) {
    if (!drag) return;
    event.preventDefault();
    const { item, box } = drag;
    const y = event.clientY;
    item.style.transform = `translateY(${y - drag.startY}px)`;
    const siblings = [...box.children].filter((child) => child !== item && child.dataset.id);
    const before = siblings.find((child) => { const rect = child.getBoundingClientRect(); return y < rect.top + rect.height / 2; });
    const next = before || null;
    if (item.nextElementSibling !== next) {
      const top = item.getBoundingClientRect().top;
      box.insertBefore(item, next);
      drag.startY += item.getBoundingClientRect().top - top;
      item.style.transform = `translateY(${y - drag.startY}px)`;
    }
    if (y < 70) scrollBy(0, -14); else if (y > innerHeight - 90) scrollBy(0, 14);
  }
  function endDrag() {
    if (!drag) return;
    const { item, list } = drag;
    item.classList.remove('is-dragging');
    item.style.transform = '';
    drag = null;
    document.body.classList.remove('is-sorting');
    saveOrder(list);
  }

  render();
  const observer = new ResizeObserver(fit);
  observer.observe(element);

  addEventListener('pointermove', onPointerMove, { passive: false });
  addEventListener('pointerup', endDrag);
  addEventListener('pointercancel', endDrag);
  const offs = [
    () => { removeEventListener('pointermove', onPointerMove); removeEventListener('pointerup', endDrag); removeEventListener('pointercancel', endDrag); },
    on(element, 'pointerdown', '[data-grip]', (event, handle) => {
      if (handle.disabled || event.button > 0) return;
      event.preventDefault();
      const item = handle.closest('[data-id]');
      const box = item.parentElement;
      drag = { item, box, list: box.dataset.sort, startY: event.clientY };
      item.classList.add('is-dragging');
      document.body.classList.add('is-sorting');
    }),
    on(element, 'keydown', '[data-grip]', (event, handle) => {
      if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return;
      event.preventDefault();
      const item = handle.closest('[data-id]');
      const box = item.parentElement;
      const target = event.key === 'ArrowUp' ? item.previousElementSibling : item.nextElementSibling?.nextElementSibling ?? null;
      if (event.key === 'ArrowUp' && !target) return;
      if (event.key === 'ArrowDown' && !item.nextElementSibling) return;
      box.insertBefore(item, target);
      const list = box.dataset.sort;
      const id = item.dataset.id;
      saveOrder(list);
      $(`[data-sort="${list}"] > [data-id="${id}"] [data-grip]`, element)?.focus();
    }),
    on(element, 'change', '[data-module]', (event, input) => {
      const id = input.dataset.module;
      if (input.checked) state.modules.add(id); else state.modules.delete(id);
      // Switching Breakdown on with no views ticked turns on By topic, so it isn't empty.
      if (id === 'tab.breakdown' && input.checked && !Object.values(VIEW_MODULE).some(has)) state.modules.add('breakdown.topics');
      // Likewise the Flashcards tab gets all its parts if none are ticked.
      if (id === 'tab.flashcards' && input.checked && !FLASHCARD_MODULES.some(has)) FLASHCARD_MODULES.forEach((part) => state.modules.add(part));
      state.start = null;
      follow(input);
      redrawGroups();
      $('[data-start][aria-checked="true"]', element)?.setAttribute('aria-checked', 'false');
    }),
    on(element, 'change', '[data-recent]', (event, select) => { state.recentCount = Number(select.value); follow(select); refreshPreview(); }),
    on(element, 'change', '[data-opens]', (event, select) => { state.breakdownView = select.value; follow(select); refreshPreview(); }),
    on(element, 'input', 'input[name="name"]', (event, input) => { state.name = input.value; }),
    on(element, 'click', '[data-start]', (event, button) => {
      state.start = button.dataset.start;
      Object.assign(state, fromStart(state.start));
      previewTab = 'overview';
      render();
    }),
    on(element, 'click', '[data-open-preview]', () => { $('.builder', element).classList.add('is-previewing'); fit(); }),
    on(element, 'click', '[data-close-preview]', () => { $('.builder', element).classList.remove('is-previewing'); fit(); }),
    on(element, 'click', '[data-delete]', async () => {
      if (!(await confirmDialog({ title: `Delete “${editing.name}”?`, message: 'Your Data Hub goes back to Default. Your marks and answers are not affected.', confirmLabel: 'Delete preset', danger: true }))) return;
      await api.setPreference('hubPresets', mine.filter((item) => item.id !== editing.id));
      if (progress.preferences.hubMode === editing.id) await api.setPreference('hubMode', 'default');
      toast(`Deleted “${editing.name}”.`);
      context.navigate('/hub', { replace: true });
    }),
    on(element, 'submit', '[data-builder]', async (event) => {
      event.preventDefault();
      const name = state.name.trim().replace(/\s+/g, ' ').slice(0, NAME_MAX);
      const input = $('input[name="name"]', element);
      const taken = [...Object.values(HUB_PRESETS).map((item) => item.label), ...mine.filter((item) => item.id !== editing?.id).map((item) => item.name)]
        .some((label) => label.toLowerCase() === name.toLowerCase());
      const problem = !name ? 'Give your preset a name.' : taken ? 'You already have a preset with that name.' : '';
      input.setCustomValidity(problem);
      if (problem) { input.reportValidity(); input.focus(); return; }
      if (has('tab.breakdown') && !breakdownChoices().length) { toast('Tick at least one breakdown, or switch the Breakdown tab off.', { type: 'error' }); return; }
      const saved = { id: editing?.id || `my-${Date.now().toString(36)}`, name, ...snapshot() };
      const list = editing ? mine.map((item) => (item.id === editing.id ? saved : item)) : [...mine, saved];
      await api.setPreference('hubPresets', list);
      await api.setPreference('hubMode', saved.id);
      toast(editing ? `Saved “${name}”.` : `Made “${name}”. It’s now your Data Hub view.`);
      context.navigate('/hub', { replace: true });
    }),
  ];
  return () => { observer.disconnect(); offs.forEach((off) => off?.()); };
}
