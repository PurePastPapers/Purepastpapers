import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';
import { PRIVACY_POLICY_VERSION } from '../js/config/privacy.config.js';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch {}
const copy = value => value == null ? value : structuredClone(value);
const sorted = value => Array.isArray(value) ? value.map(sorted) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, sorted(value[key])])) : value;

test('vendored SDK restores two sessions and safely syncs stale progress without a CDN', { skip: !chromium && 'Playwright is not installed', timeout: 60000 }, async () => {
  const { server, base } = await startTestServer();
  let browser;
  const unexpected = [], cdn = [], vendor = [];
  let row = null, inserts = 0, updates = 0, tokens = 0;
  const id = '11111111-1111-4111-8111-111111111111';
  const now = Math.floor(Date.now() / 1000);
  const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');
  const jwt = `${encode({ alg:'HS256', typ:'JWT' })}.${encode({ sub:id, aud:'authenticated', role:'authenticated', iat:now, exp:now + 3600 })}.synthetic`;
  const user = { id, aud:'authenticated', role:'authenticated', email:'synthetic@example.test',
    email_confirmed_at:'2026-01-01T00:00:00Z', created_at:'2026-01-01T00:00:00Z',
    app_metadata:{provider:'email',providers:['email']}, user_metadata:{display_name:'Synthetic'}, identities:[{provider:'email'}] };
  const session = { access_token:jwt, refresh_token:'synthetic-refresh', token_type:'bearer', expires_in:3600, expires_at:now + 3600, user };
  const headers = { 'access-control-allow-origin':'*', 'access-control-allow-headers':'*',
    'access-control-allow-methods':'GET,POST,PATCH,OPTIONS', 'content-type':'application/json' };
  const respond = (route, status, data) => route.fulfill({status, headers, body:JSON.stringify(data)});
  try {
    browser = await chromium.launch(process.env.PPP_CHROMIUM_EXECUTABLE
      ? { executablePath:process.env.PPP_CHROMIUM_EXECUTABLE, args:['--no-sandbox','--no-zygote','--disable-dev-shm-usage'] } : {});
    const contexts = await Promise.all([
      browser.newContext({viewport:{width:1280,height:800}}),
      browser.newContext({viewport:{width:390,height:844}, isMobile:true, hasTouch:true}),
    ]);
    for (const context of contexts) {
      await context.route('**/*', async route => {
        const request = route.request(), url = new URL(request.url()), method = request.method();
        if (url.origin === base) {
          if (url.pathname === '/__supabase_fixture') return route.fulfill({contentType:'text/html', body:'<!doctype html><title>Sync fixture</title>'});
          if (url.pathname.includes('/js/vendor/supabase/')) vendor.push(url.pathname);
          return route.continue();
        }
        if (/^(esm\.sh|unpkg\.com|cdn\.jsdelivr\.net)$/.test(url.hostname)) { cdn.push(url.href); return route.abort(); }
        if (url.hostname !== 'spjlnvjdstxdajcsljvq.supabase.co') { unexpected.push(`${method} ${url.origin}${url.pathname}`); return route.abort(); }
        if (method === 'OPTIONS') return route.fulfill({status:204, headers});
        if (url.pathname === '/auth/v1/token' && method === 'POST') { tokens++; return respond(route, 200, session); }
        if (url.pathname === '/auth/v1/user' && method === 'GET') return respond(route, 200, user);
        // The account already agreed to the current privacy policy; repeat agreements are ignored.
        if (url.pathname === '/rest/v1/privacy_acceptances') return respond(route, method === 'GET' ? 200 : 201, method === 'GET' ? [{policy_version:PRIVACY_POLICY_VERSION}] : []);
        if (url.pathname === '/rest/v1/user_progress') {
          if (method === 'GET') return respond(route, 200, row ? [copy(row)] : []);
          if (method === 'POST') {
            if (row) return respond(route, 409, {code:'23505', message:'duplicate key'});
            row = sorted(request.postDataJSON()); inserts++; return respond(route, 201, [{user_id:id}]);
          }
          if (method === 'PATCH') {
            const expected = url.searchParams.get('updated_at');
            if (!row || expected !== `eq.${row.updated_at}`) return respond(route, 200, []);
            row = sorted({...row, ...request.postDataJSON()}); updates++;
            return respond(route, 200, [{user_id:id}]);
          }
        }
        // Never allow an unrecognised Supabase request to reach a live service.
        unexpected.push(`${method} ${url.pathname}`); return route.abort();
      });
    }
    const [desktop, mobile] = await Promise.all(contexts.map(context => context.newPage()));
    const load = async page => {
      await page.goto(`${base}/__supabase_fixture`);
      return page.evaluate(async () => { window.ppp = await import('/js/data/api.js'); return (await window.ppp.init())?.user_id ?? null; });
    };
    assert.deepEqual(await Promise.all([load(desktop), load(mobile)]), [null, null]);
    for (const page of [desktop, mobile]) {
      await page.evaluate(() => window.ppp.signIn({email:'synthetic@example.test', password:'synthetic-password'}));
    }
    assert.deepEqual(await Promise.all([load(desktop), load(mobile)]), [id, id], 'SDK sessions restore after reload');
    const q1 = {question_id:'q1',subject_id:'s',marks:5,source_type:'real_past_paper',difficulty:'easy'};
    const q2 = {...q1, question_id:'q2'};
    const first = await desktop.evaluate(q => window.ppp.saveQuestionMark(q, 2, {reattempt:true}), q1);
    const second = await mobile.evaluate(q => window.ppp.saveQuestionMark(q, 0, {reattempt:true, markedBy:'ai-suggested'}), q2);
    for (const page of [desktop, mobile]) {
      assert.equal(await load(page), id);
      assert.deepEqual((await page.evaluate(() => window.ppp.getProgress().question_attempts.map(a => a.attempt_id))).sort(), [first.attempt_id,second.attempt_id].sort());
    }
    const accepted = await desktop.evaluate(attemptId => window.ppp.getProgress().question_attempts.find(a => a.attempt_id === attemptId), second.attempt_id);
    assert.equal(accepted.marks_awarded, 0, 'the accepted zero syncs to the other browser');
    assert.equal(accepted.marked_by, 'ai-suggested');
    await desktop.evaluate(attempt => window.ppp.removeAttempt(attempt), first.attempt_id);
    await mobile.evaluate(attempt => window.ppp.changeQuestionMark(attempt, 4), second.attempt_id);
    for (const page of [desktop, mobile]) {
      assert.equal(await load(page), id);
      const attempts = await page.evaluate(() => window.ppp.getProgress().question_attempts);
      assert.equal(attempts.length, 1); assert.equal(attempts[0].attempt_id, second.attempt_id); assert.equal(attempts[0].marks_awarded, 4); assert.equal(attempts[0].marked_by, 'self');
    }
    assert.ok(tokens >= 2); assert.equal(inserts, 1); assert.ok(updates >= 3);
    assert.ok(vendor.some(path => path.endsWith('/supabase-js-2.119.2.mjs')), 'the real vendored SDK was requested');
    assert.deepEqual(cdn, []); assert.deepEqual(unexpected, []);
  } finally {
    await browser?.close(); server.kill();
  }
});
