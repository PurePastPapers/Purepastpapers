import test from 'node:test';
import assert from 'node:assert/strict';
import { homeworkElapsedSeconds, homeworkStatus } from '../js/engine/homework-status.js';

const due_at = '2026-12-01T10:00:00Z';
const started_at = '2026-12-01T09:55:00Z';
const submitted_at = '2026-12-01T10:01:30Z';

test('late work retains its activity status, including after submission', () => {
  const now = Date.parse(submitted_at);
  assert.equal(homeworkStatus({ due_at }, now), 'Not started · Overdue');
  assert.equal(homeworkStatus({ due_at, started_at }, now), 'In progress · Overdue');
  assert.equal(homeworkStatus({ due_at, started_at, submitted_at }, now), 'Submitted late');
  assert.equal(homeworkStatus({ due_at, started_at, submitted_at: due_at }, now), 'Submitted');
});

test('elapsed time uses the server timestamps supplied by either homework type', () => {
  assert.equal(homeworkElapsedSeconds({ started_at, submitted_at }), 390);
  assert.equal(homeworkElapsedSeconds({ started_at }), null);
});
