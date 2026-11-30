import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const sourceUrl = new URL('../js/data/adapters/supabase-adapter.js', import.meta.url);
async function adapter(name, client) {
  let source = await readFile(sourceUrl, 'utf8');
  source = source.replace(/(from\s+['"])(\.[^'"]+)(['"])/g, (_, a, path, b) => a + new URL(path, sourceUrl).href + b);
  const start = source.indexOf('export async function getClient() {');
  const end = source.indexOf('\nfunction publicUser(', start);
  assert.ok(start >= 0 && end > start);
  globalThis.__casClients ??= {};
  globalThis.__casClients[name] = client;
  source = source.slice(0, start) + `export async function getClient() { return globalThis.__casClients[${JSON.stringify(name)}]; }\n` + source.slice(end);
  return (await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}#${name}`)).supabaseAdapter;
}
function server(initial) {
  let row = initial && structuredClone(initial), waiting = [], barrierCount = 0, writes = 0, conflicts = 0;
  const api = {
    get row() { return structuredClone(row); }, get writes() { return writes; }, get conflicts() { return conflicts; },
    barrier(count) { barrierCount = count; },
    client(session) {
      return {
        auth: { getSession: async () => ({ data: { session: { user: { id: session.owner } } }, error: null }) },
        from(table) {
          assert.equal(table, 'user_progress');
          const filter = {};
          let action, changes;
          return {
            eq(key, value) { filter[key] = value; return this; },
            select() {
              if (!action) return this;
              writes++;
              if (action === 'insert') {
                if (row) { conflicts++; return Promise.resolve({ data:null, error:{ code:'23505' } }); }
                row = structuredClone(changes); return Promise.resolve({ data:[{user_id:changes.user_id}], error:null });
              }
              if (!row || row.updated_at !== filter.updated_at || row.user_id !== filter.user_id) {
                conflicts++; return Promise.resolve({ data:[], error:null });
              }
              row = { ...row, ...structuredClone(changes) }; return Promise.resolve({ data:[{user_id:row.user_id}], error:null });
            },
            update(value) { action = 'update'; changes = value; return this; },
            insert(value) { action = 'insert'; changes = value; return this; },
            async maybeSingle() {
              const snapshot = structuredClone(row);
              if (session.switchOnRead) session.owner = session.switchOnRead;
              if (barrierCount) {
                await new Promise(resolve => {
                  waiting.push(resolve);
                  if (waiting.length === barrierCount) { const ready = waiting; waiting = []; barrierCount = 0; ready.forEach(done => done()); }
                });
              }
              return { data:snapshot, error:null };
            },
          };
        },
      };
    },
  };
  return api;
}
const append = value => remote => ({ entries: [...(remote?.entries || []), value] });

test('two independent adapters retry an initial insert collision', async () => {
  const db = server(null); db.barrier(2);
  const a = await adapter('insertA', db.client({owner:'u'}));
  const b = await adapter('insertB', db.client({owner:'u'}));
  await Promise.all([a.updateProgress('u', append('a')), b.updateProgress('u', append('b'))]);
  assert.equal(db.conflicts, 1);
  assert.deepEqual(db.row.progress.entries.sort(), ['a', 'b']);
});

test('two independent adapters retry a stale update and merge both changes', async () => {
  const db = server({user_id:'u', progress:{entries:['old']}, updated_at:'2026-01-01T00:00:00.000Z'}); db.barrier(2);
  const a = await adapter('updateA', db.client({owner:'u'}));
  const b = await adapter('updateB', db.client({owner:'u'}));
  await Promise.all([a.updateProgress('u', append('a')), b.updateProgress('u', append('b'))]);
  assert.equal(db.conflicts, 1);
  assert.deepEqual(db.row.progress.entries.sort(), ['a', 'b', 'old']);
});

test('an account switch while the row is read prevents the write', async () => {
  const db = server(null);
  const a = await adapter('switched', db.client({owner:'u', switchOnRead:'other'}));
  await assert.rejects(a.updateProgress('u', append('a')), /signed-in account/);
  assert.equal(db.writes, 0); assert.equal(db.row, null);
});
