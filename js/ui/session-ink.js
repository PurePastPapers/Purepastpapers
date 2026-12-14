// Handwritten answers in the session runner (past papers, built tests and question sets).
// Each answer box gets a "Write with Pencil" switch, as in Practice. Writing is stored with the
// same handwriting repository as Practice, keyed by the attempt id the result will be logged
// under, so the marking screen, the results review and the Data Hub all show it.
//
//   responseId = the go being marked (session.attempt_ids) or `${session_id}:${question_id}`,
//                which is the id commitSessionResult gives the logged attempt.
//   session.ink_answers[question_id] = responseId while the answer has any strokes.
//   session.ink_open[question_id]   = true while the student is writing rather than typing, false
//                                     once they chose the keyboard for that answer.
//
// The last choice between Pencil and keyboard is remembered on this device (ANSWER_MODE_KEY), and
// the question on screen opens in that mode unless the student picked the other one for it.
// A multiple-choice question keeps its typed choice box on screen: there the writing area is
// working space under the choices (controls(id, { working: true })).

import { html } from '../core/dom.js';
import * as api from '../data/api.js';
import { initialInkHeight } from './answer-space.js';
import { createInkEditor, inkStrokeActive, renderInkImage, transferPencilStroke } from './ink-editor.js?v=paper-ink-1-answer-space-1';

export const ANSWER_MODE_KEY = 'ppp:answer-mode';
/** 'ink' or 'type': how the student last chose to answer on this device. */
export function preferredAnswerMode() {
  try { return localStorage.getItem(ANSWER_MODE_KEY) === 'ink' ? 'ink' : 'type'; } catch { return 'type'; }
}
export function rememberAnswerMode(mode) {
  try { localStorage.setItem(ANSWER_MODE_KEY, mode === 'ink' ? 'ink' : 'type'); } catch { /* remembered for this page only */ }
}

const tooLong = (error) => String(error?.message || '').startsWith('This handwritten answer is too long');

// Browsers that keep the reading position when content above it changes size. Elsewhere (Safari
// and every browser on iPad) a writing area that opens above the screen moves the page by hand.
const anchorsScroll = () => globalThis.CSS?.supports?.('overflow-anchor', 'auto') === true;

/**
 * `lazy()` true (a paper or test that lists every question): writing areas open as they come
 * near the screen and close again far away, keeping their height, so a long test never holds
 * dozens of full-size canvases (iPad Safari and Chrome stop drawing past a memory limit).
 */
export function createSessionInk(element, session, { onChange = () => {}, lazy = () => false } = {}) {
  const editors = new Map();
  const values = new Map();
  const chains = new Map();
  const syncTimers = new Map();
  const transfers = new Map();
  const failed = new Set(); // keys whose latest local write was rejected
  session.ink_open ||= {};

  const responseIdFor = (id) => session.attempt_ids?.[id] || `${session.session_id}:${id}`;
  const hasInk = (id) => Boolean(session.ink_answers?.[id]);
  // Answers drawn by the last render with { auto: true }: the question on screen, which opens in
  // the student's usual mode. Papers that list every question leave it off, so a whole paper
  // never opens dozens of writing areas at once.
  const autoIds = new Set();
  const workingIds = new Set();
  const isOpen = (id) => {
    const chosen = session.ink_open[id];
    if (chosen === true || chosen === false) return chosen;
    if (!autoIds.has(id) || preferredAnswerMode() !== 'ink') return false;
    // A typed answer stays in view rather than being hidden behind an empty writing area.
    return hasInk(id) || workingIds.has(id) || !String(session.answers?.[id] || '').trim();
  };
  const labels = (id, open) => workingIds.has(id)
    ? (open ? 'Hide working space' : 'Show working space')
    : (open ? 'Use keyboard' : 'Write with Pencil');
  const answerFingerprint = async (id) => {
    const bytes = new TextEncoder().encode(String(session.answers?.[id] || ''));
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    return [...new Uint8Array(digest)].map(value => value.toString(16).padStart(2, '0')).join('');
  };

  /**
   * The switch and writing area for one answer box. Put it before the textarea's field, or after
   * a multiple-choice question's choice box with { working: true }. { auto: true } opens it in the
   * student's usual mode (the question on screen).
   */
  function controls(id, { auto = false, working = false } = {}) {
    if (auto) autoIds.add(id); else autoIds.delete(id);
    if (working) workingIds.add(id); else workingIds.delete(id);
    const open = isOpen(id);
    return html`<div class="ink-answer session-ink${working ? ' session-ink--working' : ''}" data-session-ink="${id}">
      <div class="row row--tight session-ink__bar">
        <button type="button" class="btn btn--sm" data-session-ink-toggle="${id}" aria-expanded="${open}">${labels(id, open)}</button>
        ${!open && hasInk(id) ? html`<span class="small muted">Handwritten answer saved</span>` : ''}
      </div>
      <div class="session-ink__target" data-session-ink-target="${id}" ${open ? '' : 'hidden'}></div>
    </div>`;
  }

  // A multiple-choice question's choice box stays visible beside its working space.
  const fieldFor = (id) => workingIds.has(id) ? null : element.querySelector(`textarea[data-answer="${CSS.escape(id)}"]`)?.closest("label");
  const wrapperFor = (id) => element.querySelector(`[data-session-ink="${CSS.escape(id)}"]`);

  function writeRecord(key, record) {
    const chain = (chains.get(key) || Promise.resolve()).catch(() => {}).then(async () => {
      const latest = values.get(key) || record;
      const saved = await api.inkRepository().save({ ...latest, revision: latest.revision || 1 });
      if (!saved.conflict) {
        const pending = values.get(key);
        if (pending === latest) values.set(key, saved);
        // A newer stroke may have finished while this write was in IndexedDB.
        else if (pending?.ownerId === saved.ownerId) values.set(key, { ...pending, revision: saved.revision });
      }
      return saved;
    });
    chains.set(key, chain);
    chain.then(() => { if (chains.get(key) === chain) failed.delete(key); }, () => { if (chains.get(key) === chain) failed.add(key); });
    return chain;
  }

  function persistRecord(id, sections, editor) {
    const responseId = responseIdFor(id);
    const key = `${responseId}\u0000${id}`;
    const hasStrokes = sections.some((section) => section.strokes.length > 0);
    const previous = values.get(key);
    if (!hasStrokes && !previous && !hasInk(id)) return;
    const record = {
      ...(previous || {}),
      schemaVersion: 1,
      ownerId: api.inkRepository().ownerId,
      responseId,
      partId: id,
      revision: previous?.revision || 1,
      status: 'saved',
      sections,
      updatedAt: new Date().toISOString(),
    };
    values.set(key, record);
    if (hasStrokes) (session.ink_answers ||= {})[id] = responseId;
    else if (session.ink_answers) delete session.ink_answers[id];
    onChange(id);
    editor?.setSaveState('Saving on this device…');
    const chain = writeRecord(key, record);
    chain.then((saved) => {
      if (chains.get(key) !== chain) return;
      editor?.setSaveState(saved.conflict
        ? 'Another version was saved on a different device. Your writing here is kept.'
        : hasStrokes ? 'Saved on this device' : 'Cleared');
      clearTimeout(syncTimers.get(key));
      syncTimers.set(key, setTimeout(() => {
        syncTimers.delete(key);
        api.syncInk({ responseId, partId: id }).then((synced) => {
          if (synced && editors.get(id) === editor && chains.get(key) === chain && hasStrokes) editor?.setSaveState('Saved and synced');
        }).catch(() => {});
      }, 1500));
    }).catch((error) => {
      if (chains.get(key) === chain) editor?.setSaveState(tooLong(error) ? error.message : 'Could not save · Try again');
    });
  }

  async function mount(id) {
    const target = element.querySelector(`[data-session-ink-target="${CSS.escape(id)}"]`);
    if (!target || editors.has(id) || target.dataset.loading) return;
    target.dataset.loading = 'true';
    // Keep the space while the answer loads, so nothing below it moves.
    if (!target.style.minBlockSize && target.offsetHeight) target.style.minBlockSize = `${target.offsetHeight}px`;
    target.textContent = 'Opening handwriting…';
    const responseId = responseIdFor(id);
    const key = `${responseId}\u0000${id}`;
    let value = values.get(key) || null;
    if (!value) {
      try {
        await chains.get(key)?.catch(() => {});
        // An answer with no saved writing in this attempt opens straight from this device, so
        // the Pencil can start at once; only saved writing waits briefly for the cloud copy.
        value = (await api.loadInkState(responseId, id, { waitForCloudMs: hasInk(id) ? 1200 : 0 })).record;
      } catch { value = null; }
      if (value) values.set(key, value);
    }
    delete target.dataset.loading;
    if (!target.isConnected || !isOpen(id) || editors.has(id)) return;
    const wasAbove = target.getBoundingClientRect().bottom <= 0;
    const heightBefore = target.offsetHeight;
    let editor = null;
    editor = createInkEditor(target, {
      value,
      controlsBelow: true,
      initialHeight: initialInkHeight(target.closest('[data-answer-space]')?.dataset.answerSpace),
      historyKey: key,
      onChange: (changed) => persistRecord(id, changed.sections, editor),
    });
    editors.set(id, editor);
    if (target.dataset.reserved) {
      // A reserved estimate, or the height it had before it was parked: the editor sets its own.
      delete target.dataset.reserved;
      target.style.minBlockSize = '';
    }
    if (wasAbove && !anchorsScroll()) window.scrollBy(0, target.offsetHeight - heightBefore);
    editor.setSaveState(value ? 'Saved on this device' : 'Ready to write');
    transfers.get(id)?.attach(editor);
    transfers.delete(id);
  }

  // ── lazy writing areas (lazy() true) ──
  let nearObserver = null;
  let farObserver = null;
  const targetId = target => target.dataset.sessionInkTarget;
  function park(target) {
    const id = targetId(target);
    if (!editors.has(id) || inkStrokeActive() || target.contains(document.activeElement)) return;
    target.style.minBlockSize = `${target.offsetHeight}px`;
    target.dataset.reserved = 'true';
    unmount(id);
    target.replaceChildren();
  }
  function observeLazily(target) {
    if (!('IntersectionObserver' in window)) { void mount(targetId(target)); return; }
    nearObserver ||= new IntersectionObserver((entries) => {
      for (const entry of entries) if (entry.isIntersecting && isOpen(targetId(entry.target))) void mount(targetId(entry.target));
    }, { rootMargin: '100% 0px' });
    farObserver ||= new IntersectionObserver((entries) => {
      for (const entry of entries) if (!entry.isIntersecting) park(entry.target);
    }, { rootMargin: '300% 0px' });
    if (!target.style.minBlockSize && target.clientWidth) {
      // Reserve the new sheet's width-scaled height, or the usual estimate for saved work.
      const space = target.closest('[data-answer-space]')?.dataset.answerSpace;
      const sheet = hasInk(targetId(target)) ? 900 : (initialInkHeight(space) ?? 900);
      target.style.minBlockSize = `${Math.round(target.clientWidth * sheet / 1000) + 150}px`;
      target.dataset.reserved = 'true';
    }
    nearObserver.observe(target);
    farObserver.observe(target);
  }
  function stopObserving() {
    nearObserver?.disconnect();
    farObserver?.disconnect();
  }

  function unmount(id) {
    transfers.get(id)?.cancel();
    transfers.delete(id);
    editors.get(id)?.finishStroke();
    editors.get(id)?.destroy();
    editors.delete(id);
  }

  function setOpen(id, open, pencil = null) {
    const wrapper = wrapperFor(id);
    if (!wrapper) return;
    const target = wrapper.querySelector('[data-session-ink-target]');
    const button = wrapper.querySelector('[data-session-ink-toggle]');
    const field = fieldFor(id);
    session.ink_open[id] = Boolean(open);
    if (field) {
      if (open) target.style.minBlockSize = `${Math.max(field.offsetHeight, 260)}px`;
      field.hidden = open;
    }
    target.hidden = !open;
    button.setAttribute('aria-expanded', String(open));
    button.textContent = labels(id, open);
    wrapper.querySelector('.session-ink__bar .muted')?.remove();
    if (open) {
      if (pencil) transfers.set(id, pencil);
      void mount(id);
      if (lazy()) observeLazily(target);
    } else {
      nearObserver?.unobserve(target);
      farObserver?.unobserve(target);
      delete target.dataset.reserved;
      unmount(id);
      target.replaceChildren();
      target.style.minBlockSize = '';
      if (hasInk(id)) {
        const note = document.createElement('span');
        note.className = 'small muted';
        note.textContent = 'Handwritten answer saved';
        button.after(note);
      }
    }
    onChange(id);
  }

  /** Call after each render: hides typed fields of open answers and mounts their editors. */
  function afterRender() {
    for (const wrapper of element.querySelectorAll('[data-session-ink]')) {
      const id = wrapper.dataset.sessionInk;
      if (!isOpen(id)) continue;
      const field = fieldFor(id);
      const target = wrapper.querySelector('[data-session-ink-target]');
      if (!target) continue;
      if (field) {
        if (!editors.has(id)) target.style.minBlockSize = `${Math.max(field.offsetHeight, 260)}px`;
        field.hidden = true;
      }
      target.hidden = false;
      if (lazy()) observeLazily(target);
      else void mount(id);
    }
  }

  /** Call before a render replaces the page. */
  function beforeRender() {
    stopObserving();
    for (const id of [...editors.keys()]) unmount(id);
  }

  function onClick(event) {
    const button = event.target.closest?.('[data-session-ink-toggle]');
    if (!button || !element.contains(button)) return;
    event.preventDefault();
    const id = button.dataset.sessionInkToggle;
    const open = !isOpen(id);
    if (!workingIds.has(id)) rememberAnswerMode(open ? 'ink' : 'type');
    setOpen(id, open);
  }
  // An Apple Pencil touching a typed answer box switches it to handwriting and keeps the stroke.
  function onPointerDown(event) {
    if (event.pointerType !== 'pen' || event.button !== 0) return;
    const field = event.target.closest?.('textarea[data-answer]');
    // A multiple-choice box takes the Pencil as text (Scribble); its working space is separate.
    if (!field || !element.contains(field) || !wrapperFor(field.dataset.answer) || workingIds.has(field.dataset.answer)) return;
    rememberAnswerMode('ink');
    setOpen(field.dataset.answer, true, transferPencilStroke(event, element));
  }
  element.addEventListener('click', onClick);
  element.addEventListener('pointerdown', onPointerDown);

  async function apiFlush() {
    for (const editor of editors.values()) editor.finishStroke();
    await Promise.allSettled([...chains.values()]);
    if (failed.size) await Promise.allSettled([...failed].map((key) => writeRecord(key, values.get(key))));
    return failed.size === 0;
  }
  async function clearAll() {
      beforeRender();
      const ids = Object.keys(session.ink_answers || {});
      await Promise.allSettled(ids.map(async (id) => {
        const responseId = responseIdFor(id);
        const key = `${responseId}\u0000${id}`;
        await chains.get(key)?.catch(() => {});
        let record = values.get(key);
        if (!record) {
          try { record = (await api.loadInkState(responseId, id)).record; } catch { record = null; }
        }
        if (!record) return;
        values.set(key, { ...record, sections: record.sections.map((section) => ({ ...section, strokes: [] })), updatedAt: new Date().toISOString() });
        await writeRecord(key, values.get(key));
      }));
      session.ink_answers = {};
      session.ink_open = {};
      api.syncInk().catch(() => {});
  }

  return {
    controls,
    hasInk,
    /** Flush and snapshot only this committed part of this session attempt. */
    async snapshot(questionId) {
      const partId = String(questionId || '');
      if (!partId || !session.question_ids?.includes(partId)) throw new Error('Select a question in this session first.');
      const responseId = responseIdFor(partId);
      const ownerId = api.inkRepository().ownerId;
      const typedAnswerFingerprint = await answerFingerprint(partId);
      if (session.ink_answers?.[partId] !== responseId) throw new Error('No saved handwritten answer is available for this question.');
      if (!await apiFlush()) throw new Error('Handwriting could not be saved. Your original writing is still available; try saving again.');
      if (api.inkRepository().ownerId !== ownerId || responseIdFor(partId) !== responseId) throw new Error('The account or attempt changed. Select the answer again.');
      const state = await api.loadInkState(responseId, partId, { waitForCloudMs: 1200 });
      if (api.inkRepository().ownerId !== ownerId || responseIdFor(partId) !== responseId) throw new Error('The account or attempt changed. Select the answer again.');
      if (state.conflicts?.length) throw new Error('This answer has a conflicting saved version. Review the versions before marking it.');
      const record = state.record;
      if (!record || record.ownerId !== ownerId || record.responseId !== responseId || record.partId !== partId || record.status !== 'saved' || !record.sections.some(section => section.strokes.length)) {
        throw new Error('The latest saved handwriting is unavailable. Your original writing has been kept.');
      }
      const image = await renderInkImage(record);
      if (api.inkRepository().ownerId !== ownerId || responseIdFor(partId) !== responseId) throw new Error('The account or attempt changed. Select the answer again.');
      if (await answerFingerprint(partId) !== typedAnswerFingerprint) throw new Error('The answer changed while its handwriting was being prepared. Review the current answer and try again.');
      return {
        attemptId: responseId,
        responseId,
        partId,
        ownerId,
        sessionId: session.session_id,
        revision: record.revision,
        typedAnswerFingerprint,
        identity: `${ownerId}:${responseId}:${partId}:${record.revision}:${typedAnswerFingerprint}`,
        answerSource: 'ink',
        image,
      };
    },
    /** Checks that the image still matches the saved answer when scoring or accepting a mark. */
    async isCurrent(snapshot) {
      if (!snapshot || snapshot.ownerId !== api.inkRepository().ownerId || snapshot.sessionId !== session.session_id) return false;
      const { responseId, partId } = snapshot;
      if (!responseId || !partId || responseIdFor(partId) !== responseId || !session.question_ids?.includes(partId) || session.ink_answers?.[partId] !== responseId) return false;
      if (await answerFingerprint(partId) !== snapshot.typedAnswerFingerprint) return false;
      try {
        const state = await api.loadInkState(responseId, partId, { waitForCloudMs: 1200 });
        return api.inkRepository().ownerId === snapshot.ownerId && !state.conflicts?.length && state.record?.ownerId === snapshot.ownerId && state.record?.revision === snapshot.revision && state.record?.status === 'saved';
      } catch { return false; }
    },
    afterRender,
    beforeRender,
    async flush() { return apiFlush(); },
    clearAll,
    destroy() {
      beforeRender();
      stopObserving();
      element.removeEventListener('click', onClick);
      element.removeEventListener('pointerdown', onPointerDown);
      for (const timer of syncTimers.values()) clearTimeout(timer);
      api.syncInk().catch(() => {});
    },
  };
}
