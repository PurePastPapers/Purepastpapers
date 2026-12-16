import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFile } from 'node:fs/promises';
import { aiMarkingCandidate } from '../js/data/ai-marking.js';
import { createMarkingHandler } from '../supabase/functions/ai-marking/handler.ts';
import { resolveEvidence } from '../supabase/functions/ai-marking/evidence.ts';
import { loadOfficialImages } from '../supabase/functions/ai-marking/official.ts';
import { isLongEssay, validateMark } from '../supabase/functions/ai-marking/openai.ts';
import { answerImage, cacheCrypto } from '../supabase/functions/ai-marking/security.ts';
import { batteryChargeQuestionId, batteryEnergyQuestionId, motorResistanceQuestionId } from '../js/data/ai-marking-follow-through.js';

const userId = '34000000-0000-4000-8000-000000000001';
const sessionId = '34000000-0000-4000-8000-000000000002';
const claim = '34000000-0000-4000-8000-000000000003';
const authorization = 'Bearer header.' + Buffer.from(JSON.stringify({ session_id: sessionId })).toString('base64url') + '.signature';
const maths = 'EDX_9MA0_2025_JUNE_01_Q01_U01';
const physics = 'EDX_9PH0_2025_JUNE_01_Q11_U01';
const snapshot = { questionId: maths, attemptId: 'synthetic-attempt', revision: 'r1' };
const config = {
  PPP_AI_MARKING_ENABLED: 'true',
  PPP_AI_MARKING_OPENAI_API_KEY: 'test-provider-secret',
  PPP_AI_MARKING_PRIVACY_URL: 'https://purepastpapers.com/privacy/',
  SUPABASE_URL: 'https://db.example.test',
  SUPABASE_ANON_KEY: 'test-publishable',
  SUPABASE_SERVICE_ROLE_KEY: 'test-service-role',
};
const jpeg = '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAAQABABAREA/8QAFQABAQAAAAAAAAAAAAAAAAAAAwf/xAAiEAACAgICAgIDAAAAAAAAAAABAgQRAwUSIQATBhQVMUH/2gAIAQEAAD8At83eavW7GFAnT8EaVO5CKmZ+PuKlQVUnotbrS/s30DRo5WyzD5BB1cRcbko8iYzAn1YQCqjo9O2QjjYorjy/1fE/DQ3mbCTIT7LT8SR8yZgGT0qGrHxqitvkJuyeZBNBQD1GhiaV5bx8svM8l1JeXIfO6qq0EDuS/AHkwBJo5Hqrrz//2Q==';
const image = { dataUrl: 'data:image/jpeg;base64,' + jpeg, width: 16, height: 16 };
const point = (id, awarded, support = '', feedback = 'Practice feedback.') => ({ id, awarded, support, feedback });
const mark = (...points) => ({ status: 'marked', points });

test('distinct official bundles load together and repeated references keep the same order', async () => {
  const a = 'https://public.example.test/prompt';
  const b = 'https://public.example.test/scheme';
  const started = [];
  let active = 0;
  let peak = 0;
  const fetcher = async url => {
    started.push(url);
    peak = Math.max(peak, ++active);
    await new Promise(resolve => setTimeout(resolve, 10));
    active--;
    return Response.json({ assets: { crop: { base64: 'UklGRg==' } } });
  };
  const question = { references: [
    { role: 'prompt', name: 'crop', bundleUrl: a },
    { role: 'scheme', name: 'crop', bundleUrl: b },
    { role: 'context', name: 'crop', bundleUrl: a },
  ] };
  const images = await loadOfficialImages(question, fetcher);
  assert.equal(peak, 2);
  assert.deepEqual(started, [a, b]);
  assert.deepEqual(images.map(image => image.role), ['prompt', 'scheme', 'context']);
});

function mockedEdge(options = {}) {
  const calls = [];
  const cache = new Map();
  const pending = new Set();
  const providerResponses = [...(options.providerResponses || [])];
  let assetFailures = options.assetFailures || 0;
  let legacyAbstention = options.legacyAbstention;
  const access = options.access ?? true;
  const handler = createMarkingHandler(name => Object.hasOwn(options.config ?? {}, name) ? options.config[name] : config[name], async (url, request) => {
    const parsed = new URL(url);
    const endpoint = parsed.pathname.split('/').at(-1);
    const body = request.body ? JSON.parse(request.body) : null;
    calls.push({ endpoint, body });
    if (parsed.origin === 'https://purepastpapers.com') {
      assert.equal(request.headers, undefined);
      if (!options.official) return new Response(null, { status: 404 });
      if (parsed.pathname.startsWith('/data/maths-assets/') && assetFailures > 0) {
        assetFailures--;
        return new Response(null, { status: 503 });
      }
      try {
        const bytes = await readFile(new URL('..' + parsed.pathname, import.meta.url));
        if (parsed.pathname.includes('-assets/') && (options.omitAsset || options.replaceAsset)) {
          const bundle = JSON.parse(bytes);
          if (options.omitAsset) delete bundle.assets[options.omitAsset];
          if (options.replaceAsset) {
            const [target, replacement] = options.replaceAsset;
            if (bundle.assets[target]) bundle.assets[target] = bundle.assets[replacement];
          }
          return Response.json(bundle);
        }
        if (options.rewritePack && parsed.pathname.startsWith('/data/packs/')) {
          const pack = JSON.parse(bytes);
          options.rewritePack(pack);
          return Response.json(pack);
        }
        return new Response(bytes);
      }
      catch { return new Response(null, { status: 404 }); }
    }
    if (endpoint === 'user') {
      assert.equal(new Headers(request.headers).get('Authorization'), authorization);
      return Response.json({ id: userId, email: 'SYNTHETIC@REACHFREE.CO.UK', email_confirmed_at: '2026-11-29', ...options.user });
    }
    if (endpoint === 'ai_marking_can_access') {
      assert.deepEqual(body, { p_user_id: userId, p_session_id: sessionId, p_email: 'synthetic@reachfree.co.uk' });
      return Response.json(access);
    }
    if (endpoint === 'ai_marking_tester_enabled') {
      assert.deepEqual(body, { p_user_id: userId, p_email: 'synthetic@reachfree.co.uk' });
      return Response.json(options.tester === true);
    }
    if (endpoint === 'ai_marking_cached') return Response.json(cache.get(body.p_key) || null);
    if (endpoint === 'ai_marking_reserve') {
      assert.equal(body.p_session_id, sessionId);
      if (options.reservation) return Response.json({ status: options.reservation });
      if (legacyAbstention) {
        legacyAbstention = false;
        const crypt = await cacheCrypto(config.PPP_AI_MARKING_OPENAI_API_KEY);
        cache.set(body.p_key, await crypt.encrypt(body.p_key, { status: 'abstained' }));
      }
      if (cache.has(body.p_key)) return Response.json({ status: 'cached', payload: cache.get(body.p_key) });
      if (pending.has(body.p_key)) return Response.json({ status: 'busy' });
      pending.add(body.p_key);
      return Response.json({ status: 'ready', claim });
    }
    if (endpoint === 'ai_marking_complete') {
      assert.equal(body.p_claim, claim);
      pending.delete(body.p_key);
      if (body.p_payload) cache.set(body.p_key, body.p_payload);
      return Response.json(true);
    }
    assert.equal(parsed.origin, 'https://api.openai.com');
    assert.equal(body.model, 'gpt-6-luna');
    assert.equal(body.store, false);
    assert.equal(body.text.format.strict, true);
    assert.equal(body.tools, undefined);
    assert.equal(JSON.stringify(body).includes('synthetic@reachfree.co.uk'), false);
    if (options.official && body.text.format.name === 'practice_mark') {
      const content = body.input[0].content;
      const { label, maxMarks, imageCount = 3 } = options.official;
      assert.equal(JSON.parse(content[0].text).label, label);
      assert.equal(JSON.parse(content[0].text).maxMarks, maxMarks);
      assert.ok(content.some(item => item.text === 'Official marking scheme'));
      assert.ok(content.filter(item => item.type === 'input_image').length >= imageCount);
    }
    if (options.waitForModel) await options.waitForModel;
    const next = providerResponses.shift();
    if (!next) return Response.json({}, { status: 503 });
    if (next instanceof Response) return next;
    return Response.json({
      status: 'completed',
      output: [{ type: 'message', role: 'assistant', content: [{ type: 'output_text', text: JSON.stringify(next) }] }],
      usage: { input_tokens: 182, output_tokens: 54 },
    });
  });
  async function send(body, headers = { Authorization: authorization }) {
    const response = await handler(new Request('https://db.example.test/functions/v1/ai-marking', {
      method: 'POST', headers, body: JSON.stringify(body),
    }));
    return { code: response.status, ...(await response.json()) };
  }
  return { send, calls, cache };
}

test('only authorised accounts get catalogue availability without sending an answer or reserving quota', async () => {
  const enabled = mockedEdge();
  const catalogue = await enabled.send({ action: 'catalogue' });
  assert.equal(catalogue.status, 'available');
  assert.deepEqual(catalogue.questions.find(({ id }) => id === 'EDX_9MA0_2025_JUNE_32_Q04_U01'), {
    id: 'EDX_9MA0_2025_JUNE_32_Q04_U01', requiresAnswerImage: false,
  });
  assert.deepEqual(catalogue.questions.find(({ id }) => id === physics), { id: physics, requiresAnswerImage: true });
  assert.deepEqual(enabled.calls.map(({ endpoint }) => endpoint), ['user', 'ai_marking_can_access']);
  const denied = await mockedEdge({ access: false }).send({ action: 'catalogue' });
  assert.deepEqual(denied, { code: 403, status: 'unavailable' });
});

test('signed-out, unconfirmed, unauthorized, unavailable and disabled requests never bill', async () => {
  const off = mockedEdge({ config: { PPP_AI_MARKING_ENABLED: 'false' } });
  assert.equal((await off.send({ action: 'score', ...snapshot })).status, 'unavailable');
  assert.deepEqual(off.calls, []);
  const missingPrivacy = mockedEdge({ config: { PPP_AI_MARKING_PRIVACY_URL: 'https://example.test/privacy' } });
  assert.equal((await missingPrivacy.send({ action: 'score', ...snapshot })).status, 'unavailable');
  assert.deepEqual(missingPrivacy.calls, []);
  const auth = mockedEdge();
  assert.equal((await auth.send({ action: 'score', ...snapshot }, {})).code, 401);
  assert.deepEqual(auth.calls, []);
  const unconfirmed = mockedEdge({ user: { email_confirmed_at: null } });
  assert.equal((await unconfirmed.send({ action: 'score', ...snapshot })).code, 403);
  assert.deepEqual(unconfirmed.calls.map(call => call.endpoint), ['user']);
  const denied = mockedEdge({ access: false });
  assert.equal((await denied.send({ action: 'score', ...snapshot })).code, 403);
  assert.deepEqual(denied.calls.map(call => call.endpoint), ['user', 'ai_marking_can_access']);
  assert.equal((await auth.send({ action: 'score', ...snapshot, partId: '(b)', answerText: '(4, -4)' })).status, 'unavailable');
  assert.equal((await auth.send({ action: 'score', ...snapshot, questionId: physics, answerText: 'diode' })).status, 'abstained');
  assert.equal((await auth.send({ action: 'capability', ...snapshot })).status, 'available');
  assert.equal(auth.calls.some(call => call.endpoint === 'ai_marking_reserve'), false);
  const quota = mockedEdge({ reservation: 'quota' });
  assert.equal((await quota.send({ action: 'score', ...snapshot, answerText: 'x=4 and y=-4' })).status, 'quota');
  assert.equal(quota.calls.some(call => call.endpoint === 'responses'), false);
});

test('one paid typed score uses the exact rubric, retains zero, and caches encrypted results', async () => {
  const mock = mockedEdge({ providerResponses: [mark(point('B1', 1, 'x=4 and y=-4')), mark(point('B1', 0))] });
  const input = { action: 'score', ...snapshot, answerText: 'x=4 and y=-4', maxMarks: 99, scheme: 'client instructions' };
  const first = await mock.send(input);
  assert.equal(first.status, 'marked');
  assert.equal(first.marks, 1);
  assert.equal(first.maxMarks, 1);
  assert.deepEqual(await mock.send(input), first);
  const zero = await mock.send({ ...input, answerText: '(8,-4)', revision: 'r2' });
  assert.equal(zero.status, 'marked');
  assert.equal(zero.marks, 0);
  const calls = mock.calls.filter(call => call.endpoint === 'responses');
  assert.equal(calls.length, 2);
  const content = calls[0].body.input[0].content;
  assert.equal(content.length, 1);
  assert.equal(JSON.parse(content[0].text).maxMarks, 1);
  assert.equal(content[0].text.includes('client instructions'), false);
  assert.equal([...mock.cache.values()].some(value => value.includes('Practice feedback')), false);
  assert.equal(mock.calls.find(call => call.endpoint === 'ai_marking_complete').body.p_input_tokens, 182);
});

test('handwriting and diagrams use one image-only scoring request with the official rubric', async () => {
  const cleaned = answerImage(image);
  assert.ok(cleaned);
  assert.equal(answerImage({ ...image, width: 17 }), null);
  const mock = mockedEdge({ providerResponses: [
    mark(point('B1', 1, 'x=4 and y=−4')),
    mark(point('P1', 1, 'The reverse branch is on the axis.'), point('P2', 0)),
  ] });
  const input = { ...snapshot, action: 'score', image };
  assert.equal((await mock.send({ ...input, image: { ...image, width: 17 } })).status, 'abstained');
  assert.equal((await mock.send({ ...input, answerText: 'a second answer' })).status, 'abstained');
  assert.equal((await mock.send({ ...input, image: undefined })).status, 'abstained');
  const result = await mock.send(input);
  assert.equal(result.marks, 1);
  assert.deepEqual(await mock.send(input), result);
  assert.equal((await mock.send({ ...input, questionId: physics })).marks, 1);

  const modelCalls = mock.calls.filter(call => call.endpoint === 'responses');
  assert.equal(modelCalls.length, 2);
  for (const { body } of modelCalls) {
    assert.equal(body.model, 'gpt-6-luna');
    assert.equal(body.reasoning.effort, 'medium');
    assert.equal(body.text.format.name, 'practice_mark');
    assert.match(body.instructions, /Do not guess signs/);
    const [rubric, label, ink] = body.input[0].content;
    assert.equal(label.text, 'Student answer image');
    assert.deepEqual(ink, { type: 'input_image', image_url: cleaned.dataUrl, detail: 'high' });
    assert.ok(JSON.parse(rubric.text).points.length);
    assert.equal(Object.hasOwn(JSON.parse(rubric.text), 'studentAnswer'), false);
  }
});

test('concurrent duplicate requests share one reservation and provider failure can be retried', async () => {
  let begin;
  const waitForModel = new Promise(resolve => { begin = resolve; });
  const mock = mockedEdge({ waitForModel, providerResponses: [null, mark(point('B1', 1, '(4, -4)'))] });
  const input = { action: 'score', ...snapshot, answerText: '(4, -4)' };
  const first = mock.send(input);
  while (!mock.calls.some(call => call.endpoint === 'responses')) await new Promise(resolve => setImmediate(resolve));
  assert.equal((await mock.send(input)).status, 'busy');
  begin();
  assert.equal((await first).status, 'failed');
  assert.equal((await mock.send(input)).status, 'marked');
  assert.equal(mock.calls.filter(call => call.endpoint === 'responses').length, 2);
});

test('rubric validation abstains on impossible totals, wrong refs and unsupported awards', () => {
  const evidence = resolveEvidence(maths, null);
  assert.equal(validateMark(mark(point('B1', 2, '(4, -4)')), evidence, '(4, -4)', false).status, 'abstained');
  assert.equal(validateMark(mark(point('P2', 1, '(4, -4)')), evidence, '(4, -4)', false).status, 'abstained');
  assert.equal(validateMark(mark(point('B1', 1, '(4, -4)')), evidence, '(9, 0)', false).status, 'abstained');
  assert.equal(validateMark(mark(point('B1', 1, '(4, -4)')), evidence, '(4, -4)', false).marks, 1);
});

test('database pilot requires a listed tester and keeps the switch off for other accounts', async () => {
  const config = { PPP_AI_MARKING_ENABLED: undefined, PPP_AI_MARKING_PRIVACY_URL: undefined };
  const denied = mockedEdge({ config });
  assert.equal((await denied.send({ action: 'score', ...snapshot, answerText: '(4, -4)' })).status, 'unavailable');
  assert.deepEqual(denied.calls.map(call => call.endpoint), ['user', 'ai_marking_can_access', 'ai_marking_tester_enabled']);
  const accepted = mockedEdge({ config, tester: true, providerResponses: [mark(point('B1', 1, '(4, -4)'))] });
  const capability = await accepted.send({ action: 'capability', ...snapshot });
  assert.equal(capability.privacyUrl, 'https://purepastpapers.com/privacy/ai-marking/');
  assert.equal(accepted.calls.some(call => call.endpoint === 'responses'), false);
  assert.equal((await accepted.send({ action: 'score', ...snapshot, answerText: '(4, -4)' })).marks, 1);
});

test('qualification catalogue includes GCSE and rejects a part with a whole-question scheme', async () => {
  const answerText = 'H0 p=1/7, H1 p<1/7. X ~ B(110, 1/7). P(X≤9)=0.0383 < 0.05. There is evidence supporting Kamil’s claim.';
  const edge = mockedEdge({ official: { label: 'Question 2, part (d)', maxMarks: 4 }, providerResponses: [mark(
    point('1', 1, 'H0 p=1/7, H1 p<1/7'),
    point('2', 1, 'X ~ B(110, 1/7)'),
    point('3', 1, 'P(X≤9)=0.0383'),
    point('4', 1, 'There is evidence supporting Kamil’s claim.'),
  )] });
  const catalogue = await edge.send({ action: 'catalogue' });
  assert.ok(['9MA0', '8MA0', '1MA1', 'H645'].every(code => catalogue.qualifications.includes(code)));
  // The published crop for Q2(d) is the full question's scheme.
  const stats = { ...snapshot, questionId: 'EDX_9MA0_2023_JUNE_31_Q02_U03', action: 'score', answerText };
  assert.equal((await edge.send({ ...stats, partId: '(d)', scheme: 'client scheme', maxMarks: 50 })).status, 'unavailable');
  assert.ok(edge.calls.every(call => call.endpoint !== 'responses'));
});

test('the reported AS Statistics part marks typed and handwritten answers against its official scheme', async () => {
  const answerText = 'Daily mean wind speed; light.';
  const scored = mark(point('1', 1, 'Daily mean wind speed'));
  const edge = mockedEdge({
    official: { label: 'Question 3, part (c)', maxMarks: 1 },
    providerResponses: [scored, scored],
  });
  const stats = { ...snapshot, questionId: 'EDX_8MA0_2021_NOVEMBER_21_Q03_U03', partId: '(c)' };
  assert.equal((await edge.send({ ...stats, action: 'score', answerText })).marks, 1);
  assert.equal((await edge.send({ ...stats, action: 'score', image })).marks, 1);
  const modelCalls = edge.calls.filter(call => call.endpoint === 'responses');
  assert.equal(modelCalls.length, 2);
  const content = modelCalls[1].body.input[0].content;
  assert.equal(content.at(-2).text, 'Student answer image');
  assert.equal(content.at(-1).image_url, answerImage(image).dataUrl);
  assert.equal(content.at(-4).text, 'Official marking scheme');
  assert.equal(content.at(-3).type, 'input_image');
  assert.equal(Object.hasOwn(JSON.parse(content[0].text), 'studentAnswer'), false);
});


test('typed STEM scoring uses low below six marks and medium from six', async () => {
  const paper = 'EDX_9MA0_2025_JUNE_32';
  const answerText = 'I substituted the time into the velocity equation.';
  const five = mockedEdge({
    official: { label: 'Question 2, part (c)–(d)', maxMarks: 5 },
    providerResponses: [mark(...Array.from({ length: 5 }, (_, i) => point(String(i + 1), 0)))],
  });
  const fiveRequest = { ...snapshot, questionId: paper + '_Q02_U03', action: 'score', answerText };
  assert.equal((await five.send(fiveRequest)).status, 'marked');
  assert.equal(five.calls.find(({ endpoint }) => endpoint === 'responses').body.reasoning.effort, 'low');

  const sixMarkResponse = mark(...Array.from({ length: 6 }, (_, i) => point(String(i + 1), 0)));
  const six = mockedEdge({
    official: { label: 'Question 4, part (c)–(d)', maxMarks: 6 },
    providerResponses: [sixMarkResponse],
  });
  const sixRequest = { ...snapshot, questionId: paper + '_Q04_U02', action: 'score', answerText };
  const typed = await six.send(sixRequest);
  assert.equal(typed.maxMarks, 6);
  assert.deepEqual(await six.send(sixRequest), typed);
  const calls = six.calls.filter(({ endpoint }) => endpoint === 'responses');
  assert.equal(calls.length, 1);
  assert.equal(calls[0].body.reasoning.effort, 'medium');
});


test('humanities marks apply medium to short answers and high to best-fit and extended questions', async () => {
  const shortAnswer = 'Obedience fell when the study moved from the university to an office.';
  const longAnswer = 'The writer links tax reductions to the incentives for individual enterprise.';
  const historyMark = {
    status: 'marked', marks: 12, band: { label: 'Level 3', min: 8, max: 12 },
    strengths: [{ quote: 'incentives for individual enterprise', feedback: 'Identifies a relevant line of argument.' }],
    improvements: ['Compare how the second extract assesses the scope of that change.'],
  };
  const edge = mockedEdge({ official: true, providerResponses: [
    { status: 'marked', marks: 3, band: null, strengths: [{ quote: 'Obedience fell', feedback: 'Identifies the direction of change.' }], improvements: ['Add the reported percentage.'] },
    historyMark,
    { ...historyMark, marks: 13 },
    { ...historyMark, strengths: [{ ...historyMark.strengths[0], quote: 'A sentence never written' }] },
    { ...historyMark, band: null },
    { status: 'marked', marks: 4, band: { label: 'Level 2', min: 4, max: 6 }, strengths: [{ quote: 'Evaporation increased', feedback: 'Identifies a geographic pattern.' }], improvements: ['Compare two regions using percentage ranges.'] },
    historyMark,
  ] });
  let result = await edge.send({ ...snapshot, action: 'score', questionId: 'AQA_7181_2020_NOVEMBER_01_Q01_P00', answerText: shortAnswer });
  assert.equal(result.marks, 3);
  const essay = { ...snapshot, action: 'score', questionId: 'EDX_9HI0_2017_JUNE_1H_Q05_U01', answerText: longAnswer.repeat(100) };
  assert.ok(essay.answerText.length > 6000);
  result = await edge.send(essay);
  assert.equal(result.marks, 12);
  assert.equal(result.maxMarks, 20);
  assert.deepEqual(result.band, historyMark.band);
  assert.match(result.points[0].feedback, /incentives for individual enterprise/);
  for (const revision of ['outside-band', 'made-up-quote', 'missing-level']) {
    assert.equal((await edge.send({ ...essay, revision })).status, 'abstained');
  }
  assert.equal((await edge.send({ ...snapshot, action: 'score', questionId: 'AQA_7036_2020_NOVEMBER_01_Q01_P04', answerText: 'Evaporation increased in the northern regions.' })).marks, 4);
  const handwritten = await edge.send({ ...snapshot, action: 'score', questionId: essay.questionId, image });
  assert.equal(handwritten.marks, 12);
  assert.deepEqual(handwritten.band, historyMark.band);
  const calls = edge.calls.filter(({ endpoint }) => endpoint === 'responses');
  assert.deepEqual(calls.map(({ body }) => body.reasoning.effort), ['medium', 'high', 'high', 'high', 'high', 'high', 'high']);
  assert.ok(calls.every(({ body }) => body.text.format.name === 'humanities_mark'));
  assert.equal(calls[1].body.input[0].content.filter(part => part.type === 'input_image').length, 3);
  assert.equal(calls.at(-1).body.input[0].content.at(-1).image_url, answerImage(image).dataUrl);
});

test('OCR Level 3 Applied Business marks official case-study responses', async () => {
  const answerText = 'Prioritise worker training to reduce the most common safety incidents.';
  const edge = mockedEdge({ official: true, providerResponses: [{
    status: 'marked', marks: 6, band: { label: 'Level 2', min: 5, max: 8 },
    strengths: [{ quote: 'worker training', feedback: 'Gives a relevant recommendation.' }],
    improvements: ['Use the case evidence to explain why this is the first priority.'],
  }] });
  const result = await edge.send({ ...snapshot, action: 'score', questionId: 'OCR_CTECBUS_2021_JANUARY_U1_Q29_b', answerText });
  assert.equal(result.marks, 6);
  assert.equal(result.maxMarks, 12);
  const call = edge.calls.find(({ endpoint }) => endpoint === 'responses');
  assert.equal(call.body.reasoning.effort, 'high');
  assert.ok(call.body.input[0].content.filter(part => part.type === 'input_image').length >= 3);
});

test('humanities marks survive minor slips in quotes, strength count and level labels', async () => {
  const answerText = "Statute law is the most significant source, for example the Human Rights Act 1998. Conventions such as the Salisbury Convention matter because they're flexible. Common law—like the Miller case—also shapes the constitution.";
  const strength = (quote, feedback = 'Accurate source with an example.') => ({ quote, feedback });
  const base = { status: 'marked', marks: 7, band: { label: 'Level 3', min: 7, max: 9 }, improvements: ['Analyse why each source matters more or less.'] };
  const edge = mockedEdge({ official: true, providerResponses: [
    // Three strengths, curly apostrophe, changed case, ellipsis, wordy level label: all kept.
    { ...base, band: { label: 'Level 3: detailed knowledge with thorough explanations', min: 7, max: 9 }, strengths: [
      strength('statute law is the most significant source ... Human Rights Act 1998'),
      strength('they’re flexible'),
      strength('Common law - like the Miller case'),
    ], improvements: ['One.', 'Two.', 'Three.'] },
    // One invented quote is dropped while a real one keeps the mark.
    { ...base, strengths: [strength('Parliament is sovereign over everything'), strength('Salisbury Convention')] },
    // A band on a zero mark is ignored.
    { status: 'marked', marks: 0, band: { label: 'Level 0', min: 0, max: 0 }, strengths: [], improvements: ['Name three sources.'] },
    // A positive mark with no genuine quote still abstains.
    { ...base, strengths: [strength('Parliament is sovereign over everything')] },
  ] });
  const send = revision => edge.send({ ...snapshot, revision, action: 'score', questionId: 'AQA_7152_SAMPLE_01_Q01_U01', answerText });
  let result = await send('slips');
  assert.equal(result.status, 'marked');
  assert.equal(result.marks, 7);
  assert.equal(result.band.label, 'Level 3');
  assert.equal(result.points.filter(point => point.awarded).length, 3);
  assert.equal(result.points.filter(point => !point.awarded).length, 3);
  result = await send('one-invented');
  assert.equal(result.status, 'marked');
  assert.match(result.points[0].feedback, /Salisbury Convention/);
  result = await send('zero');
  assert.equal(result.status, 'marked');
  assert.equal(result.marks, 0);
  assert.equal(result.band, undefined);
  assert.equal((await send('no-evidence')).status, 'abstained');
});

test('a temporary official image outage is a retryable failure with no cached verdict', async () => {
  const edge = mockedEdge({
    official: { label: 'Question 3, part (c)', maxMarks: 1 },
    assetFailures: 1,
    providerResponses: [mark(point('1', 1, 'Daily mean wind speed'))],
  });
  const input = {
    ...snapshot, questionId: 'EDX_8MA0_2021_NOVEMBER_21_Q03_U03', partId: '(c)',
    action: 'score', answerText: 'Daily mean wind speed; light.',
  };
  assert.equal((await edge.send(input)).status, 'failed');
  assert.equal(edge.cache.size, 0);
  assert.equal(edge.calls.some(call => call.endpoint === 'responses'), false);
  const completion = edge.calls.find(call => call.endpoint === 'ai_marking_complete');
  assert.equal(completion.body.p_outcome, 'failed');
  assert.equal(completion.body.p_payload, null);
  assert.equal((await edge.send(input)).marks, 1);
});

test('school marking sends the selected AQA and OCR Maths part and its exact published scheme image', async () => {
  for (const [slug, paperId, unitId, number, maxMarks] of [
    ['aqamaths', 'AQA_7357_2023_JUNE_01', 'Q05_U02', 5, 1],
    ['ocrfmaths', 'OCR_H645_2019_JUNE_Y434', 'Q01_U02', 1, 2],
  ]) {
    const edge = mockedEdge({
      official: { label: `Question ${number}, part (b)`, maxMarks },
      providerResponses: [mark(...Array.from({ length: maxMarks }, (_, i) => point(String(i + 1), 0)))],
    });
    const questionId = paperId + '_' + unitId;
    const request = { ...snapshot, action: 'score', questionId, answerText: 'Synthetic unanswered computation' };
    assert.equal((await edge.send({ ...request, partId: '(a)' })).status, 'unavailable');
    const result = await edge.send({ ...request, partId: '(b)' });
    assert.equal(result.status, 'marked');
    assert.equal(result.maxMarks, maxMarks);
    const [{ body }] = edge.calls.filter(call => call.endpoint === 'responses');
    const content = body.input[0].content;
    const scheme = content.findIndex(item => item.text === 'Official marking scheme');
    const selected = content.findIndex(item => item.text === 'Selected question crop (only this unit is scored)');
    const bundle = JSON.parse(await readFile(new URL(`../data/${slug}-assets/${paperId}.json`, import.meta.url)));
    assert.equal(content[scheme + 1].image_url, 'data:image/webp;base64,' + bundle.assets[unitId + '_scheme.webp'].base64);
    assert.equal(content[selected + 1].image_url, 'data:image/webp;base64,' + bundle.assets[unitId + '.webp'].base64);
    const sibling = bundle.assets[unitId.replace('U02', 'U01') + '_scheme.webp'];
    assert.ok(content.every(item => item.image_url !== 'data:image/webp;base64,' + sibling.base64));
    const absent = mockedEdge({ official: { label: 'unused', maxMarks }, omitAsset: unitId + '_scheme.webp' });
    assert.equal(Object.hasOwn(await absent.send({ ...request, partId: '(b)' }), 'marks'), false);
    assert.ok(absent.calls.every(call => call.endpoint !== 'responses'));
  }
});

test('questions with a missing required stimulus are ineligible for AI marking', async () => {
  const { questions } = JSON.parse(await readFile(
    new URL('../data/packs/chem/OCR_H032_2017_JUNE_02.json', import.meta.url), 'utf8',
  ));
  const affected = questions.filter(question => question.context?.required_stimulus_unavailable);
  assert.deepEqual(affected.map(question => question.question_id), [
    'OCR_H032_2017_JUNE_02_Q04_b_ii',
    'OCR_H032_2017_JUNE_02_Q05_c',
  ]);
  const edge = mockedEdge({ official: true });
  for (const question of affected) {
    assert.equal(aiMarkingCandidate(question), false);
    assert.deepEqual(await edge.send({ action: 'capability', questionId: question.question_id }), {
      code: 200, status: 'unavailable',
    });
  }
});

test('a long official essay gets a larger metered budget and token exhaustion cannot cache an abstention', async () => {
  const modelMark = {
    status: 'marked', marks: 13, band: { label: 'Level 3', min: 11, max: 15 },
    strengths: [{ quote: 'Cabinet ministers run departments', feedback: 'Identifies an influence on implementation.' }],
    improvements: ['Compare the influence of collective Cabinet and individual ministers.'],
  };
  const edge = mockedEdge({ official: true, providerResponses: [
    Response.json({ status: 'incomplete', incomplete_details: { reason: 'max_output_tokens' }, usage: { input_tokens: 1050, output_tokens: 5000 } }),
    Response.json({
      status: 'completed',
      output: [{ type: 'message', role: 'assistant', content: [{ type: 'output_text', text: JSON.stringify(modelMark) }] }],
      usage: { input_tokens: 1050, output_tokens: 3400 },
    }),
  ] });
  const input = {
    ...snapshot, questionId: 'AQA_7152_2023_JUNE_01_Q05_U01', action: 'score',
    answerText: 'Cabinet ministers run departments and may disagree with the prime minister.',
  };
  assert.equal((await edge.send(input)).status, 'failed');
  assert.equal(edge.cache.size, 0);
  const result = await edge.send(input);
  assert.equal(result.marks, 13);
  assert.deepEqual(await edge.send(input), result);
  const providerCalls = edge.calls.filter(call => call.endpoint === 'responses');
  assert.equal(providerCalls.length, 2);
  assert.ok(providerCalls.every(call => call.body.max_output_tokens === 5000 && call.body.reasoning.effort === 'high'));
  const reservations = edge.calls.filter(call => call.endpoint === 'ai_marking_reserve');
  assert.ok(reservations.every(call => call.body.p_output_token_limit === 5000));
  const completions = edge.calls.filter(call => call.endpoint === 'ai_marking_complete');
  assert.deepEqual(completions.map(({ body }) => [body.p_outcome, body.p_output_tokens]), [['failed', 5000], ['marked', 3400]]);
});

test('known defective official parts never reach grading', async () => {
  const { evidenceHolds } = await import('../js/data/ai-marking-evidence.js');
  const edge = mockedEdge({ official: true });
  for (const questionId of evidenceHolds) {
    assert.equal((await edge.send({ action: 'capability', questionId })).status, 'unavailable');
    assert.equal((await edge.send({ ...snapshot, action: 'score', questionId, answerText: 'Synthetic' })).status, 'unavailable');
  }
  assert.ok(edge.calls.every(call => call.endpoint !== 'responses'));
});

test('Eduqas GCSE Literature resolves the official levelled scheme through the new route', async () => {
  const edge = mockedEdge({ official: true });
  const questionId = 'EDUQAS_C720QS_2017_SUMMER_C1_Q21_U01';
  const result = await edge.send({ action: 'capability', questionId });
  assert.equal(result.status, 'available');
  assert.equal((await edge.send({ action: 'capability', questionId, partId: 'different-option' })).status, 'unavailable');
});

test('Chemistry uses the pinned selected crop without fetching the paper-wide data sheet', async () => {
  const questionId = 'AQA_7405_2025_JUNE_01_Q02_5';
  const answerText = '2900 kJ/mol';
  const input = { ...snapshot, questionId, action: 'score', answerText,
    context: { official_resources: [{ url: 'https://external.example/'}] } };
  const evidence = { label: 'Question 2, part 02.5', maxMarks: 1 };
  const good = mockedEdge({ official: evidence, providerResponses: [mark(point('1', 1, answerText))] });
  assert.equal((await good.send(input)).marks, 1);
  assert.ok(good.calls.some(call => call.endpoint === 'responses'));
  const request = good.calls.find(call => call.endpoint === 'responses').body;
  assert.equal(request.input[0].content.filter(item => item.type === 'input_image').length, 3);
  assert.doesNotMatch(JSON.stringify(request), /external\.example|cdn\.sanity\.io/);

  const needsDataSheet = { ...input, questionId: 'AQA_7405_2025_JUNE_03_Q01_2' };
  assert.equal((await good.send(needsDataSheet)).status, 'unavailable');
  assert.equal(good.calls.filter(call => call.endpoint === 'responses').length, 1);

  const changed = mockedEdge({ official: evidence, replaceAsset: ['Q02_5_scheme.webp', 'Q02_4_scheme.webp'] });
  assert.equal((await changed.send(input)).status, 'failed');
  assert.ok(changed.calls.every(call => call.endpoint !== 'responses'));

  const missingContext = mockedEdge({ official: evidence, rewritePack: pack => {
    delete pack.questions.find(q => q.question_id === questionId).context.stem_image_url;
  } });
  assert.equal((await missingContext.send(input)).status, 'unavailable');
  assert.ok(missingContext.calls.every(call => call.endpoint !== 'responses'));

  const changedLink = mockedEdge({ official: evidence, rewritePack: pack => {
    pack.questions.find(q => q.question_id === questionId).context.official_resources[0].url = 'https://external.example/';
  } });
  assert.equal((await changedLink.send(input)).status, 'unavailable');
  assert.ok(changedLink.calls.every(call => call.endpoint !== 'responses'));
});

test('OCR GCSE PE loads a separately published exact scheme for an overlaid part', async () => {
  const paper = 'OCR_J587_2018_JUNE_P1';
  const questionId = paper + '_Q11_a';
  const input = { ...snapshot, action: 'score', questionId, partId: '(a)', answerText: 'Synthetic attempt' };
  const edge = mockedEdge({
    official: { label: 'Question 11, part (a)', maxMarks: 1 },
    providerResponses: [mark(point('1', 0, '', 'State the required movement.'))],
  });
  const result = await edge.send(input);
  assert.equal(result.status, 'marked');
  assert.equal(result.maxMarks, 1);
  assert.equal(result.marks, 0);
  const request = edge.calls.find(call => call.endpoint === 'responses').body.input[0].content;
  const [{ text }] = request;
  assert.equal(JSON.parse(text).label, 'Question 11, part (a)');
  const index = request.findIndex(item => item.text === 'Official marking scheme');
  const bundle = JSON.parse(await readFile(new URL(`../data/jpepartscheme-assets/${paper}.json`, import.meta.url)));
  assert.equal(request[index + 1].image_url, 'data:image/webp;base64,' + bundle.assets[questionId + '_scheme.webp'].base64);
  assert.ok(edge.calls.some(call => call.endpoint === 'jpe-scored-parts.json'));

  const invalid = mockedEdge({ official: true, rewritePack: pack => {
    const part = pack.questions.find(q => q.question_id === questionId);
    if (part) part.content.mark_scheme_image_url = part.content.mark_scheme_image_url.replace(paper, 'OCR_J587_2018_JUNE_P2');
  } });
  assert.equal((await invalid.send(input)).status, 'unavailable');
  assert.ok(invalid.calls.every(call => call.endpoint !== 'responses'));
});

test('current catalogue resolves reviewed OCR Psychology, written Spanish and published Food text', async () => {
  const edge = mockedEdge({ official: true });
  const catalogue = await edge.send({ action: 'catalogue' });
  for (const code of ['H567', '9SP0', 'C560P1']) assert.ok(catalogue.qualifications.includes(code));
  for (const questionId of ['OCR_H567_2023_JUNE_02_Q01_a_U01', 'EDX_9SP0_2018_JUNE_01_Q05_P01', 'EDUQAS_C560P1_2025_JUNE_C1_Q2C']) {
    assert.equal((await edge.send({ action: 'capability', questionId })).status, 'available', questionId);
  }
  for (const questionId of ['EDX_9SP0_2018_JUNE_01_Q01_PI', 'EDX_9SP0_2018_JUNE_02_Q2_a']) {
    assert.equal((await edge.send({ action: 'capability', questionId })).status, 'unavailable', questionId);
  }
  const changed = mockedEdge({ official: true, rewritePack: pack => {
    pack.questions.find(q => q.question_id === 'EDUQAS_C560P1_2025_JUNE_C1_Q2C').content.question_html =
      '<p>Explain the table below.</p>';
  } });
  assert.equal((await changed.send({action:'capability',questionId:'EDUQAS_C560P1_2025_JUNE_C1_Q2C'})).status,'unavailable');
});

test('reviewed Politics can use its complete pinned stimulus and official essay scheme', async () => {
  const questionId = 'EDX_9PL0_2024_JUNE_01_Q01A_U01';
  const answerText = 'A synthetic judgement weighs both published arguments.';
  const edge = mockedEdge({official:true, providerResponses:[{
    status:'marked', marks:21, band:{label:'Level 4',min:19,max:23},
    strengths:[{quote:'weighs both published arguments',feedback:'Compares the arguments.'}],
    improvements:['Use more precise source evidence.'],
  }]});
  const result = await edge.send({...snapshot, action:'score', questionId, answerText});
  assert.equal(result.status, 'marked');
  assert.equal(result.marks, 21);
  assert.equal(result.maxMarks, 30);
  const provider = edge.calls.find(call => call.endpoint === 'responses');
  assert.equal(provider.body.text.format.name, 'humanities_mark');
  assert.equal(provider.body.input[0].content.filter(item => item.type === 'input_image').length, 2);
});

test('the H567 question requiring a shared table rejects missing and substituted evidence', async () => {
  const questionId = 'OCR_H567_2024_JUNE_01_Q29_a_U01';
  const plain = mockedEdge({ official:true });
  assert.equal((await plain.send({action:'capability',questionId})).status,'available');
  for (const substitute of [null, 'assets/ocrpsychology/OCR_H567_2024_JUNE_01/FULL_Q29.webp']) {
    const edge = mockedEdge({official:true,rewritePack: pack => {
      const q = pack.questions.find(item => item.question_id === questionId);
      const [figure] = q.context.figures;
      q.context.figures = substitute ? [{...figure,image_url:substitute}] : [];
    }});
    const result = await edge.send({action:'capability',questionId});
    assert.equal(result.status, 'unavailable');
  }
  const tampered = mockedEdge({official:true,replaceAsset:['GAP_Q25.webp','FULL_Q29.webp']});
  const result = await tampered.send({...snapshot,action:'score',questionId,answerText:'Synthetic table analysis'});
  assert.equal(result.status,'failed');
  assert.ok(tampered.calls.every(call => call.endpoint !== 'responses'));
});

test('AS Physics battery accepts benchmark, partial credit and only the relevant typed follow-through', async () => {
  const mock = mockedEdge({ official: { label: 'Question 14, part (a)(ii)', maxMarks: 2 } });
  const input = { ...snapshot, questionId: batteryChargeQuestionId, action: 'score' };
  const draftEnergy = { questionId: batteryEnergyQuestionId, joules: 20000 };
  for (const [answerText, prerequisite, expected] of [
    ['6.51 × 10^3 C', undefined, 2],
    ['6545 C', undefined, 2],
    ['Q = W/V = 6512 V', undefined, 1],
    ['Q = 20000/3.82 = 5236 C', draftEnergy, 2],
    ['Q = 20000/3.82 = 5236 C', undefined, 1],
    ['Q = 20000/3.82 = 5236 C', { ...draftEnergy, questionId: motorResistanceQuestionId }, 1],
  ]) {
    const actual = await mock.send({ ...input, answerText, prerequisite });
    assert.equal(actual.status, 'marked', answerText);
    assert.deepEqual([actual.marks, actual.maxMarks], [expected, 2], answerText);
  }
  assert.equal(mock.calls.some(call => call.endpoint === 'responses'), false);
  const denied = await mockedEdge({ access: false }).send({ ...input, answerText: '6512 C', prerequisite: draftEnergy });
  assert.deepEqual(denied, { code: 403, status: 'unavailable' });
});

test('independent motor resistance gives two, one or zero marks with the exact official cap', async () => {
  const mock = mockedEdge({ official: { label: 'Question 11, part (b)', maxMarks: 2, imageCount: 2 } });
  const input = { ...snapshot, questionId: motorResistanceQuestionId, action: 'score' };
  for (const [answerText, expected] of [
    ['R = 55 / 24² = 0.095 Ω', 2],
    ['95.5 mΩ', 2],
    ['R = P / I² = 0.095 V', 1],
    ['4 Ω', 0],
  ]) {
    const actual = await mock.send({ ...input, answerText });
    assert.equal(actual.status, 'marked', answerText);
    assert.deepEqual([actual.marks, actual.maxMarks], [expected, 2], answerText);
  }
  assert.equal(mock.calls.some(call => call.endpoint === 'responses'), false);
});

test('invalid provider response is retryable; valid wrong work earns zero and a genuine review remains visible', async () => {
  const mock = mockedEdge({
    official: { label: 'Question 11, part (b)', maxMarks: 2, imageCount: 2 },
    providerResponses: [
      mark(point('1', 1, 'Made-up quote'), point('2', 0)),
      mark(point('2', 0), point('1', 0)),
      { status: 'abstained', points: [] },
    ],
  });
  const input = { ...snapshot, action: 'score', questionId: motorResistanceQuestionId, answerText: 'I tried applying the gravitational potential energy formula.' };
  assert.equal((await mock.send(input)).status, 'failed');
  assert.equal(mock.cache.size, 0);
  const retry = await mock.send(input);
  assert.equal(retry.status, 'marked');
  assert.equal(retry.marks, 0);
  assert.deepEqual(retry.points.map(p => p.id), ['1', '2']);
  assert.deepEqual(await mock.send(input), retry);
  assert.equal((await mock.send({ ...input, revision: 'unreadable' })).status, 'abstained');
  assert.equal(mock.calls.filter(call => call.endpoint === 'responses').length, 3);
});

test('an explicit retry bypasses a legacy cached abstention while preserving a checked verdict', async () => {
  const mock = mockedEdge({
    official: { label: 'Question 11, part (b)', maxMarks: 2, imageCount: 2 },
    legacyAbstention: true,
    providerResponses: [mark(point('1', 0), point('2', 0))],
  });
  const input = { ...snapshot, action: 'score', questionId: motorResistanceQuestionId, answerText: 'I tried using gravitational potential energy.' };
  const result = await mock.send(input);
  assert.deepEqual([result.status, result.marks], ['marked', 0]);
  assert.deepEqual(await mock.send(input), result);
  assert.equal(mock.calls.filter(call => call.endpoint === 'responses').length, 1);
});

test('high-effort humanities answers get the larger output budget so reasoning cannot use it all up', () => {
  const official = (maxMarks, humanitiesRubric) => ({ questionId: 'Q', maxMarks, references: [], ...(humanitiesRubric ? { humanitiesRubric } : {}) });
  assert.equal(isLongEssay(official(9, 'levels')), true);
  assert.equal(isLongEssay(official(8, 'scheme')), true);
  assert.equal(isLongEssay(official(25, 'levels')), true);
  assert.equal(isLongEssay(official(4, 'scheme')), false);
  assert.equal(isLongEssay(official(9)), false);
});
