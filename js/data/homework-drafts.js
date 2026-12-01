// The draft store is local to this browser. Both parts of the key are required
// so logging into a different account on a shared device opens a different draft.
const databaseName = 'ppp-homework-drafts';
let opening;

function database() {
  if (!opening) opening = new Promise((resolve, reject) => {
    const request = indexedDB.open(databaseName, 1);
    request.onupgradeneeded = () => {
      request.result.createObjectStore('drafts');
    };
    request.onsuccess = () => {
      request.result.onversionchange = () => {
        request.result.close();
        opening = undefined;
      };
      resolve(request.result);
    };
    request.onerror = () => { opening = undefined; reject(request.error); };
  });
  return opening;
}

async function transaction(mode, action) {
  const db = await database();
  return new Promise((resolve, reject) => {
    const tx = db.transaction('drafts', mode);
    const request = action(tx.objectStore('drafts'));
    tx.oncomplete = () => resolve(request.result);
    tx.onabort = () => reject(tx.error || new Error('Draft storage is unavailable.'));
  });
}

export const load = (owner, id) => transaction('readonly', store => store.get([owner, id]));
export const save = (owner, id, value) => transaction('readwrite', store => store.put(value, [owner, id]));
export const clear = (owner, id) => transaction('readwrite', store => store.delete([owner, id]));
export const clearOwner = owner => transaction('readwrite', store => store.delete(IDBKeyRange.bound([owner], [owner, []])));
