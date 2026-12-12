import { batteryChargeQuestionId, motorResistanceQuestionId } from '../../../js/data/ai-marking-follow-through.js';
import { physicsCalculationRevision, checkedBatteryEnergy, reviewedPhysicsCalculation } from './physics-calculations.ts';
import { loadOfficialImages, officialQualifications, officialRoutes, resolveOfficialQuestion } from './official.ts';
import { evidenceFixtures, resolveEvidence } from './evidence.ts';
import { ANSWER_LIMIT, HUMANITIES_ANSWER_LIMIT, askLuna, isLongEssay, LONG_ESSAY_OUTPUT_TOKENS, MODEL, PROMPT_VERSION, scoreReasoningEffort, type Result } from './openai.ts';
import { answerImage, cacheCrypto, identifier, readBoundedJSON, sessionIdFromVerifiedToken, uuid } from './security.ts';

const pilotNotice = 'https://purepastpapers.com/privacy/ai-marking/';

const origins = new Set([
  'https://purepastpapers.com',
  'https://www.purepastpapers.com',
  'http://localhost:5173',
  'http://127.0.0.1:5173',
]);
type Env = (name: string) => string | undefined;
type Reservation = {
  status: 'ready' | 'cached' | 'busy' | 'quota' | 'unavailable';
  claim?: string;
  payload?: string;
};

function configuredKey(env: Env, fallback: string, jsonMap: string): string | undefined {
  const direct = env(fallback);
  if (direct) return direct;
  const key = JSON.parse(env(jsonMap) || '{}')?.default;
  return typeof key === 'string' && key ? key : undefined;
}

function configuredPrivacyURL(value?: string) {
  if (!value) return null;
  try {
    const url = new URL(value);
    if (origins.has(url.origin) && url.protocol === 'https:' &&
        /^\/privacy(?:\.html|\/)?$/.test(url.pathname) && !url.username && !url.password &&
        !url.search && !url.hash) return url.href;
  } catch {
    // Keep the feature disabled without a configured PPP privacy notice.
  }
  return null;
}

export function createMarkingHandler(env: Env, fetcher: typeof fetch = fetch) {
  return async (request: Request) => {
    const origin = request.headers.get('Origin') || '';
    const headers = new Headers({
      'Cache-Control': 'no-store',
      'Content-Type': 'application/json; charset=utf-8',
      'Vary': 'Origin',
    });
    const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers });
    const unavailable = { status: 'unavailable' };
    if (origin && !origins.has(origin)) return reply(unavailable, 403);
    if (origin) headers.set('Access-Control-Allow-Origin', origin);
    headers.set('Access-Control-Allow-Headers', 'authorization, x-client-info, apikey, content-type');
    headers.set('Access-Control-Allow-Methods', 'POST, OPTIONS');
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });
    if (request.method !== 'POST') return reply(unavailable, 405);

    const apiKey = env('PPP_AI_MARKING_OPENAI_API_KEY');
    const enabled = env('PPP_AI_MARKING_ENABLED');
    const configuredNotice = configuredPrivacyURL(env('PPP_AI_MARKING_PRIVACY_URL'));
    if (!apiKey || (enabled !== undefined && (enabled !== 'true' || !configuredNotice))) return reply(unavailable);

    const authorization = request.headers.get('Authorization');
    if (!authorization?.startsWith('Bearer ')) return reply(unavailable, 401);

    try {
      const url = env('SUPABASE_URL');
      const publicKey = configuredKey(env, 'SUPABASE_ANON_KEY', 'SUPABASE_PUBLISHABLE_KEYS');
      const serviceKey = configuredKey(env, 'SUPABASE_SERVICE_ROLE_KEY', 'SUPABASE_SECRET_KEYS');
      if (!url || !publicKey || !serviceKey) return reply(unavailable, 503);
      const auth = await fetcher(`${url}/auth/v1/user`, {
        headers: { authorization, apikey: publicKey }, signal: AbortSignal.timeout(4000),
      });
      if (!auth.ok) return reply(unavailable, auth.status === 401 || auth.status === 403 ? 401 : 503);
      const user = await auth.json();
      const sessionId = sessionIdFromVerifiedToken(authorization);
      const email = typeof user?.email === 'string' ? user.email.trim().toLowerCase() : '';
      if (!sessionId || !uuid.test(user?.id || '') || !email || !user.email_confirmed_at || user.is_anonymous) {
        return reply(unavailable, 403);
      }

      const serviceHeaders = new Headers({ apikey: serviceKey, 'Content-Type': 'application/json' });
      if (!serviceKey.startsWith('sb_secret_')) serviceHeaders.set('Authorization', `Bearer ${serviceKey}`);
      async function rpc<T>(name: string, parameters: Record<string, unknown>): Promise<T> {
        const response = await fetcher(`${url}/rest/v1/rpc/${name}`, {
          method: 'POST', headers: serviceHeaders, body: JSON.stringify(parameters), signal: AbortSignal.timeout(5000),
        });
        if (!response.ok) throw new Error('Database operation failed');
        return await response.json();
      }
      const identity = { p_user_id: user.id, p_session_id: sessionId, p_email: email };
      if (await rpc<boolean>('ai_marking_can_access', identity) !== true) return reply(unavailable, 403);
      let privacyUrl = configuredNotice;
      if (enabled === undefined) {
        if (await rpc<boolean>('ai_marking_tester_enabled', { p_user_id: user.id, p_email: email }) !== true) {
          return reply(unavailable);
        }
        privacyUrl = pilotNotice;
      }

      let input: Record<string, unknown>;
      try {
        const raw = await readBoundedJSON(request);
        if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return reply(unavailable, 400);
        input = raw as Record<string, unknown>;
      } catch (error) {
        return reply(unavailable, error instanceof RangeError ? 413 : 400);
      }
      const { action, questionId, partId = null, attemptId, revision } = input;
      if (action === 'catalogue') return reply({
        status: 'available', privacyUrl, qualifications: officialQualifications, routes: officialRoutes,
        questions: evidenceFixtures.map(({ questionId: id, requiresAnswerImage }) => ({ id, requiresAnswerImage })),
      });
      if (typeof questionId !== 'string' || !identifier.test(questionId) ||
          (partId !== null && (typeof partId !== 'string' || !identifier.test(partId))) ||
          (action !== 'capability' && action !== 'score')) return reply(unavailable, 400);
      const reviewed = resolveEvidence(questionId, null);
      const evidence = reviewed ? resolveEvidence(questionId, partId) : await resolveOfficialQuestion(questionId, partId, fetcher);
      if (!evidence) return reply(unavailable);
      if (action === 'capability') return reply({ status: 'available', privacyUrl });
      if (typeof attemptId !== 'string' || !identifier.test(attemptId) ||
          typeof revision !== 'string' || !identifier.test(revision)) return reply(unavailable, 400);

      const image = input.image === undefined ? null : answerImage(input.image);
      if (input.image !== undefined && !image) return reply({ status: 'abstained' }, 400);
      const answer = typeof input.answerText === 'string' ? input.answerText.trim() : '';
      const official = 'references' in evidence ? evidence : null;
      const battery = official?.questionId === batteryChargeQuestionId;
      const physicsCalculation = battery || official?.questionId === motorResistanceQuestionId;
      const earlierEnergy = battery ? checkedBatteryEnergy(input.prerequisite) : null;
      const answerLimit = official?.humanitiesRubric ? HUMANITIES_ANSWER_LIMIT : ANSWER_LIMIT;
      if (image ? Boolean(answer) : !answer || answer.length > answerLimit || evidence.requiresAnswerImage) {
        return reply({ status: 'abstained' });
      }

      const crypt = await cacheCrypto(apiKey);
      const rubricRevision = await crypt.key('points' in evidence
        ? [evidence.revision, evidence.question, evidence.rules, evidence.points, evidence.requiresAnswerImage]
        : [evidence]);

      const snapshot = [user.id, email, evidence.questionId, evidence.partId, rubricRevision, attemptId, revision, MODEL, official ? PROMPT_VERSION : '1'];
      // Version the new image-based scoring separately so cached typed marks can still be reused.
      const scoreKey = image ? [...snapshot, 'score-image-v2', image.dataUrl] : [...snapshot, 'score', answer, ''];
      if (physicsCalculation) scoreKey.push(physicsCalculationRevision, earlierEnergy);
      const effort = scoreReasoningEffort(evidence, Boolean(image));
      if (effort !== 'low') scoreKey.push(effort);
      const extendedBudget = isLongEssay(evidence);
      if (extendedBudget) scoreKey.push('output-limit', LONG_ESSAY_OUTPUT_TOKENS);
      let key = await crypt.key(scoreKey);
      const reserve = (scoreId: string) => rpc<Reservation>('ai_marking_reserve', {
        ...identity, p_key: scoreId, ...(extendedBudget ? { p_output_token_limit: LONG_ESSAY_OUTPUT_TOKENS } : {}),
      });
      let reservation = await reserve(key);
      if (reservation.status === 'cached' && typeof reservation.payload === 'string') {
        const cached = await crypt.decrypt<Result>(key, reservation.payload);
        if (cached.status === 'marked') return reply(cached);
        // Older versions retained abstentions. Use a separate stable key for
        // an explicit retry while continuing to reuse previously earned marks.
        key = await crypt.key([...scoreKey, 'retry-without-cached-abstention']);
        reservation = await reserve(key);
        if (reservation.status === 'cached' && typeof reservation.payload === 'string') {
          return reply(await crypt.decrypt<Result>(key, reservation.payload));
        }
      }
      if (['busy', 'quota', 'unavailable'].includes(reservation.status)) return reply({ status: reservation.status });
      if (reservation.status !== 'ready' || !reservation.claim || !uuid.test(reservation.claim)) return reply(unavailable, 503);

      const start = performance.now();
      const officialImages = official ? await loadOfficialImages(official, fetcher).catch(() => null) : undefined;
      // Unavailable evidence is an operational failure. Do not cache it as a
      // judgment about the answer or send a scoring request with an incomplete rubric.
      if (officialImages === null) console.warn(`ai-marking service: official evidence unavailable (${questionId})`);
      const localMark = physicsCalculation && !image && officialImages !== null
        ? reviewedPhysicsCalculation(questionId, answer, earlierEnergy)
        : null;
      const { result, usage } = officialImages === null || localMark
        ? { result: localMark, usage: { inputTokens: 0, outputTokens: 0 } }
        : await askLuna({ apiKey, evidence, answer, image: image?.dataUrl, fetcher, officialImages, earlierEnergy });
      const elapsedMs = Math.round(performance.now() - start);
      const recorded = await rpc<boolean>('ai_marking_complete', {
        p_user_id: user.id,
        p_key: key,
        p_claim: reservation.claim,
        p_payload: result ? await crypt.encrypt(key, result) : null,
        p_input_tokens: usage.inputTokens,
        p_output_tokens: usage.outputTokens,
        p_elapsed_ms: elapsedMs,
        p_outcome: result?.status || 'failed',
      });
      if (recorded !== true || !result) return reply({ status: 'failed' });
      return reply(result);
    } catch {
      return reply({ status: 'failed' }, 503);
    }
  };
}
