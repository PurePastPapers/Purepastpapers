import assert from 'node:assert/strict';
import { test } from 'node:test';
import { handleExamkiReview } from '../supabase/functions/examki-review/index.ts';
import { collectReviewAvailability } from '../tools/perf/examki-review-availability.mjs';
import { linkGroups } from '../js/engine/linked-parts.js';
import { REVIEW_AVAILABILITY_BUCKETS, reviewAvailabilityBucket } from '../js/examki/review-availability.js';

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
  const saved = { status: 'saved', rating: 'Again', revision: 1 };
  const response = await handleExamkiReview(request({
    grade: 'Good', userId: 'spoofed', maxMarks: 3, schedulerState: 'spoofed',
  }), name => env[name], async (url, options) => {
    const target = new URL(url);
    if (target.origin === origin) {
      calls.push('availability');
      assert.equal(target.pathname, `/data/examki-review/${reviewAvailabilityBucket('test-1')}.json`);
      assert.equal(options.cache, 'no-store');
      assert.equal(options.headers, undefined, 'no Auth or service credentials go to the catalogue');
      return Response.json({ version: 1, complete: true, marks: { 'test-1': 4 } });
    }
    const route = target.pathname.split('/').at(-1);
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

    if (route === 'examki_prepare_review') {
      assert.equal(Object.keys(body).length, 6);
      return Response.json({ status: 'ready', reviewed_at: reviewedAt, retention: 75, max_marks: 4, rating: 'Again', state: null });
    }
    assert.equal(route, 'examki_commit_review');
    assert.equal(body.p_retention, 75);
    assert.equal(body.p_state.last_review, reviewedAt);
    // A miss is scheduled in days: the next day, never a minute later.
    assert.equal(body.p_state.state, 'Review');
    assert.equal(body.p_state.due, '2026-12-02T12:00:00.000Z');
    return Response.json(saved);
  });
  assert.deepEqual(calls, ['user', 'examki_prepare_review', 'availability', 'examki_commit_review']);
  assert.equal(response.status, 200);
  assert.equal(response.headers.get('cache-control'), 'private, no-store');
  assert.deepEqual(await response.json(), saved);
});

test('a previous result is returned without consulting the catalogue or committing again', async () => {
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

test('a formerly due card whose prerequisite is withheld cannot be graded or advanced', async () => {
  const makeQuestion = (question_id, extra = {}) => ({
    question_id, paper_id: 'paper', source_type: 'real_past_paper', marks: 4,
    content: { question_html: '<p>Synthetic prompt</p>', mark_scheme_html: '<p>Synthetic scheme</p>' },
    ...extra,
  });
  function shard(withheld) {
    const papersById = new Map([['paper', { paper_id: 'paper', paper_type: 'real_past_paper' }]]);
    const questions = [
      makeQuestion('prerequisite', withheld ? { context: { required_stimulus_unavailable: true } } : {}),
      makeQuestion('test-1', { depends_on_question_ids: ['prerequisite'] }),
    ];
    const questionsById = new Map(questions.map(q => [q.question_id, q]));
    linkGroups(questionsById, papersById);
    const shards = Array.from({ length: REVIEW_AVAILABILITY_BUCKETS }, () => new Map());
    collectReviewAvailability({ questionsById, papersById }, shards);
    return Object.fromEntries(shards[reviewAvailabilityBucket('test-1')]);
  }
  assert.equal(shard(false)['test-1'], 4);
  const withheld = shard(true);
  assert.equal(withheld['test-1'], null);

  for (const [published, expected, status] of [
    [Response.json({ version: 1, complete: false, marks: withheld }), 409, 'unavailable'],
    [Response.json({ version: 1, complete: true, marks: {} }), 409, 'unavailable'],
    [Response.json({ version: 1, complete: true, marks: { 'test-1': 3 } }), 409, 'unavailable'],
    [Response.json({ version: 1, complete: false, marks: {} }), 503, undefined],
    [new Response(null, { status: 404 }), 503, undefined],
  ]) {
    const calls = [];
    const response = await handleExamkiReview(request(), name => env[name], async url => {
      const target = new URL(url);
      const route = target.origin === origin ? 'availability' : target.pathname.split('/').at(-1);
      calls.push(route);
      if (route === 'user') return Response.json({ id: account });
      if (route === 'availability') return published;
      assert.equal(route, 'examki_prepare_review');
      return Response.json({ status: 'ready', reviewed_at: reviewedAt, retention: 75, max_marks: 4, rating: 'Again', state: null });
    });
    assert.equal(response.status, expected);
    assert.equal((await response.json()).status, status);
    assert.deepEqual(calls, ['user', 'examki_prepare_review', 'availability']);
  }
});
