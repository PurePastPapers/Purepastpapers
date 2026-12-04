// The privacy policy agreement. `privacyTick()` is the checkbox on the sign-up and log-in pages
// (needed before Create account or Continue with Google). `openPrivacyGate()` is the popup shown
// when a signed-in account has not agreed to the current version yet: everyone the first time
// online agreement is asked for, and everyone again whenever the policy changes.
// Until they agree, nothing is loaded or saved for the account (see js/data/api.js).

import { esc } from '../core/dom.js';
import * as api from '../data/api.js';
import { PRIVACY_POLICY_URL, PRIVACY_WHATS_CHANGED } from '../config/privacy.config.js';
import { toast } from './ui.js';

const AGREEMENT = 'I’ve read and agree to the <a href="' + PRIVACY_POLICY_URL + '" target="_blank" rel="noopener">privacy policy</a>, and I’m 13 or over (or my parent or carer has agreed to it with me).';

/** The agreement checkbox for the auth forms. Its input has `data-privacy-tick`. */
export function privacyTick(id = 'privacy-tick') {
  return `<label class="privacy-tick" for="${id}"><input type="checkbox" id="${id}" data-privacy-tick /><span>${AGREEMENT}</span></label>`;
}

let open = null;

/** Shows the agreement popup for the account waiting in `api.privacyQuestion()`. Safe to call twice. */
export function openPrivacyGate() {
  const question = api.privacyQuestion();
  if (!question || open) return;
  const { name, agreedBefore, isNew } = question;
  const dialog = document.createElement('dialog');
  dialog.className = 'modal privacy-gate';
  dialog.setAttribute('aria-labelledby', 'privacy-gate-title');
  dialog.innerHTML = `<i class="tape tape--c verify__tape" aria-hidden="true"></i><div class="modal__box">
    <header class="modal__head"><h2 class="modal__title" id="privacy-gate-title">${agreedBefore ? 'We’ve updated our privacy policy' : 'Please agree to our privacy policy'}</h2></header>
    <div class="modal__body">
      <p>Hi ${esc(name || 'there')}. Before your account can save your marks and progress, please read our privacy policy and agree to it.</p>
      ${agreedBefore ? `<p class="privacy-gate__changed"><strong>${esc(PRIVACY_WHATS_CHANGED)}</strong></p>` : ''}
      <ul class="privacy-gate__points">
        <li>We store your name, email and revision work so you can pick up on any device.</li>
        <li>We never sell your data or show adverts.</li>
        ${agreedBefore ? '' : '<li>If you join a class at a school, your teacher sees that class’s homework and the school’s senior leaders see your marks (never your answers).</li>'}
        <li>You can download your work or delete your account at any time.</li>
      </ul>
      <p><a class="btn btn--sm" href="${PRIVACY_POLICY_URL}" target="_blank" rel="noopener">Read the privacy policy</a></p>
      ${privacyTick('privacy-gate-tick')}
      <p class="small muted privacy-gate__decline-note">${isNew
        ? 'If you don’t agree, you can’t have an account and this one will be deleted. You can still use every question for free as a guest, but your marks won’t be saved.'
        : 'If you don’t agree, you’ll be signed out. Your account and saved work are kept, so you can agree next time you log in. Until then you can use the questions as a guest, but marks won’t be saved.'}</p>
      <p class="form-error" role="alert" data-gate-error hidden></p>
    </div>
    <footer class="modal__foot">
      <button type="button" class="btn btn--ghost" data-gate-decline>${isNew ? 'I don’t agree, delete my account' : 'I don’t agree, sign me out'}</button>
      <button type="button" class="btn btn--primary" data-gate-accept disabled>Agree and continue</button>
    </footer></div>`;

  const tick = dialog.querySelector('[data-privacy-tick]');
  const accept = dialog.querySelector('[data-gate-accept]');
  const decline = dialog.querySelector('[data-gate-decline]');
  const error = dialog.querySelector('[data-gate-error]');
  const fail = (message) => {
    error.textContent = message;
    error.hidden = false;
    accept.disabled = !tick.checked;
    decline.disabled = false;
  };
  const close = () => {
    open = null;
    dialog.close();
    dialog.remove();
  };

  // The question has to be answered: Escape does not dismiss it.
  dialog.addEventListener('cancel', (event) => event.preventDefault());
  tick.addEventListener('change', () => { accept.disabled = !tick.checked; });
  accept.addEventListener('click', async () => {
    if (!tick.checked) return;
    error.hidden = true;
    accept.disabled = true;
    decline.disabled = true;
    accept.textContent = 'Saving…';
    try {
      await api.acceptPrivacy();
      close();
      toast('Thanks. Your account is ready.');
    } catch (acceptError) {
      accept.textContent = 'Agree and continue';
      fail(acceptError.message || 'That didn’t save. Check your connection and try again.');
    }
  });
  decline.addEventListener('click', async () => {
    error.hidden = true;
    accept.disabled = true;
    decline.disabled = true;
    try {
      const { deleted } = await api.declinePrivacy();
      close();
      toast(deleted ? 'Your account was deleted. You can keep using the questions as a guest.' : 'You’re signed out. You can keep using the questions as a guest.');
    } catch (declineError) {
      fail(declineError.message || 'Something went wrong. Try again.');
    }
  });

  document.body.append(dialog);
  dialog.showModal();
  open = dialog;
  tick.focus();
}
