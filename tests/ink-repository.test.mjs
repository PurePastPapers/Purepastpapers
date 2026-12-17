import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { startTestServer } from './helpers/server.mjs';

let browserType;
const engine = process.env.PPP_INK_BROWSER || 'chromium';
try { browserType = createRequire(import.meta.url)('playwright')[engine]; } catch {}

async function withInkBrowser(run, contextOptions = {}) {
  const { server, base } = await startTestServer();
  let browser;
  try {
    browser = await browserType.launch(engine === 'chromium' && process.env.PPP_CHROMIUM_EXECUTABLE ? {
      executablePath: process.env.PPP_CHROMIUM_EXECUTABLE,
      args: ['--no-sandbox', '--no-zygote', '--disable-dev-shm-usage'],
    } : {});
    const context = await browser.newContext(contextOptions);
    await context.route(`${base}/fixture`, route => route.fulfill({
      contentType: 'text/html', body: '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Handwriting fixture</title><link rel="stylesheet" href="/css/ink-editor.css">',
    }));
    const first = await context.newPage();
    const second = await context.newPage();
    await Promise.all([first.goto(`${base}/fixture`), second.goto(`${base}/fixture`)]);
    await run(first, second);
  } finally {
    await browser?.close();
    server.kill();
  }
}

const browserOptions = { skip: !browserType && 'Playwright is not installed' };

test('resuming current handwriting updates it and a stale tab keeps a separate version', browserOptions, async () => {
  await withInkBrowser(async (first, second) => {
    const section = id => ({ id, width: 1000, height: 360, strokes: [] });
    const input = {
      schemaVersion: 1, ownerId: 'student-a', responseId: 'response', partId: 'part',
      revision: 1, status: 'draft', sections: [section('first')],
    };
    const write = (page, record) => page.evaluate(async value => {
      const { createInkRepository } = await import('/js/data/ink.js');
      return createInkRepository('student-a').save(value);
    }, record);
    const original = await write(first, input);
    const resumed = await second.evaluate(async () => {
      const { createInkRepository } = await import('/js/data/ink.js');
      return (await createInkRepository('student-a').listByResponse('response'))[0];
    });
    const edited = await write(second, { ...resumed, sections: [...resumed.sections, section('second')] });
    assert.equal(edited.conflict, undefined);
    assert.equal(edited.revision, original.revision + 1);
    const stale = await write(first, { ...original, sections: [section('other-tab')] });
    assert.equal(stale.conflict, true);

    const { current, all, otherOwner } = await first.evaluate(async () => {
      const { createInkRepository } = await import('/js/data/ink.js');
      const student = createInkRepository('student-a');
      return {
        current: await student.load('response', 'part'),
        all: await student.listByResponse('response'),
        otherOwner: await createInkRepository('student-b').load('response', 'part'),
      };
    });
    assert.deepEqual(current.sections.map(item => item.id), ['first', 'second']);
    assert.equal(all.filter(item => item.conflict).length, 1);
    assert.equal(otherOwner, null);
  });
});

test('cloud refresh preserves queued ink and keeps divergent versions available for selection', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkRepository, loadSyncedInk, resolveInkConflict, syncInkOutbox } = await import('/js/data/ink.js');
      const owner = 'student-a';
      const repository = createInkRepository(owner);
      const section = id => ({ id, width: 1000, height: 360, strokes: [] });
      let remote = {
        schemaVersion: 1, ownerId: owner, responseId: 'response', partId: 'part',
        revision: 1, cloudRevision: 1, status: 'draft', sections: [section('remote')],
      };
      const adapter = {
        loadInkResponses: async () => [remote],
        saveInkResponse: async (userId, record, revision) => {
          if (userId !== owner || revision !== remote.revision) throw new Error('Unexpected cloud save');
          remote = { ...record, cloudRevision: record.revision };
          return { status: 'saved', revision: record.revision };
        },
      };
      const load = () => loadSyncedInk(owner, 'response', 'part', adapter);
      const first = await load();
      const edited = await repository.save({ ...first.record, sections: [section('local')] });
      const pending = await load();
      const queued = await repository.listOutbox();
      remote = { ...remote, revision: 2, cloudRevision: 2, sections: [section('other-device')] };
      const diverged = await load();
      const chosen = await resolveInkConflict(owner, 'response', 'part', diverged.conflicts[0], { useConflict: true }, adapter);
      const final = await load();
      const saved = await repository.save({ ...final.record, status: 'saved' });
      const interrupted = await syncInkOutbox(owner, {
        saveInkResponse: async (...args) => {
          await adapter.saveInkResponse(...args);
          throw new Error('Lost response after saving');
        },
      });
      const retried = await load();
      return { first, edited, pending, queued, diverged, chosen, final, saved, interrupted, retried, outbox: await repository.listOutbox() };
    });
    assert.equal(result.first.record.sections[0].id, 'remote');
    assert.equal(result.pending.record.revision, result.edited.revision);
    assert.equal(result.pending.record.sections[0].id, 'local');
    assert.equal(result.queued.length, 1);
    assert.equal(result.diverged.record.sections[0].id, 'other-device');
    assert.deepEqual(result.diverged.conflicts.map(record => record.sections[0].id), ['local']);
    assert.equal(result.chosen.record.sections[0].id, 'local');
    assert.equal(result.final.record.cloudRevision, 3);
    assert.equal(result.final.conflicts.length, 0);
    assert.equal(result.saved.status, 'saved');
    assert.equal(result.interrupted.failed, 1);
    assert.equal(result.retried.record.cloudRevision, 4);
    assert.equal(result.retried.record.status, 'saved');
    assert.equal(result.outbox.length, 0);
  });
});

test('an upload that lands after the page gave up waiting does not turn later saves into conflicts', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkRepository, loadSyncedInk, syncInkOutbox } = await import('/js/data/ink.js');
      const owner = 'student-b';
      const repository = createInkRepository(owner);
      const section = id => ({ id, width: 1000, height: 360, strokes: [] });
      let remote = null;
      const deleted = [];
      const adapter = {
        loadInkResponses: async () => (remote ? [remote] : []),
        loadInkHead: async () => remote && { revision: remote.revision, deviceId: remote.deviceId, updatedAt: remote.updatedAt },
        deleteInkConflict: async (userId, id) => { deleted.push(id); return true; },
        saveInkResponse: async (userId, record, expected) => {
          if ((expected ?? 0) !== (remote?.revision ?? 0)) return { status: 'conflict', conflict_id: 'c' + record.revision };
          remote = { ...record };
          return { status: 'saved', revision: record.revision };
        },
      };
      const base = { schemaVersion: 1, ownerId: owner, responseId: 'response', partId: 'part', revision: 1, status: 'saved' };
      await repository.save({ ...base, sections: [section('first page')] });
      // The cloud keeps the upload, but the reply never arrives (the old 8 second limit).
      const lost = await syncInkOutbox(owner, { saveInkResponse: async (...args) => { await adapter.saveInkResponse(...args); throw new Error('timed out'); } });
      const local = await repository.load('response', 'part');
      await repository.save({ ...local, sections: [section('second page')] });
      const retried = await syncInkOutbox(owner, adapter);
      const reopened = await loadSyncedInk(owner, 'response', 'part', adapter);
      return { lost, retried, deleted, remote: remote.sections[0].id, reopened: reopened.record.sections[0].id, conflicts: reopened.conflicts.length, outbox: (await repository.listOutbox()).length };
    });
    assert.equal(result.lost.failed, 1);
    assert.deepEqual({ synced: result.retried.synced, conflicts: result.retried.conflicts }, { synced: 1, conflicts: 0 });
    assert.equal(result.deleted.length, 1);
    assert.equal(result.remote, 'second page');
    assert.equal(result.reopened, 'second page');
    assert.equal(result.conflicts, 0);
    assert.equal(result.outbox, 0);
  });
});

test('reopening never swaps newer writing on this device for an older cloud copy', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkRepository, loadSyncedInk, INK_DEVICE_ID } = await import('/js/data/ink.js');
      const owner = 'student-c';
      const repository = createInkRepository(owner);
      const section = id => ({ id, width: 1000, height: 360, strokes: [] });
      const base = { schemaVersion: 1, ownerId: owner, responseId: 'response', partId: 'part', status: 'saved' };
      // Local copy knows cloud revision 1; nothing queued (the upload was dropped as a conflict).
      const saved = await repository.save({ ...base, revision: 1, cloudRevision: 1, sections: [section('newer here')] });
      const outbox = await repository.listOutbox();
      for (const entry of outbox) await repository.acknowledge(entry.key);
      const olderCloud = (deviceId) => ({ ...base, revision: 2, cloudRevision: 2, deviceId, updatedAt: '2020-01-01T00:00:00.000Z', sections: [section('older cloud')] });
      const own = await loadSyncedInk(owner, 'response', 'part', { loadInkResponses: async () => [olderCloud(INK_DEVICE_ID)] });
      const ownOutbox = (await repository.listOutbox()).length;
      const other = await loadSyncedInk(owner, 'response', 'part', { loadInkResponses: async () => [{ ...olderCloud('another-device'), revision: 3, cloudRevision: 3 }] });
      return { saved: saved.sections[0].id, own: own.record.sections[0].id, ownOutbox, other: other.record.sections[0].id, kept: other.conflicts.map(record => record.sections[0].id) };
    });
    assert.equal(result.own, 'newer here');
    assert.equal(result.ownOutbox, 1);
    assert.equal(result.other, 'older cloud');
    assert.deepEqual(result.kept, ['newer here']);
  });
});

test('Add writing space keeps the answer, and Clear answer needs a second tap', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const host = document.createElement('div');
      host.style.width = '600px';
      document.body.append(host);
      const editor = createInkEditor(host, {});
      const canvas = host.querySelector('.ink-editor__canvas');
      canvas.setPointerCapture = () => {};
      const bounds = canvas.getBoundingClientRect();
      for (const [type, offset] of [['pointerdown', 0], ['pointermove', 20], ['pointermove', 45], ['pointerup', 60]]) {
        canvas.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 1, pointerType: 'pen', button: 0, buttons: type === 'pointerup' ? 0 : 1, pressure: 0.5, clientX: bounds.left + 30 + offset, clientY: bounds.top + 30 + offset / 3 }));
      }
      const strokes = () => editor.getValue().sections.reduce((total, section) => total + section.strokes.length, 0);
      const written = strokes();
      host.querySelector('.ink-editor__add-space').click();
      const afterSpace = strokes();
      const height = editor.getValue().sections[0].height;
      const clear = [...host.querySelectorAll('button')].find(button => button.textContent === 'Clear answer');
      clear.click();
      const afterOneTap = strokes();
      const label = clear.textContent;
      clear.click();
      return { written, afterSpace, height, afterOneTap, label, afterTwoTaps: strokes() };
    });
    assert.deepEqual(result, { written: 1, afterSpace: 1, height: 1260, afterOneTap: 1, label: 'Tap again to clear', afterTwoTaps: 0 });
  });
});

test('only the active Pencil pointer can finish a stroke', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const host = document.createElement('div');
      host.style.width = '600px';
      document.body.append(host);
      const changes = [];
      const editor = createInkEditor(host, { onChange: record => changes.push(record) });
      const canvas = host.querySelector('.ink-editor__canvas');
      const bounds = canvas.getBoundingClientRect();
      const captured = new Set();
      canvas.setPointerCapture = id => captured.add(id);
      canvas.hasPointerCapture = id => captured.has(id);
      canvas.releasePointerCapture = id => captured.delete(id);
      const pointer = (type, pointerType, pointerId, offset = 0) => canvas.dispatchEvent(new PointerEvent(type, {
        pointerId, pointerType, button: 0, buttons: type === 'pointerup' ? 0 : 1,
        clientX: bounds.left + 30 + offset, clientY: bounds.top + 20, pressure: 0.7,
      }));
      pointer('pointerdown', 'pen', 1);
      pointer('pointerdown', 'touch', 2);
      pointer('pointerup', 'touch', 2);
      pointer('pointermove', 'pen', 1, 30);
      const beforePenUp = changes.length;
      pointer('pointerup', 'pen', 1, 30);
      pointer('pointerdown', 'pen', 3, 40);
      pointer('lostpointercapture', 'pen', 3, 40);
      const value = editor.getValue();
      const add = host.querySelector('.ink-editor__add-space');
      const belowCanvas = add.getBoundingClientRect().top >= bounds.bottom;
      add.click();
      const expanded = host.querySelector('.ink-editor__canvas').getBoundingClientRect();
      const legacyValue = createInkEditor(document.createElement('div'), {
        value: { ...value, sections: [{ ...value.sections[0], height: 360 }] },
      }).getValue();
      return {
        beforePenUp, changes, value, belowCanvas, touchAction: getComputedStyle(host.querySelector('.ink-editor__canvas')).touchAction,
        ratio: bounds.width / bounds.height, expandedHeightFactor: expanded.height / bounds.height,
        expandedValue: editor.getValue(), canvasCount: host.querySelectorAll('canvas:not(.ink-editor__live)').length, legacyValue,
      };
    });
    assert.equal(result.beforePenUp, 0);
    assert.equal(result.changes.length, 2);
    assert.equal(result.value.sections[0].strokes.length, 1);
    assert.equal(result.value.sections[0].strokes[0].points.length, 2);
    assert.equal(result.touchAction, 'none');
    assert.ok(Math.abs(result.ratio - 1000 / 900) < 0.01);
    assert.equal(result.belowCanvas, true);
    assert.equal(result.canvasCount, 1);
    assert.ok(Math.abs(result.expandedHeightFactor - 1.4) < 0.01);
    assert.deepEqual(result.expandedValue.sections[0], { ...result.value.sections[0], height: 1260 });
    assert.deepEqual(result.legacyValue.sections[0], result.value.sections[0]);
  });
});

test('the Pencil keeps a vertical first stroke when the answer switches from text to ink', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor, transferPencilStroke } = await import('/js/ui/ink-editor.js');
      const host = document.createElement('div');
      host.style.width = '500px';
      const input = document.createElement('textarea');
      const surface = document.createElement('div');
      host.append(input, surface);
      document.body.append(host);
      let transfer;
      input.addEventListener('pointerdown', event => { transfer = transferPencilStroke(event, host); });
      const send = (target, type, y, pointerId = 7) => target.dispatchEvent(new PointerEvent(type, {
        bubbles: true, cancelable: true, pointerType: 'pen', pointerId, button: 0, clientX: 50, clientY: y,
      }));
      const typingCancelled = !send(input, 'pointerdown', 40);
      input.hidden = true;
      send(host, 'pointermove', 70);
      const saved = [];
      const editor = createInkEditor(surface, { controlsBelow: true, onChange: record => saved.push(record) });
      transfer.attach(editor);
      send(host, 'pointerup', 70, 8);
      send(host, 'pointermove', 100);
      send(host, 'pointerup', 100);
      const canvas = surface.querySelector('.ink-editor__canvas');
      const [stroke] = saved[0].sections[0].strokes;
      return { typingCancelled, saves: saved.length, points: stroke.points, touchAction: getComputedStyle(canvas).touchAction };
    });
    assert.equal(result.typingCancelled, true);
    assert.equal(result.touchAction, 'none');
    assert.equal(result.saves, 1);
    // A straight line keeps just its two ends once the stroke is simplified.
    assert.equal(result.points.length, 2);
    assert.ok(result.points[0].y < result.points[1].y);
    assert.ok(result.points[1].y - result.points[0].y > 50);
  });
});

test('each Pencil contact blocks native panning on the canvas and leaves surrounding touch gestures alone', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const host = document.createElement('div');
      document.body.append(host);
      const editor = createInkEditor(host);
      const canvas = host.querySelector('.ink-editor__canvas');
      const bounds = canvas.getBoundingClientRect();
      const blocked = (target, type) => !target.dispatchEvent(new Event(type, { bubbles: true, cancelable: true }));
      const gestures = [];
      for (const [index, direction] of [1, -1, 1, -1].entries()) {
        const startY = bounds.top + 100;
        const pen = (type, y) => canvas.dispatchEvent(new PointerEvent(type, {
          bubbles: true, cancelable: true, pointerType: 'pen', pointerId: index + 1, button: 0,
          clientX: bounds.left + 35 + index * 15, clientY: y,
        }));
        pen('pointerdown', startY);
        gestures.push(blocked(canvas, 'touchstart'), blocked(canvas, 'touchmove'));
        pen('pointermove', startY + 50 * direction);
        pen('pointerup', startY + 50 * direction);
      }
      const strokeDirections = editor.getValue().sections[0].strokes.map(({ points }) => Math.sign(points.at(-1).y - points[0].y));
      return { gestures, strokeDirections, outside: blocked(host, 'touchmove'), touchAction: canvas.style.touchAction };
    });
    assert.deepEqual(result.gestures, Array(8).fill(true));
    assert.deepEqual(result.strokeDirections, [1, -1, 1, -1]);
    assert.equal(result.outside, false);
    assert.equal(result.touchAction, 'none');
  });
});


test('an interrupted Pencil stroke survives reopening and tall answers retain high-density ink', browserOptions, async () => {
  await withInkBrowser(async (first, second) => {
    const saved = await first.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const { createInkRepository } = await import('/js/data/ink.js');
      const host = document.body.appendChild(document.createElement('div'));
      host.style.width = '800px';
      let value;
      const editor = createInkEditor(host, { onChange: changed => { value = changed; } });
      const thickness = host.querySelector('[aria-label="Pen size"]');
      thickness.value = '7';
      thickness.dispatchEvent(new Event('input'));
      for (let index = 0; index < 4; index += 1) host.querySelector('.ink-editor__add-space').click();
      const surface = host.querySelector('.ink-editor__canvas');
      const bounds = surface.getBoundingClientRect();
      const send = (type, x, y) => surface.dispatchEvent(new PointerEvent(type, {
        pointerId: 1, pointerType: 'pen', button: 0,
        clientX: bounds.left + x, clientY: bounds.top + y, pressure: 0.52,
      }));
      send('pointerdown', 45, 25);
      send('pointermove', 65, 50);
      send('pointermove', 80, 60);
      send('pointercancel', 80, 60);
      const repository = createInkRepository('pencil-qa');
      await repository.save({ ...value, responseId: 'r', partId: 'q', status: 'saved' });
      const tiles = [...surface.querySelectorAll('canvas')];
      editor.destroy();
      return { tiles: tiles.length, pixelWidth: tiles[0].width, cssWidth: bounds.width };
    });
    assert.ok(saved.tiles > 1);
    assert.equal(saved.pixelWidth, saved.cssWidth * 3);
    const reopened = await second.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const { createInkRepository } = await import('/js/data/ink.js');
      const host = document.body.appendChild(document.createElement('div'));
      const record = await createInkRepository('pencil-qa').load('r', 'q');
      const editor = createInkEditor(host, { value: record });
      const newQuestion = document.body.appendChild(document.createElement('div'));
      createInkEditor(newQuestion);
      return {
        thickness: newQuestion.querySelector('[aria-label="Pen size"]').value,
        stroke: editor.getValue().sections[0].strokes[0],
      };
    });
    assert.equal(reopened.thickness, '7');
    assert.equal(reopened.stroke.width, 7);
    assert.equal(reopened.stroke.points.length, 3);
  }, { deviceScaleFactor: 3, hasTouch: true, viewport: { width: 1024, height: 768 } });
});

test("a stylus's eraser end rubs out while the pen tool is picked, then the tip writes again", browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const host = document.createElement('div');
      host.style.width = '600px';
      document.body.append(host);
      const editor = createInkEditor(host, {});
      const canvas = host.querySelector('.ink-editor__canvas');
      canvas.setPointerCapture = () => {};
      canvas.hasPointerCapture = () => false;
      canvas.releasePointerCapture = () => {};
      const bounds = canvas.getBoundingClientRect();
      const stroke = (pointerId, button, buttons, moveButtons = buttons) => {
        for (const [type, offset] of [['pointerdown', 0], ['pointermove', 40], ['pointerup', 40]]) {
          canvas.dispatchEvent(new PointerEvent(type, {
            bubbles: true, cancelable: true, pointerId, pointerType: 'pen', pressure: 0.6,
            button: type === 'pointermove' ? -1 : button, buttons: type === 'pointerup' ? 0 : type === 'pointermove' ? moveButtons : buttons,
            clientX: bounds.left + 30 + offset, clientY: bounds.top + 30,
          }));
        }
      };
      stroke(1, 5, 32); // eraser end (Surface, Wacom)
      stroke(2, 0, 33); // tip with the eraser barrel button held
      stroke(3, 0, 1); // plain tip
      stroke(5, 2, 2); // side (barrel) button held as the pen touches, which Windows calls right-click
      stroke(6, 0, 1, 32); // eraser only reported once the pen moves (Wacom in some browsers)
      stroke(6, 0, 1); // the same pen's tip afterwards writes again
      const menu = new MouseEvent('contextmenu', { bubbles: true, cancelable: true });
      const menuBlocked = !canvas.dispatchEvent(menu);
      const hover = new PointerEvent('pointermove', { pointerId: 4, pointerType: 'pen', button: -1, buttons: 32, clientX: bounds.left + 50, clientY: bounds.top + 50 });
      canvas.dispatchEvent(hover);
      const cursor = document.querySelector('.ink-editor__cursor')?.dataset.tool;
      return { tools: editor.getValue().sections[0].strokes.map(s => s.tool), cursor, menuBlocked, mode: host.querySelector('.ink-editor').dataset.tool };
    });
    assert.deepEqual(result.tools, ['eraser', 'eraser', 'pen', 'eraser', 'eraser', 'pen']);
    assert.equal(result.menuBlocked, true);
    assert.equal(result.cursor, 'eraser');
    assert.equal(result.mode, 'pen');
  });
});


const ipadProfiles = [
  ['Chrome', 'CriOS/133.0.6943.33'],
  ['Safari', 'Version/18.3'],
];
for (const [name, browser] of ipadProfiles) {
  test(`an active Pencil stroke follows the writing surface through layout changes (iPad ${name} profile)`, browserOptions, async () => {
    await withInkBrowser(async (page) => {
      const result = await page.evaluate(async () => {
        const { createInkEditor } = await import('/js/ui/ink-editor.js');
        const host = document.body.appendChild(document.createElement('div'));
        host.style.width = '600px';
        const changes = [];
        const editor = createInkEditor(host, { controlsBelow: true, onChange: ink => changes.push(ink) });
        const surface = host.querySelector('.ink-editor__canvas');
        const frame = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const send = (type, x, y) => {
          const rect = surface.getBoundingClientRect();
          surface.dispatchEvent(new PointerEvent(type, {
            bubbles: true, cancelable: true, pointerId: 7, pointerType: 'pen',
            button: type === 'pointermove' ? -1 : 0, buttons: type === 'pointerup' ? 0 : 1,
            clientX: rect.left + x * rect.width / 1000,
            clientY: rect.top + y * rect.height / 900,
            pressure: 0.6,
          }));
        };
        await frame();
        send('pointerdown', 60, 100);
        send('pointermove', 120, 200);
        const tile = surface.querySelector('canvas');
        const context = tile.getContext('2d');
        const clearRect = context.clearRect.bind(context);
        let clears = 0;
        context.clearRect = (...args) => { clears += 1; clearRect(...args); };
        editor.setSaveState('Another version was saved on a different device. Your writing here is kept.');
        window.dispatchEvent(new Event('resize')); // a viewport resize with the same writing surface dimensions
        await frame();
        const unchangedLayoutClears = clears;
        const liveTail = surface.querySelector('.ink-editor__live');
        const tailPosition = () => {
          const bounds = surface.getBoundingClientRect();
          return (liveTail.getBoundingClientRect().top - bounds.top) / bounds.height;
        };
        const tailBefore = tailPosition();
        host.style.width = '500px';
        host.style.marginTop = '72px';
        await frame();
        const tailAfter = tailPosition();
        send('pointermove', 180, 300);
        const active = editor.getValue().sections[0].strokes[0].points.at(-1);
        const savesBeforePenUp = changes.length;
        send('pointerup', 220, 400);
        return {
          unchangedLayoutClears, tailBefore, tailAfter, active, savesBeforePenUp,
          saved: changes[0].sections[0].strokes[0].points.at(-1),
        };
      });
      assert.deepEqual(result.active, { x: 180, y: 300, pressure: 0.6 });
      assert.deepEqual(result.saved, { x: 220, y: 400, pressure: 0.6 });
      assert.equal(result.savesBeforePenUp, 0);
      assert.equal(result.unchangedLayoutClears, 0);
      assert.ok(Math.abs(result.tailAfter - result.tailBefore) < 0.001);
    }, {
      viewport: { width: 834, height: 1194 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true,
      userAgent: `Mozilla/5.0 (iPad; CPU OS 18_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) ${browser} Mobile/15E148 Safari/604.1`,
    });
  });
}

test('a long coalesced Pencil gesture still records its final movement', browserOptions, async () => {
  await withInkBrowser(async (page) => {
    const result = await page.evaluate(async () => {
      const { createInkEditor } = await import('/js/ui/ink-editor.js');
      const host = document.body.appendChild(document.createElement('div'));
      host.style.width = '600px';
      const changes = [];
      const editor = createInkEditor(host, { onChange: ink => changes.push(ink) });
      const surface = host.querySelector('.ink-editor__canvas');
      const rect = surface.getBoundingClientRect();
      const send = (type, index, count = 0) => {
        const point = (sample) => ({
          clientX: rect.left + 20 + sample * 0.08,
          clientY: rect.top + 80 + 12 * Math.sin(sample / 80),
          pointerType: 'pen', pointerId: 1, pressure: 0.6,
        });
        const event = new PointerEvent(type, { ...point(index), button: type === 'pointermove' ? -1 : 0 });
        if (count) Object.defineProperty(event, 'getCoalescedEvents', {
          value: () => Array.from({ length: count }, (_, offset) => point(index - count + 1 + offset)),
        });
        surface.dispatchEvent(event);
      };
      send('pointerdown', 0);
      for (let index = 100; index <= 6200; index += 100) send('pointermove', index, 100);
      const active = editor.getValue().sections[0].strokes.at(-1).points.at(-1);
      const savesBeforePenUp = changes.length;
      send('pointerup', 6300);
      const saved = changes[0].sections[0].strokes.at(-1).points.at(-1);
      [...host.querySelectorAll('button')].find(button => button.textContent === 'Undo').click();
      return {
        active, saved, savesBeforePenUp, cssWidth: rect.width,
        afterUndo: editor.getValue().sections[0].strokes.length,
      };
    });
    assert.ok(Math.abs(result.active.x - 516 / result.cssWidth * 1000) < 0.1);
    assert.ok(Math.abs(result.saved.x - 524 / result.cssWidth * 1000) < 0.1);
    assert.equal(result.savesBeforePenUp, 0);
    assert.equal(result.afterUndo, 0);
  });
});
