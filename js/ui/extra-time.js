import { html } from '../core/dom.js';
import { fmtClock } from '../core/utils.js';
import { timeLimitMs } from '../data/sessions.js';

export function extraTimeControl(value = 0) {
  return html`<label class="field extra-time"><span class="field__label">Extra time</span><select class="select" data-extra-time aria-label="Extra time">${[0, 25, 50].map(percent => html`<option value="${percent}" ${value === percent ? 'selected' : ''}>${percent ? `+${percent}%` : 'Standard'}</option>`)}</select><span class="small muted">Applies to this new timed attempt.</span></label>`;
}

export function sessionTimeLabel(session) {
  const limit = timeLimitMs(session);
  if (limit == null) return '';
  return `${fmtClock(limit / 1000)}${session.extra_time_percent ? ` (+${session.extra_time_percent}% extra time; base ${fmtClock(session.base_time_limit_minutes * 60)})` : ''}`;
}
