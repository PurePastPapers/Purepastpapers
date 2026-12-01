async function readPublishedJson(url: string, fetcher: typeof fetch, limit: number) {
  const response = await fetcher(url, { redirect: 'error', signal: AbortSignal.timeout(6500) });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error('Could not load official evidence');
  const reader = response.body?.getReader();
  if (!reader) throw new Error('Missing official evidence');
  const decoder = new TextDecoder('utf-8', { fatal: true });
  const chunks = [];
  let size = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    size += value.byteLength;
    if (size > limit) {
      await reader.cancel();
      throw new Error('Official evidence exceeds size limit');
    }
    chunks.push(decoder.decode(value, { stream: true }));
  }
  chunks.push(decoder.decode());
  return { value: JSON.parse(chunks.join('')) as unknown, bytes: size };
}

// A warm isolate holds only public evidence. Bound retained payload bytes, the
// number of retained documents, and the number of shared in-flight promises.
const cacheBytes = 12_000_000;
const cacheEntries = 8;
const cacheTtlMs = 30_000;
const caches = new WeakMap<typeof fetch, ReturnType<typeof createPublishedJsonCache>>();

export function createPublishedJsonCache(
  fetcher: typeof fetch,
  { maxBytes = cacheBytes, maxEntries = cacheEntries, ttlMs = cacheTtlMs } = {},
) {
  const entries = new Map<string, { value: unknown; bytes: number; expiresAt: number }>();
  const pending = new Map<string, Promise<unknown>>();
  let cachedBytes = 0;

  function evict(key: string) {
    const entry = entries.get(key);
    if (!entry) return;
    entries.delete(key);
    cachedBytes -= entry.bytes;
  }

  return async function get(url: string, limit: number) {
    const key = `${limit}:${url}`;
    const now = Date.now();
    for (const [entryKey, entry] of entries) {
      if (entry.expiresAt <= now) evict(entryKey);
    }
    const existing = entries.get(key);
    if (existing) {
      entries.delete(key);
      entries.set(key, existing);
      return existing.value;
    }
    const inFlight = pending.get(key);
    if (inFlight) return await inFlight;

    async function load() {
      const response = await readPublishedJson(url, fetcher, limit);
      if (!response || response.value === null) return null;
      const { value, bytes } = response;
      if (bytes <= maxBytes) {
        while (entries.size >= maxEntries || cachedBytes + bytes > maxBytes) {
          const oldest = entries.keys().next().value;
          if (oldest === undefined) break;
          evict(oldest);
        }
        entries.set(key, { value, bytes, expiresAt: Date.now() + ttlMs });
        cachedBytes += bytes;
      }
      return value;
    }

    // Fetch additional distinct papers normally when the in-flight map is full.
    if (pending.size >= maxEntries) return (await readPublishedJson(url, fetcher, limit))?.value ?? null;
    const loading = load();
    pending.set(key, loading);
    try {
      return await loading;
    } finally {
      pending.delete(key);
    }
  };
}

export function publishedJson(url: string, fetcher: typeof fetch, limit: number) {
  let get = caches.get(fetcher);
  if (!get) {
    get = createPublishedJsonCache(fetcher);
    caches.set(fetcher, get);
  }
  return get(url, limit);
}
