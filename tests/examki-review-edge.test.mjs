import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handleExamkiReview } from '../supabase/functions/examki-review/index.ts';

const account = '21000000-0000-4000-8000-000000000001';
const requestId = '21000000-0000-4000-8000-000000000002';
const reviewedAt = '2026-12-01T12:00:00.000Z';
const origin = 'https://purepastpapers.com';
const env = {
  SUPABASE_URL: 'https://supabase.example.invalid',
  SUPABASE_ANON_KEY: 'synthetic-publishable-key',
  SUPABASE_SERVICE_ROLE_KEY: 'synthetic-service-key',
};

function request(overrides = {}, headers = {}) {
  return new Request('https://edge.example.invalid/examki-review', {
    method: 'POST',
    headers: { Origin: origin, Authorization: 'Bearer test-token', ...headers },
    body: JSON.stringify({
      questionId: 'test-1', requestId, revision: 0, marks: 3, unaided: true, ...overrides,
    }),
  });
}

test('the Edge endpoint uses the verified account and scores the stored mark range', async () => {
  const calls = [];
  const saved = { status: 'saved', rating: 'Hard', revision: 1 };
  const response = await handleExamkiReview(request({
    grade: 'Good', userId: 'spoofed', maxMarks: 3, schedulerState: 'spoofed',
  }), name => env[name], async (url, options) => {
    const route = new URL(url).pathname.split('/').at(-1);
    calls.push(route);
    if (route === 'user') {
      assert.equal(options.headers.authorization, 'Bearer test-token');
      return Response.json({ id: account });
    }

    assert.equal(options.headers.get('apikey'), env.SUPABASE_SERVICE_ROLE_KEY);
    const body = JSON.parse(options.body);
    assert.equal(body.p_user_id, account);
    assert.equal(body.p_question_id, 'test-1');
    assert.equal(body.p_request_id, requestId);
    assert.equal(body.p_expected_revision, 0);
    assert.equal(body.p_marks, 3);
    assert.equal(body.p_unaided, true);
    assert.equal(body.p_easy, false, 'the four-level rating is always requested');

    if (route === 'examki_prepare_review') {
      assert.equal(Object.keys(body).length, 7);
      return Response.json({ status: 'ready', reviewed_at: reviewedAt, retention: 75, max_marks: 4, rating: 'Hard', state: null });
    }
    assert.equal(route, 'examki_commit_review');
    assert.equal(body.p_retention, 75);
    assert.equal(body.p_state.last_review, reviewedAt);
    assert.equal(body.p_state.state, 'Learning');
    assert.equal(body.p_state.due, '2026-12-01T12:02:00.000Z', 'Hard on a new card waits slightly longer than Again');
    return Response.json(saved);
  });
  assert.deepEqual(calls, ['user', 'examki_prepare_review', 'examki_commit_review']);
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('cache-control'), 'private, no-store');
  assert.deepEqual(await response.json(), saved);
});

test('Easy is sent to the database and scheduled further out than Good', async () => {
  const bodies = {};
  const response = await handleExamkiReview(request({ marks: 4, easy: true }), name => env[name], async (url, options) => {
    const route = new URL(url).pathname.split('/').at(-1);
    if (route === 'user') return Response.json({ id: account });
    bodies[route] = JSON.parse(options.body);
    if (route === 'examki_prepare_review') {
      return Response.json({ status: 'ready', reviewed_at: reviewedAt, retention: 75, max_marks: 4, rating: 'Easy', state: null });
    }
    return Response.json({ status: 'saved', rating: 'Easy', revision: 1 });
  });
  assert.equal(response.status, 200);
  assert.equal(bodies.examki_prepare_review.p_easy, true);
  assert.equal(bodies.examki_commit_review.p_easy, true);
  const due = Date.parse(bodies.examki_commit_review.p_state.due) - Date.parse(reviewedAt);
  assert.ok(due > 30 * 86_400_000, `an Easy first review is scheduled weeks ahead (${due / 86_400_000} days)`);
});

test('Easy without full unaided marks, or a non-boolean easy, is refused before any database call', async () => {
  for (const overrides of [
    { marks: 4, unaided: false, easy: true },
    { marks: 4, easy: 'yes' },
    { marks: 4, easy: 1 },
  ]) {
    const calls = [];
    const response = await handleExamkiReview(request(overrides), name => env[name], async url => {
      calls.push(new URL(url).pathname.split('/').at(-1));
      return Response.json({});
    });
    assert.equal(response.status, 400, JSON.stringify(overrides));
    assert.deepEqual(calls, [], 'no network call for an invalid review');
  }
});

test('a rating that differs from the database rating is not saved', async () => {
  const calls = [];
  const response = await handleExamkiReview(request({ marks: 4, easy: true }), name => env[name], async (url) => {
    const route = new URL(url).pathname.split('/').at(-1);
    calls.push(route);
    if (route === 'user') return Response.json({ id: account });
    return Response.json({ status: 'ready', reviewed_at: reviewedAt, retention: 75, max_marks: 4, rating: 'Good', state: null });
  });
  assert.equal(response.status, 503);
  assert.deepEqual(calls, ['user', 'examki_prepare_review'], 'nothing was committed');
});

test('a previous result is returned without scheduling or committing again', async () => {
  const saved = { status: 'saved', rating: 'Good', revision: 1 };
  const calls = [];
  const response = await handleExamkiReview(request({ marks: 4 }), name => env[name], async url => {
    const route = new URL(url).pathname.split('/').at(-1);
    calls.push(route);
    return Response.json(route === 'user' ? { id: account } : saved);
  });
  assert.deepEqual(calls, ['user', 'examki_prepare_review']);
  assert.deepEqual(await response.json(), saved);
});

test('invalid credentials, nonmembers, and missing marks get no schedule', async () => {
  for (const [options, status, expectedCalls] of [
    [{ noAccess: true }, 404, ['user', 'examki_prepare_review']],
    [{ expired: true }, 401, ['user']],
    [{ invalidMark: true }, 400, []],
    [{ rogueOrigin: true }, 403, []],
  ]) {
    const calls = [];
    const response = await handleExamkiReview(
      request(options.invalidMark ? { marks: null } : {}, options.rogueOrigin ? { Origin: 'https://other.example.invalid' } : {}),
      name => env[name],
      async url => {
        const route = new URL(url).pathname.split('/').at(-1);
        calls.push(route);
        if (route === 'user') {
          return options.expired ? new Response(null, { status: 401 }) : Response.json({ id: account });
        }
        assert.equal(options.noAccess, true);
        return Response.json({ code: 'PT404' }, { status: 404 });
      },
    );
    assert.deepEqual(calls, expectedCalls);
    assert.equal(response.status, status);
  }
});
