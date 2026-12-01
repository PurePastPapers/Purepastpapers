import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createPublishedJsonCache } from '../supabase/functions/ai-marking/official-cache.ts';

test('simultaneous official evidence reads share a fetch and warm reads reuse it', async () => {
  let calls = 0;
  const get = createPublishedJsonCache(async () => {
    calls++;
    return Response.json({ questions: [] });
  });
  const url = 'https://purepastpapers.com/data/pack.json';
  assert.deepEqual(await Promise.all([get(url, 100), get(url, 100)]), [{ questions: [] }, { questions: [] }]);
  assert.deepEqual(await get(url, 100), { questions: [] });
  assert.equal(calls, 1);
});

test('the least recently used official evidence is evicted at the byte limit', async () => {
  const calls = [];
  const get = createPublishedJsonCache(async url => {
    calls.push(url);
    return new Response('"abc"');
  }, { maxBytes: 10 });
  await get('a', 20);
  await get('b', 20);
  await get('a', 20);
  await get('c', 20);
  await get('a', 20);
  await get('b', 20);
  assert.deepEqual(calls, ['a', 'b', 'c', 'b']);
});

test('official evidence misses and failures are never retained', async () => {
  const responses = [
    new Response(null, { status: 404 }),
    new Response(null, { status: 503 }),
    Response.json({ assets: {} }),
  ];
  const get = createPublishedJsonCache(async () => responses.shift());
  assert.equal(await get('missing', 100), null);
  await assert.rejects(() => get('missing', 100), /Could not load official evidence/);
  assert.deepEqual(await get('missing', 100), { assets: {} });
  assert.deepEqual(await get('missing', 100), { assets: {} });
  assert.equal(responses.length, 0);
});

test('expired and individually oversized documents are fetched again', async () => {
  let calls = 0;
  const fetcher = async () => {
    calls++;
    return Response.json('abc');
  };
  const expired = createPublishedJsonCache(fetcher, { ttlMs: 0 });
  await expired('a', 10);
  await expired('a', 10);
  const oversized = createPublishedJsonCache(fetcher, { maxBytes: 4 });
  await oversized('b', 10);
  await oversized('b', 10);
  assert.equal(calls, 4);
});
