import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const { describe, itemHtml } = await import('../js/ui/notifications.js');
const base = { homework_id: 'h1', title: 'Memory check', class_name: 'Y13 Psychology', teacher_name: 'Mr Ellis', due_at: new Date(Date.now() + 3600_000).toISOString() };
const n = (kind, data = {}, extra = {}) => ({ id: 1, kind, data: { ...base, ...data }, created_at: new Date().toISOString(), read_at: null, ...extra });

test('every notification kind has words, a link and a filter group', () => {
  const kinds = ['homework_set', 'due_soon', 'reminder', 'marked', 'ai_approved', 'handed_in', 'teacher_due_soon', 'deadline_passed', 'ai_waiting', 'teacher_request', 'teacher_approved', 'teacher_declined'];
  for (const kind of kinds) {
    const view = describe(n(kind));
    assert.ok(view, kind);
    assert.ok(view.href.startsWith('#/'), kind);
    assert.ok(view.cta && view.group && view.icon, kind);
  }
  assert.equal(describe(n('something_new')), null);
});

test('links go to the pupil or teacher page for the right kind of homework', () => {
  assert.equal(describe(n('homework_set')).href, '#/homework/h1');
  assert.equal(describe(n('due_soon', { personalised: true })).href, '#/homework/personalised/h1');
  assert.equal(describe(n('handed_in', { student_id: 's1' })).href, '#/teacher/review/h1/s1');
  assert.equal(describe(n('handed_in', { personalised: true })).href, '#/teacher/personalised/h1');
  assert.equal(describe(n('deadline_passed', { total: 4, handed_in: 2 })).href, '#/teacher/results/h1');
});

test('names and titles from other users are escaped', () => {
  const markup = String(itemHtml(n('handed_in', { student_name: '<img src=x onerror=alert(1)>' })));
  assert.ok(!markup.includes('<img'));
  assert.ok(markup.includes('&lt;img'));
});

test('a deadline notice counts the pupils still missing', () => {
  assert.match(String(describe(n('deadline_passed', { total: 4, handed_in: 3 })).text), /1 of 4<\/b> pupil has not handed in/);
});

test('the notifications migration stays on the site: no email, no outbound requests, no browser table access', () => {
  const sql = readFileSync(new URL('../supabase/migrations/20261202090000_notifications.sql', import.meta.url), 'utf8');
  assert.doesNotMatch(sql, /net\.http_post|pg_net|notify_feedback_alert|resend/i);
  assert.doesNotMatch(sql, /grant\s+[^;]*\bon\s+(table\s+)?ppp_notify_private\./i);
  for (const fn of ['notifications_summary', 'notifications_list', 'notifications_mark_read', 'teacher_remind_homework', 'teacher_homework_chase']) {
    assert.match(sql, new RegExp(`create function public\\.${fn}\\(`));
  }
});
