// "What do you think of the site?" feedback card. Stores the kind of feedback, the message,
// an optional email, name and school, and the page it came from through the submit_site_feedback RPC
// (supabase/migrations/20261130120000_site_feedback.sql). No account needed. The browser can
// only add rows; read them in the Supabase dashboard (Table editor → site_feedback).

import { html, on } from '../core/dom.js';
import { getClient } from '../data/adapters/supabase-adapter.js';

const KINDS = [
  ['idea', 'An idea'],
  ['broken', 'Something’s broken'],
  ['like', 'Something I like'],
  ['other', 'Other'],
];
const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
let count = 0;

/**
 * The feedback card.
 * @param {{ source: string, email?: string, compact?: boolean }} options
 */
export function siteFeedback({ source, email = '', compact = false }) {
  const id = `sf-${++count}`;
  return html`<section class="card ruled site-feedback ${compact ? 'site-feedback--compact' : ''}" aria-labelledby="${id}-title" data-site-feedback="${source}">
    <i class="tape tape--c" aria-hidden="true"></i>
    <h2 class="site-feedback__title" id="${id}-title">What do you think of the site?</h2>
    <p class="site-feedback__text">Ideas, bugs, things you like or don’t. We read every message.</p>
    <form class="site-feedback__form" novalidate>
      <fieldset class="site-feedback__kinds">
        <legend class="field__label">It’s about</legend>
        ${KINDS.map(([value, label], index) => html`<label class="site-feedback__kind"><input type="radio" name="kind" value="${value}" ${index === 0 ? 'checked' : ''} /><span>${label}</span></label>`)}
      </fieldset>
      <label class="field">
        <span class="field__label">Your feedback</span>
        <textarea class="textarea" name="message" rows="4" maxlength="2000" required placeholder="e.g. It would help if…"></textarea>
      </label>
      <label class="field">
        <span class="field__label">Email <span class="muted">(optional, if you’d like a reply)</span></span>
        <input class="input" type="email" name="email" autocomplete="email" inputmode="email" maxlength="254" placeholder="you@example.com" value="${email}" />
      </label>
      <div class="site-feedback__who">
        <label class="field">
          <span class="field__label">Your name <span class="muted">(optional)</span></span>
          <input class="input" type="text" name="name" maxlength="80" autocomplete="name" placeholder="e.g. Sam Patel" />
        </label>
        <label class="field">
          <span class="field__label">School <span class="muted">(optional)</span></span>
          <input class="input" type="text" name="school" maxlength="120" autocomplete="organization" placeholder="e.g. Riverside Academy" />
        </label>
      </div>
      <div class="site-feedback__actions">
        <button type="submit" class="btn btn--primary">Send feedback</button>
        <p class="site-feedback__status small" role="status" aria-live="polite" data-status></p>
      </div>
    </form>
  </section>`;
}

/** Wires every feedback card inside `root`. Returns a cleanup function. */
export function wireSiteFeedback(root) {
  return on(root, 'submit', '.site-feedback__form', async (event, form) => {
    event.preventDefault();
    const card = form.closest('[data-site-feedback]');
    const status = form.querySelector('[data-status]');
    const button = form.querySelector('button[type="submit"]');
    const say = (message, type = '') => {
      status.textContent = message;
      status.className = `site-feedback__status small ${type ? `is-${type}` : ''}`;
    };
    const message = form.message.value.trim();
    const email = form.email.value.trim();
    form.message.removeAttribute('aria-invalid');
    form.email.removeAttribute('aria-invalid');
    if (message.length < 3) {
      form.message.setAttribute('aria-invalid', 'true');
      form.message.focus();
      return say('Write a few words first.', 'error');
    }
    if (email && (!EMAIL.test(email) || email.length > 254)) {
      form.email.setAttribute('aria-invalid', 'true');
      form.email.focus();
      return say('Check your email address, or leave it blank.', 'error');
    }
    if (button.disabled) return;
    button.disabled = true;
    say('Sending…');
    try {
      const client = await getClient();
      const { error } = await client.rpc('submit_site_feedback', {
        p_kind: form.kind.value,
        p_message: message,
        p_email: email,
        p_page: card?.dataset.siteFeedback || '',
        p_name: form.elements.namedItem('name').value.trim(),
        p_school: form.school.value.trim(),
      });
      if (error) throw error;
      form.message.value = '';
      say('Thanks, we’ve got it.', 'success');
    } catch (error) {
      console.warn('Site feedback failed', error);
      say('That didn’t go through. Check your connection and try again.', 'error');
    } finally {
      button.disabled = false;
    }
  });
}
