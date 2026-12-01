import * as api from '../data/api.js';
import { renderInkImage } from './ink-editor.js?v=practice-ink-4';

async function fingerprintText(value) {
  const bytes = new TextEncoder().encode(String(value || ''));
  const digest = await crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(digest)].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

function sameSelection(first, second) {
  return Boolean(first && second && first.cardId === second.cardId && first.partId === second.partId &&
    first.responseId === second.responseId && (first.groupAttemptId || null) === (second.groupAttemptId || null) &&
    (first.goIdentity || null) === (second.goIdentity || null));
}

/** Practice adapter for the active, explicitly saved handwritten answer. */
export function createPracticeInkSnapshot({ getCurrent, flush }) {
  if (typeof getCurrent !== 'function' || typeof flush !== 'function') throw new TypeError('Practice ink snapshot needs current-selection and flush callbacks.');

  async function snapshot({ cardId, partId } = {}) {
    if (!cardId || !partId) throw new Error('Select a question part first.');
    const selector = { cardId, partId };
    const selection = getCurrent(selector);
    if (!selection?.cardId || !selection.partId || !selection.responseId) throw new Error('Select a question part first.');
    if (selection.cardId !== cardId || selection.partId !== partId) throw new Error('The selected question changed. Select it again.');
    if (selection.saved !== true) throw new Error('Save this handwritten answer before asking for a suggested mark.');
    const ownerId = api.inkRepository().ownerId;
    const answerFingerprint = await fingerprintText(selection.answerText);
    selection.editor?.finishStroke();
    if (await flush(selection) !== true) throw new Error('Handwriting could not be saved. Your original writing is still available; try saving again.');
    if (ownerId !== api.inkRepository().ownerId || !sameSelection(selection, getCurrent(selector))) throw new Error('The account, question or attempt changed. Select the answer again.');

    const state = await api.loadInkState(selection.responseId, selection.partId, { waitForCloudMs: 1200 });
    if (ownerId !== api.inkRepository().ownerId || !sameSelection(selection, getCurrent(selector))) throw new Error('The account, question or attempt changed. Select the answer again.');
    if (state.conflicts?.length) throw new Error('This answer has a conflicting saved version. Review the versions before marking it.');
    const record = state.record;
    if (!record || record.ownerId !== ownerId || record.responseId !== selection.responseId || record.partId !== selection.partId || record.status !== 'saved' || !record.sections.some(section => section.strokes.length)) {
      throw new Error('The latest saved handwriting is unavailable. Your original writing has been kept.');
    }
    const image = await renderInkImage(record);
    const current = getCurrent(selector);
    if (ownerId !== api.inkRepository().ownerId || !sameSelection(selection, current)) throw new Error('The account, question or attempt changed. Select the answer again.');
    if (await fingerprintText(current.answerText) !== answerFingerprint) throw new Error('The typed answer changed while handwriting was being prepared. Review the current answer and try again.');
    return {
      attemptId: selection.responseId,
      responseId: selection.responseId,
      groupAttemptId: selection.groupAttemptId || null,
      goIdentity: selection.goIdentity || null,
      cardId: selection.cardId,
      partId: selection.partId,
      ownerId,
      revision: record.revision,
      answerFingerprint,
      identity: `${ownerId}:${selection.responseId}:${selection.partId}:${record.revision}:${selection.groupAttemptId || ''}:${selection.goIdentity || ''}:${answerFingerprint}`,
      answerSource: 'ink',
      image,
    };
  }

  async function isCurrent(snapshotValue) {
    if (!snapshotValue || snapshotValue.ownerId !== api.inkRepository().ownerId) return false;
    const selection = getCurrent({ cardId: snapshotValue.cardId, partId: snapshotValue.partId });
    if (!sameSelection(snapshotValue, selection) || selection.saved !== true) return false;
    try {
      if (await fingerprintText(selection.answerText) !== snapshotValue.answerFingerprint) return false;
      const state = await api.loadInkState(snapshotValue.responseId, snapshotValue.partId, { waitForCloudMs: 1200 });
      return api.inkRepository().ownerId === snapshotValue.ownerId && !state.conflicts?.length &&
        state.record?.ownerId === snapshotValue.ownerId && state.record?.responseId === snapshotValue.responseId &&
        state.record?.partId === snapshotValue.partId && state.record?.revision === snapshotValue.revision && state.record?.status === 'saved';
    } catch { return false; }
  }

  return { snapshot, isCurrent };
}
