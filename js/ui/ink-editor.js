const LOGICAL_WIDTH = 1000;
const ADDED_HEIGHT = 360;
const STARTING_HEIGHT = 900;
const MAX_WRITING_HEIGHT = ADDED_HEIGHT * 12;
// Use bounded backing canvases so adding writing space never reduces the
// resolution of the ink above it on high-density displays.
const MAX_CANVAS_EDGE = 3072;
const MAX_CANVAS_AREA = 4_000_000;
const PEN_COLOUR_KEY = 'ppp:answer-pen-colour';
const DEFAULT_PEN_COLOUR = '#172554';
let penColour = DEFAULT_PEN_COLOUR;
function readPenColour() {
  try {
    const saved = localStorage.getItem(PEN_COLOUR_KEY);
    penColour = /^#[0-9a-f]{6}$/i.test(saved || '') ? saved : DEFAULT_PEN_COLOUR;
  } catch { /* use the colour already selected in this page */ }
}
function showPenColour() {
  for (const control of document.querySelectorAll('[data-ink-pen-colour]')) {
    if (control !== document.activeElement) control.value = penColour;
  }
}
// Pen and eraser each keep their own size, remembered on this device. The eraser starts
// much thicker than the pen, so rubbing out is not a fiddly job.
const SIZES = {
  pen: { key: 'ppp:practice:pen-thickness', min: 1, max: 12, start: 3, step: 1, label: 'Pen size' },
  eraser: { key: 'ppp:practice:eraser-thickness', min: 10, max: 150, start: 50, step: 10, label: 'Eraser size' },
};
// One device-wide setting, shared by every writing box: Practice, tests, papers and homework.
// It is read again whenever an editor opens (another tab, or another copy of this module, may
// have changed it) and only ever applies to strokes started after the change: every stroke
// stores its own width, so earlier writing keeps its thickness.
const thickness = {};
function readThickness() {
  for (const [tool, size] of Object.entries(SIZES)) {
    let saved = null;
    try { saved = localStorage.getItem(size.key); } catch { /* private storage may be unavailable */ }
    const number = Number(saved);
    if (saved !== null && Number.isInteger(number) && number >= size.min && number <= size.max) thickness[tool] = String(number);
    else thickness[tool] ??= String(size.start);
  }
}
readThickness();
const showThickness = () => {
  for (const tool of Object.keys(SIZES)) {
    for (const control of document.querySelectorAll(`.ink-editor__thickness[data-tool="${tool}"]`)) {
      if (document.activeElement !== control) control.value = thickness[tool];
    }
  }
};
globalThis.addEventListener?.('storage', (event) => {
  if (!event.key || Object.values(SIZES).some(size => size.key === event.key)) { readThickness(); showThickness(); }
  if (!event.key || event.key === PEN_COLOUR_KEY) { readPenColour(); showPenColour(); }
});

// Strokes in progress on this page. Work that would move or rebuild the page (a late layout
// pass, a re-render after a slow save) waits for the pen to lift: see whenInkIdle().
let liveStrokes = 0;
let strokesStarted = 0;
let idleWaiters = [];
const strokeStarted = () => { liveStrokes += 1; strokesStarted += 1; };
const strokeEnded = () => {
  liveStrokes = Math.max(0, liveStrokes - 1);
  if (liveStrokes) return;
  const waiters = idleWaiters;
  idleWaiters = [];
  waiters.forEach(resolve => resolve());
};
/** True while a pen, finger or mouse stroke is being drawn in any writing box. */
export const inkStrokeActive = () => liveStrokes > 0;
/** How many strokes have been started on this page: compare two readings to see if anyone wrote. */
export const inkStrokeCount = () => strokesStarted;
/** Resolves once no stroke is being drawn (at once if none is). */
export const whenInkIdle = () => liveStrokes ? new Promise(resolve => idleWaiters.push(resolve)) : Promise.resolve();
// The line a stroke draws at a given pen pressure (mouse and finger count as 0.5).
const lineWidth = (width, pressure = 0.5) => width * (0.45 + pressure * 0.55);
const MAX_POINTS_PER_STROKE = 5000;
// Undo history outlives a single editor: Practice and the test runner redraw the page when the
// mark scheme opens, which used to create a fresh editor with an empty history. Editors given the
// same `historyKey` pick the history back up if it still matches the ink they open with.
const savedHistories = new Map();
const MAX_SAVED_HISTORIES = 40;
// Keyboard shortcuts go to the editor the student last wrote in or pointed at.
let shortcutTarget = null;
let shortcutKey = null;

function newSection(height = STARTING_HEIGHT) {
  return { id: crypto.randomUUID(), width: LOGICAL_WIDTH, height, strokes: [] };
}

const writingHeight = sections => sections.reduce((total, section) => total + section.height * LOGICAL_WIDTH / section.width, 0);

function normalizeInk(value, readOnly, initialHeight) {
  if (!value || value.schemaVersion !== 1 || !Array.isArray(value.sections)) {
    return { ...(value || {}), schemaVersion: 1, sections: [newSection(initialHeight)] };
  }
  const sections = value.sections.map((section) => ({
    id: typeof section.id === 'string' ? section.id : crypto.randomUUID(),
    width: Number.isFinite(section.width) && section.width > 0 ? section.width : LOGICAL_WIDTH,
    height: Number.isFinite(section.height) && section.height > 0 ? section.height : ADDED_HEIGHT,
    strokes: Array.isArray(section.strokes) ? section.strokes.map((stroke) => ({
      id: typeof stroke.id === 'string' ? stroke.id : crypto.randomUUID(),
      tool: stroke.tool === 'eraser' ? 'eraser' : 'pen',
      color: typeof stroke.color === 'string' ? stroke.color : '#172554',
      width: Number(stroke.width) || 3,
      points: Array.isArray(stroke.points) ? stroke.points.map((point) => ({
        x: Math.max(0, Math.min(Number(section.width) || LOGICAL_WIDTH, Number(point.x) || 0)),
        y: Math.max(0, Math.min(Number(section.height) || ADDED_HEIGHT, Number(point.y) || 0)),
        pressure: Math.max(0, Math.min(1, Number(point.pressure ?? 0.5))),
      })) : [],
    })) : [],
  }));
  if (!readOnly) for (const section of sections) section.strokes = section.strokes.map(simplifyStroke);
  const last = sections.at(-1);
  if (last && !readOnly && initialHeight == null) {
    last.height += Math.max(0, STARTING_HEIGHT - writingHeight(sections)) * last.width / LOGICAL_WIDTH;
  }
  return { ...value, schemaVersion: 1, sections: sections.length ? sections : [newSection(initialHeight)] };
}

// Drops the points a stroke does not need: a stylus reports a sample every fraction of a pixel,
// which filled a one-page essay to the 1 MB save limit. Points within `tolerance` logical units
// (1000 = the width of the box) of the simplified line, and with a similar pressure, are dropped.
const SIMPLIFY_TOLERANCE = { pen: 0.5, eraser: 1.5 };
export function simplifyPoints(points, tolerance = SIMPLIFY_TOLERANCE.pen) {
  if (points.length < 3) return points;
  const keep = new Uint8Array(points.length);
  keep[0] = keep[points.length - 1] = 1;
  const stack = [[0, points.length - 1]];
  while (stack.length) {
    const [first, last] = stack.pop();
    const a = points[first], b = points[last];
    const dx = b.x - a.x, dy = b.y - a.y;
    const length = Math.hypot(dx, dy);
    let furthest = -1, distance = tolerance;
    for (let index = first + 1; index < last; index += 1) {
      const point = points[index];
      const away = length ? Math.abs(dy * point.x - dx * point.y + b.x * a.y - b.y * a.x) / length : Math.hypot(point.x - a.x, point.y - a.y);
      const along = length ? Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.y - a.y) * dy) / (length * length))) : 0;
      // Treat a pressure change as distance too, so the line keeps its thick and thin parts.
      const pressureGap = Math.abs(point.pressure - (a.pressure + (b.pressure - a.pressure) * along)) * 6;
      const gap = Math.max(away, pressureGap);
      if (gap > distance) { distance = gap; furthest = index; }
    }
    if (furthest > 0) {
      keep[furthest] = 1;
      stack.push([first, furthest], [furthest, last]);
    }
  }
  return points.filter((point, index) => keep[index]);
}
const simplifyStroke = stroke => ({ ...stroke, points: simplifyPoints(stroke.points, SIMPLIFY_TOLERANCE[stroke.tool] ?? SIMPLIFY_TOLERANCE.pen) });

const midpoint = (first, second) => ({ x: (first.x + second.x) / 2, y: (first.y + second.y) / 2 });

function drawStroke(tiles, stroke, start = 0, finished = true) {
  const { points } = stroke;
  if (!points.length) return;
  for (const { context, top, bottom } of tiles) {
    if (!context) continue;
    const inTile = (first, second = first, third = second) =>
      Math.min(first.y, second.y, third.y) - stroke.width <= bottom &&
      Math.max(first.y, second.y, third.y) + stroke.width >= top;
    context.save();
    context.globalCompositeOperation = stroke.tool === 'eraser' ? 'destination-out' : 'source-over';
    context.strokeStyle = stroke.color;
    context.fillStyle = stroke.color;
    context.lineCap = 'round';
    context.lineJoin = 'round';
    const widthAt = point => lineWidth(stroke.width, point.pressure);
    if (start === 0 && inTile(points[0])) {
      context.beginPath();
      context.arc(points[0].x, points[0].y, widthAt(points[0]) / 2, 0, Math.PI * 2);
      context.fill();
    }
    for (let index = Math.max(1, start); index < points.length; index += 1) {
      const previous = points[index - 1];
      const point = points[index];
      const from = index === 1 ? previous : midpoint(points[index - 2], previous);
      const to = midpoint(previous, point);
      if (!inTile(from, previous, to)) continue;
      context.lineWidth = widthAt(previous);
      context.beginPath();
      context.moveTo(from.x, from.y);
      context.quadraticCurveTo(previous.x, previous.y, to.x, to.y);
      context.stroke();
    }
    if (finished && points.length > 1) {
      const last = points.at(-1);
      const from = midpoint(points.at(-2), last);
      if (inTile(from, last)) {
        context.lineWidth = widthAt(last);
        context.beginPath();
        context.moveTo(from.x, from.y);
        context.lineTo(last.x, last.y);
        context.stroke();
      }
    }
    context.restore();
  }
}

function drawSection(surface, activeStroke, force = false) {
  const { area, section, tiles } = surface;
  const rect = area.getBoundingClientRect();
  const { width, height } = rect;
  if (!width || !height) return;
  const dpr = Math.min(window.devicePixelRatio || 1, MAX_CANVAS_EDGE / width);
  const pixelWidth = Math.max(1, Math.round(width * dpr));
  const pixelHeight = Math.max(1, Math.round(height * dpr));
  if (!force && pixelWidth === surface.pixelWidth && pixelHeight === surface.pixelHeight &&
      tiles.every(tile => tile.context && !tile.context.isContextLost?.())) return;
  surface.pixelWidth = pixelWidth;
  surface.pixelHeight = pixelHeight;
  const tileLimit = Math.min(MAX_CANVAS_EDGE, Math.floor(MAX_CANVAS_AREA / pixelWidth));
  const count = Math.ceil(pixelHeight / tileLimit);
  while (tiles.length > count) tiles.pop().canvas.remove();
  for (let index = 0; index < count; index += 1) {
    if (!tiles[index]) {
      const canvas = document.createElement('canvas');
      canvas.setAttribute('aria-hidden', 'true');
      area.append(canvas);
      tiles.push({ canvas });
    }
    const tile = tiles[index];
    const offset = index * tileLimit;
    const rows = Math.min(tileLimit, pixelHeight - offset);
    const { canvas } = tile;
    canvas.style.top = `${offset / pixelHeight * 100}%`;
    canvas.style.height = `${rows / pixelHeight * 100}%`;
    if (canvas.width !== pixelWidth) canvas.width = pixelWidth;
    if (canvas.height !== rows) canvas.height = rows;
    tile.top = offset * section.height / pixelHeight;
    tile.bottom = (offset + rows) * section.height / pixelHeight;
    const context = canvas.getContext('2d');
    tile.context = context;
    if (!context) continue;
    context.setTransform(pixelWidth / section.width, 0, 0, pixelHeight / section.height, 0, -offset);
    context.clearRect(0, tile.top, section.width, tile.bottom - tile.top);
  }
  for (const stroke of section.strokes) drawStroke(tiles, stroke, 0, stroke !== activeStroke);
  if (activeStroke?.tool === 'pen') drawLiveTail(surface, activeStroke, [], rect);
}

function addControl(parent, label, control) {
  // A label around several buttons would press the first one when its text is clicked.
  const single = control instanceof HTMLInputElement;
  const wrapper = document.createElement(single ? 'label' : 'div');
  if (!single) wrapper.setAttribute('role', 'group');
  wrapper.className = 'ink-editor__control';
  const text = document.createElement('span');
  text.textContent = label;
  wrapper.append(text, control);
  parent.append(wrapper);
  return control;
}

/** Mounts a compact vector handwriting editor. `onChange` receives a full immutable snapshot. */
export function createInkEditor(container, { value, onChange = () => {}, readOnly = false, controlsBelow = false, historyKey = null, initialHeight } = {}) {
  let ink = normalizeInk(value, readOnly, initialHeight);
  if (!readOnly) readThickness();
  let active = null;
  let saveState = 'Ready to write';
  let drawingMode = 'pen';
  let allowTouchDrawing = false;
  let colorInput;
  const sizeInputs = {};
  let setMode = () => {};
  let history = [structuredClone(ink)];
  let historyIndex = 0;
  const kept = historyKey && !readOnly ? savedHistories.get(historyKey) : null;
  if (kept && JSON.stringify(kept.history[kept.index]?.sections) === JSON.stringify(ink.sections)) {
    history = kept.history;
    historyIndex = kept.index;
  }
  const keepHistory = () => {
    if (!historyKey || readOnly) return;
    savedHistories.delete(historyKey);
    savedHistories.set(historyKey, { history, index: historyIndex });
    if (savedHistories.size > MAX_SAVED_HISTORIES) savedHistories.delete(savedHistories.keys().next().value);
  };

  container.replaceChildren();
  const root = document.createElement('section');
  root.className = `ink-editor${readOnly ? ' ink-editor--readonly' : ''}`;
  root.setAttribute('aria-label', readOnly ? 'Handwritten answer' : 'Handwritten answer editor');
  const toolbar = document.createElement('div');
  toolbar.className = 'ink-editor__toolbar';
  const sectionsHost = document.createElement('div');
  sectionsHost.className = 'ink-editor__sections';
  root.append(...(controlsBelow ? [sectionsHost, toolbar] : [toolbar, sectionsHost]));
  const status = document.createElement('span');
  status.className = 'ink-editor__status';
  status.setAttribute('role', 'status');
  const surfaces = [];
  // A ring that follows the pen or mouse, as wide as the line the current tool will make.
  const cursor = document.createElement('div');
  cursor.className = 'ink-editor__cursor';
  cursor.setAttribute('aria-hidden', 'true');
  cursor.hidden = true;
  let pointer = null;
  // A stylus's eraser end, eraser button or barrel (side) button always rubs out, whichever tool
  // is picked. Pointer events report the eraser as pen button 5 or bit 32 of buttons, and the
  // barrel button as button 2 or bit 2. Some drivers (Wacom pens in Firefox, for example) only
  // say so once the pen moves, so an eraser seen during a contact lasts until the pen lifts.
  const erasingPointers = new Set();
  const eraserSignal = (event) => event?.pointerType === 'pen' && (event.button === 5 || event.button === 2 || (event.buttons & 34) !== 0);
  const noteEraser = (event) => {
    if (event?.pointerType !== 'pen') return;
    if (['pointerup', 'pointercancel', 'pointerleave'].includes(event.type) || !event.buttons) erasingPointers.delete(event.pointerId);
    else if (eraserSignal(event)) erasingPointers.add(event.pointerId);
  };
  const toolFor = (event) => (eraserSignal(event) || (event?.pointerType === 'pen' && erasingPointers.has(event.pointerId))) ? 'eraser' : drawingMode;
  const updateCursor = (rect) => {
    if (!pointer || readOnly) { cursor.hidden = true; return; }
    // On the page itself, so tilted cards cannot skew or shift it.
    if (!cursor.isConnected) document.body.append(cursor);
    const { surface, x, y } = pointer;
    const tool = pointer.stylusEraser ? 'eraser' : drawingMode;
    rect ??= surface.area.getBoundingClientRect();
    // A fine pen still has room for the ring border on both sides in a narrow pane.
    const size = Math.max(3, lineWidth(Number(thickness[tool])) * rect.width / surface.section.width);
    cursor.hidden = false;
    cursor.dataset.tool = tool;
    cursor.style.width = cursor.style.height = `${size}px`;
    cursor.style.transform = `translate(${x - size / 2}px, ${y - size / 2}px)`;
  };

  const emit = () => {
    const snapshot = structuredClone(ink);
    onChange(snapshot);
    history.splice(historyIndex + 1);
    history.push(snapshot);
    if (history.length > 60) history.shift();
    historyIndex = history.length - 1;
    keepHistory();
    updateHistoryControls();
  };

  let undoButton;
  let redoButton;
  const updateHistoryControls = () => {
    if (undoButton) undoButton.disabled = readOnly || historyIndex <= 0;
    if (redoButton) redoButton.disabled = readOnly || historyIndex >= history.length - 1;
  };
  const redraw = () => surfaces.forEach(surface => drawSection(surface, active?.surface === surface ? active.stroke : null));
  const renderSections = () => {
    sectionsHost.replaceChildren();
    surfaces.length = 0;
    for (let index = 0; index < ink.sections.length; index += 1) {
      const section = ink.sections[index];
      const area = document.createElement('div');
      area.className = 'ink-editor__canvas';
      area.style.aspectRatio = `${section.width} / ${section.height}`;
      area.setAttribute('role', 'img');
      area.setAttribute('aria-label', `Handwriting area ${index + 1}`);
      area.dataset.sectionId = section.id;
      const surface = { area, section, tiles: [] };
      if (!readOnly) attachPointerHandlers(surface);
      sectionsHost.append(area);
      surfaces.push(surface);
    }
    redraw();
  };

  const pointFromEvent = (event, rect, section) => {
    return {
      x: Math.max(0, Math.min(section.width, Math.round((event.clientX - rect.left) / rect.width * section.width * 10) / 10)),
      y: Math.max(0, Math.min(section.height, Math.round((event.clientY - rect.top) / rect.height * section.height * 10) / 10)),
      pressure: event.pointerType === 'pen' && Number.isFinite(event.pressure) && event.pressure > 0
        ? Math.max(0.1, Math.min(1, Math.round(event.pressure * 100) / 100)) : 0.5,
    };
  };
  const startStroke = (surface, event) => {
    const { area, section, tiles } = surface;
    if (active) return null;
    const rect = area.getBoundingClientRect();
    if (!rect.width || !rect.height) return null;
    const tool = toolFor(event);
    let stroke = {
      id: crypto.randomUUID(),
      tool,
      color: tool === 'eraser' ? '#ffffff' : colorInput.value,
      width: Number(thickness[tool]),
      points: [pointFromEvent(event, rect, section)],
    };
    const segments = [stroke];
    const current = { pointerId: event.pointerId, surface, stroke };
    active = current;
    strokeStarted();
    section.strokes.push(stroke);
    drawStroke(tiles, stroke, 0, false);
    current.move = (samples, predicted = [], bounds = area.getBoundingClientRect()) => {
      if (active !== current || !bounds.width || !bounds.height) return;
      let start = stroke.points.length;
      for (const sample of samples) {
        const point = pointFromEvent(sample, bounds, section);
        const last = stroke.points.at(-1);
        if (last.x === point.x && last.y === point.y) continue;
        if (stroke.points.length >= MAX_POINTS_PER_STROKE) {
          // Continue at the same point and commit all segments together at pen-up.
          drawStroke(tiles, stroke, start);
          stroke = { ...stroke, id: crypto.randomUUID(), points: [last] };
          current.stroke = stroke;
          segments.push(stroke);
          section.strokes.push(stroke);
          start = 0;
        }
        stroke.points.push(point);
      }
      drawStroke(tiles, stroke, start, false);
      // The smoothed line stops halfway along the newest segment. Draw the rest, plus where the
      // browser predicts the pen is heading, on a small throwaway layer so the ink keeps up.
      if (stroke.tool === 'pen') {
        const ahead = predicted.slice(0, 2).map(sample => pointFromEvent(sample, bounds, section));
        drawLiveTail(surface, stroke, ahead, bounds);
      }
    };
    current.becomeEraser = () => {
      if (segments.length > 1 || stroke.points.length > 4) return;
      stroke.tool = 'eraser';
      stroke.color = '#ffffff';
      stroke.width = Number(thickness.eraser);
      clearLiveTail(surface);
      drawSection(surface, stroke, true);
    };
    current.finish = (cancelled) => {
      if (active !== current) return;
      active = null;
      strokeEnded();
      if (cancelled && stroke.points.length === 1) {
        clearLiveTail(surface);
        section.strokes.pop();
        drawSection(surface, null, true);
        return;
      }
      clearLiveTail(surface);
      drawStroke(tiles, stroke, stroke.points.length);
      for (const segment of segments) segment.points = simplifyStroke(segment).points;
      emit();
    };
    return current;
  };
  const attachPointerHandlers = (surface) => {
    const { area } = surface;
    // iPad can deliver a native touch gesture alongside Pencil pointer events.
    // Cancel it at the writing surface on every contact, including after pen-up.
    area.style.touchAction = 'none';
    const preventCanvasPan = (event) => {
      if (event.cancelable) event.preventDefault();
    };
    area.addEventListener('touchstart', preventCanvasPan, { passive: false });
    area.addEventListener('touchmove', preventCanvasPan, { passive: false });
    const track = (event, rect) => {
      noteEraser(event);
      if (event.pointerType === 'touch') { pointer = null; updateCursor(); return; }
      pointer = { surface, x: event.clientX, y: event.clientY, stylusEraser: event.pointerType === 'pen' && toolFor(event) === 'eraser' && drawingMode !== 'eraser' };
      updateCursor(rect);
    };
    area.addEventListener('pointerover', track);
    area.addEventListener('pointerleave', (event) => {
      if (active?.pointerId === event.pointerId) return;
      pointer = null;
      updateCursor();
    });
    area.addEventListener('lostpointercapture', (event) => {
      const rect = area.getBoundingClientRect();
      const inside = event.clientX >= rect.left && event.clientX <= rect.right && event.clientY >= rect.top && event.clientY <= rect.bottom;
      if (!inside) { pointer = null; updateCursor(); }
    });
    area.addEventListener('pointerdown', (event) => {
      claimShortcuts();
      track(event);
      if (active || (event.pointerType === 'touch' && !allowTouchDrawing) || (event.button !== 0 && toolFor(event) !== 'eraser')) return;
      if (event.pointerType === 'mouse' && event.button !== 0) return;
      event.preventDefault();
      try { area.setPointerCapture(event.pointerId); } catch { /* synthetic events have no native capture */ }
      startStroke(surface, event);
    });
    // A pen's side button opens the right-click menu on Windows, which would end the stroke.
    area.addEventListener('contextmenu', (event) => event.preventDefault());
    area.addEventListener('pointermove', (event) => {
      const rect = area.getBoundingClientRect();
      track(event, rect);
      if (active?.pointerId !== event.pointerId || active.surface !== surface) return;
      event.preventDefault();
      // The eraser is sometimes only reported once the pen starts to move.
      if (active.stroke.tool === 'pen' && toolFor(event) === 'eraser') active.becomeEraser();
      active.move(pencilSamples(event), event.getPredictedEvents?.() || [], rect);
    });
    const finish = (event, cancelled = false) => {
      if (active?.pointerId !== event.pointerId || active.surface !== surface) return;
      active.finish(cancelled);
      if (area.hasPointerCapture(event.pointerId)) area.releasePointerCapture(event.pointerId);
    };
    area.addEventListener('pointerup', noteEraser);
    area.addEventListener('pointercancel', noteEraser);
    area.addEventListener('pointerup', (event) => {
      if (active?.pointerId === event.pointerId && active.surface === surface) active.move([event]);
      finish(event);
    });
    area.addEventListener('pointercancel', (event) => finish(event, true));
    area.addEventListener('lostpointercapture', (event) => finish(event, true));
  };

  const moveInHistory = (step) => {
    const next = historyIndex + step;
    if (active || next < 0 || next >= history.length) return;
    historyIndex = next;
    ink = structuredClone(history[historyIndex]);
    renderSections();
    onChange(structuredClone(ink));
    keepHistory();
    updateHistoryControls();
  };
  const undo = () => moveInHistory(-1);
  const redo = () => moveInHistory(1);

  if (!readOnly) {
    colorInput = document.createElement('input');
    colorInput.type = 'color';
    readPenColour();
    colorInput.value = penColour;
    colorInput.setAttribute('aria-label', 'Pen colour');
    colorInput.dataset.inkPenColour = '';
    colorInput.addEventListener('input', () => {
      penColour = colorInput.value;
      try { localStorage.setItem(PEN_COLOUR_KEY, penColour); } catch { /* keep it for this page */ }
      showPenColour();
    });
    addControl(toolbar, 'Colour', colorInput);
    // Each size is a number box with - and + either side; typing a number also works.
    for (const [tool, size] of Object.entries(SIZES)) {
      const input = document.createElement('input');
      input.type = 'number';
      input.inputMode = 'numeric';
      input.min = String(size.min);
      input.max = String(size.max);
      input.step = '1';
      input.value = thickness[tool];
      const apply = (value, { tidy = false } = {}) => {
        const number = Math.round(Number(value));
        if (value === '' || !Number.isFinite(number)) { if (tidy) input.value = thickness[tool]; return; }
        const next = String(Math.max(size.min, Math.min(size.max, number)));
        if (tidy || next === String(number)) {
          thickness[tool] = next;
          for (const control of document.querySelectorAll(`.ink-editor__thickness[data-tool="${tool}"]`)) if (control !== input || tidy) control.value = next;
          try { localStorage.setItem(size.key, next); } catch { /* remember until reload */ }
          updateCursor();
        }
      };
      input.addEventListener('input', () => apply(input.value));
      input.addEventListener('change', () => apply(input.value, { tidy: true }));
      input.className = 'ink-editor__thickness';
      input.dataset.tool = tool;
      input.setAttribute('aria-label', size.label);
      sizeInputs[tool] = { set: (value) => apply(value, { tidy: true }), get: () => Number(thickness[tool]), step: size.step };
      const stepper = document.createElement('span');
      stepper.className = 'ink-editor__stepper';
      const nudge = (sign, text) => {
        const element = document.createElement('button');
        element.type = 'button';
        element.className = 'ink-editor__step';
        element.textContent = text;
        element.setAttribute('aria-label', `${sign < 0 ? 'Smaller' : 'Bigger'} ${tool}`);
        element.addEventListener('click', () => apply(Number(thickness[tool]) + sign * size.step, { tidy: true }));
        return element;
      };
      stepper.append(nudge(-1, '−'), input, nudge(1, '+'));
      addControl(toolbar, size.label, stepper).parentElement.classList.add(`ink-editor__control--${tool}`);
    }
    const button = (label, action, parent = toolbar) => {
      const element = document.createElement('button');
      element.type = 'button';
      element.className = 'button button--secondary button--small';
      element.textContent = label;
      element.addEventListener('click', action);
      parent.append(element);
      return element;
    };
    const modeButton = button('Eraser', () => setMode(drawingMode === 'eraser' ? 'pen' : 'eraser'));
    setMode = (mode) => {
      drawingMode = mode;
      root.dataset.tool = mode;
      updateCursor();
      modeButton.textContent = drawingMode === 'eraser' ? 'Pen' : 'Eraser';
      modeButton.setAttribute('aria-pressed', String(drawingMode === 'eraser'));
    };
    modeButton.title = 'Switch between pen and eraser (E)';
    modeButton.setAttribute('aria-pressed', 'false');
    const touchButton = button('Touch drawing off', () => {
      allowTouchDrawing = !allowTouchDrawing;
      touchButton.textContent = allowTouchDrawing ? 'Touch drawing on' : 'Touch drawing off';
      touchButton.setAttribute('aria-pressed', String(allowTouchDrawing));
    });
    touchButton.setAttribute('aria-pressed', 'false');
    undoButton = button('Undo', undo);
    undoButton.title = 'Undo (Ctrl+Z)';
    redoButton = button('Redo', redo);
    redoButton.title = 'Redo (Ctrl+Y or Ctrl+Shift+Z)';
    // Clearing takes a second tap, so a slip of the pen near + More space cannot wipe an answer.
    let clearTimer = 0;
    const clearButton = button('Clear answer', () => {
      if (active) return;
      if (!clearButton.classList.contains('is-confirming')) {
        clearButton.classList.add('is-confirming');
        clearButton.textContent = 'Tap again to clear';
        clearTimeout(clearTimer);
        clearTimer = setTimeout(() => {
          clearButton.classList.remove('is-confirming');
          clearButton.textContent = 'Clear answer';
        }, 3000);
        return;
      }
      clearTimeout(clearTimer);
      clearButton.classList.remove('is-confirming');
      clearButton.textContent = 'Clear answer';
      ink = { ...ink, schemaVersion: 1, sections: [newSection(initialHeight)] };
      renderSections();
      emit();
    });
    // Grows the last writing area downwards in place: the canvases above keep their size and
    // their ink, and nothing is taken out of the page, so the scroll position does not jump.
    const addSpaceButton = button('+ More space', () => {
      if (active) return;
      const addedHeight = Math.min(ADDED_HEIGHT, MAX_WRITING_HEIGHT - writingHeight(ink.sections));
      if (addedHeight <= 0) {
        status.textContent = 'Maximum writing space reached';
        return;
      }
      const section = ink.sections.at(-1);
      section.height += addedHeight * section.width / LOGICAL_WIDTH;
      const surface = surfaces.find(candidate => candidate.section === section);
      if (surface) {
        surface.area.style.aspectRatio = `${section.width} / ${section.height}`;
        drawSection(surface, null, true);
      } else renderSections();
      emit();
    }, root);
    addSpaceButton.className = 'btn btn--sm ink-editor__add-space';
    addSpaceButton.title = 'Add more writing space below your answer';
    // Straight under the writing, above the tools, so the answer simply carries on.
    sectionsHost.after(addSpaceButton);
  }

  const shortcuts = {
    undo, redo,
    toggleEraser: () => setMode(drawingMode === 'eraser' ? 'pen' : 'eraser'),
    pen: () => setMode('pen'),
    eraser: () => setMode('eraser'),
    thicker: (step) => {
      const size = sizeInputs[drawingMode];
      if (size) size.set(size.get() + step * size.step);
    },
  };
  const claimShortcuts = () => {
    if (readOnly) return;
    shortcutTarget = shortcuts;
    shortcutKey = historyKey;
    installShortcuts();
  };
  if (!readOnly) {
    root.addEventListener('pointerenter', claimShortcuts);
    if (historyKey && shortcutKey === historyKey) claimShortcuts();
  }

  toolbar.append(status);
  root.dataset.tool = drawingMode;
  const hideCursor = () => { if (!active) { pointer = null; updateCursor(); } };
  window.addEventListener('scroll', hideCursor, { passive: true });
  container.append(root);
  status.textContent = readOnly ? 'Handwritten answer' : saveState;
  renderSections();
  updateHistoryControls();

  const resizeObserver = new ResizeObserver(redraw);
  resizeObserver.observe(root);
  const onResize = () => redraw();
  window.addEventListener('resize', onResize, { passive: true });

  return {
    finishStroke() { active?.finish(false); },
    restoreValue(value) {
      if (active || history.length !== 1 || ink.sections.some(section => section.strokes.length)) return false;
      ink = normalizeInk(value, readOnly);
      history[0] = structuredClone(ink);
      renderSections();
      return true;
    },
    startPencilStroke(event) {
      const first = surfaces[0];
      return !readOnly && first ? startStroke(first, event) : null;
    },
    getValue: () => structuredClone(ink),
    setSaveState(state) { saveState = state; status.textContent = state; },
    destroy() {
      active?.finish(true);
      if (shortcutTarget === shortcuts) shortcutTarget = null;
      cursor.remove();
      window.removeEventListener('scroll', hideCursor);
      resizeObserver.disconnect();
      window.removeEventListener('resize', onResize);
      container.replaceChildren();
    },
  };
}

function clearLiveTail(surface) {
  if (surface.live) surface.live.hidden = true;
}

function drawLiveTail(surface, stroke, predicted, rect) {
  const { area, section } = surface;
  const points = stroke.points;
  const ahead = predicted.filter(point => Math.hypot(point.x - points.at(-1).x, point.y - points.at(-1).y) < stroke.width * 8 + 40);
  if (points.length < 2 && !ahead.length) return clearLiveTail(surface);
  const tail = [points.length > 1 ? midpoint(points.at(-2), points.at(-1)) : points[0], points.at(-1), ...ahead];
  let live = surface.live;
  if (!live) {
    live = surface.live = document.createElement('canvas');
    live.className = 'ink-editor__live';
    live.setAttribute('aria-hidden', 'true');
    area.append(live);
  }
  const scale = rect.width / section.width;
  const pad = stroke.width;
  const left = Math.min(...tail.map(point => point.x)) - pad;
  const top = Math.min(...tail.map(point => point.y)) - pad;
  const width = Math.max(...tail.map(point => point.x)) + pad - left;
  const height = Math.max(...tail.map(point => point.y)) + pad - top;
  const dpr = window.devicePixelRatio || 1;
  live.hidden = false;
  live.style.left = `${left / section.width * 100}%`;
  live.style.top = `${top / section.height * 100}%`;
  live.style.width = `${width / section.width * 100}%`;
  live.style.height = `${height / section.height * 100}%`;
  live.width = Math.max(1, Math.ceil(width * scale * dpr));
  live.height = Math.max(1, Math.ceil(height * scale * dpr));
  const context = live.getContext('2d');
  if (!context) return;
  context.setTransform(live.width / width, 0, 0, live.height / height, -left * live.width / width, -top * live.height / height);
  context.strokeStyle = stroke.color;
  context.lineCap = 'round';
  context.lineJoin = 'round';
  context.lineWidth = stroke.width * (0.45 + points.at(-1).pressure * 0.55);
  context.beginPath();
  context.moveTo(tail[0].x, tail[0].y);
  for (const point of tail.slice(1)) context.lineTo(point.x, point.y);
  context.stroke();
}

const isTyping = (target) => target instanceof Element && Boolean(target.closest('input, textarea, select, [contenteditable=""], [contenteditable="true"]'));
let shortcutsInstalled = false;
function installShortcuts() {
  if (shortcutsInstalled) return;
  shortcutsInstalled = true;
  document.addEventListener('keydown', (event) => {
    const target = shortcutTarget;
    if (!target || event.defaultPrevented || event.altKey || isTyping(event.target)) return;
    const key = event.key.toLowerCase();
    const command = event.ctrlKey || event.metaKey;
    let action = null;
    if (command && key === 'z') action = event.shiftKey ? target.redo : target.undo;
    else if (command && key === 'y' && !event.shiftKey) action = target.redo;
    else if (!command && !event.shiftKey && key === 'e') action = target.toggleEraser;
    else if (!command && !event.shiftKey && (key === 'p' || key === 'b')) action = target.pen;
    else if (!command && (event.key === '[' || event.key === ']')) action = () => target.thicker(event.key === ']' ? 1 : -1);
    if (!action) return;
    event.preventDefault();
    action();
  });
}

function pencilSamples(event) {
  const coalesced = event.getCoalescedEvents?.();
  return coalesced?.length ? coalesced : [event];
}

/** Keeps the first stroke when Practice swaps a textarea for a handwriting editor. */
export function transferPencilStroke(event, captureTarget) {
  event.preventDefault();
  const lifetime = new AbortController();
  const samples = [];
  let stroke;
  let ended = false;
  let cancelled = false;
  try { captureTarget.setPointerCapture(event.pointerId); } catch { /* document listeners also cover events outside the field */ }
  const listen = (type, handler) => document.addEventListener(type, (next) => {
    if (next.pointerId === event.pointerId) handler(next);
  }, { capture: true, signal: lifetime.signal });
  listen('pointermove', (next) => {
    next.preventDefault();
    const points = pencilSamples(next);
    if (stroke) stroke.move(points);
    else samples.push(...points.slice(0, MAX_POINTS_PER_STROKE - samples.length));
  });
  const finish = (next) => {
    ended = true;
    cancelled = next.type !== 'pointerup';
    if (!cancelled) {
      if (stroke) stroke.move([next]);
      else if (samples.length < MAX_POINTS_PER_STROKE) samples.push(next);
    }
    stroke?.finish(cancelled);
    lifetime.abort();
  };
  listen('pointerup', finish);
  listen('pointercancel', finish);
  listen('lostpointercapture', (next) => { if (next.target === captureTarget) finish(next); });
  return {
    attach(editor) {
      if (cancelled && !samples.length) return;
      stroke = editor.startPencilStroke(event);
      stroke?.move(samples);
      if (ended) stroke?.finish(cancelled);
    },
    cancel() { lifetime.abort(); stroke?.finish(true); },
  };
}

/** Draws stored strokes without controls for marking and history views. */
export function renderInkPreview(container, value) {
  return createInkEditor(container, { value, readOnly: true });
}

// Quadratic stroke segments stay within their control points. Include the largest
// possible cap, then intersect with the section so unused writing space never
// determines the export resolution.
function inkImageLayout(sections) {
  const layout = [];
  let offset = 0;
  let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
  for (const section of sections) {
    const scale = LOGICAL_WIDTH / section.width;
    layout.push({ section, scale, offset });
    for (const stroke of section.strokes) {
      if (stroke.tool === 'eraser') continue;
      const radius = stroke.width / 2;
      for (const point of stroke.points) {
        left = Math.min(left, Math.max(0, point.x - radius) * scale);
        top = Math.min(top, offset + Math.max(0, point.y - radius) * scale);
        right = Math.max(right, Math.min(section.width, point.x + radius) * scale);
        bottom = Math.max(bottom, offset + Math.min(section.height, point.y + radius) * scale);
      }
    }
    offset += section.height * scale;
  }
  return { layout, left, top, right, bottom };
}

/** Render committed ink as a tight, white-background JPEG for a bounded vision request. */
export async function renderInkImage(value, { maxPixels = 4_000_000, maxBytes = 1_000_000 } = {}) {
  const ink = normalizeInk(value, true);
  const { layout, left, top, right, bottom } = inkImageLayout(ink.sections);
  if (right < left || bottom < top) throw new Error('No saved handwriting was found for this answer.');
  const margin = 12;
  const logicalWidth = right - left + 2 * margin;
  const logicalHeight = bottom - top + 2 * margin;
  const scale = Math.min(2, Math.sqrt(maxPixels / (logicalWidth * logicalHeight)), 4096 / logicalWidth, 4096 / logicalHeight);
  if (!Number.isFinite(scale) || scale < 0.6) throw new Error('Handwritten answer is too long to fit clearly in one image. Keep the original writing and split it into shorter sections.');
  const width = Math.floor(logicalWidth * scale);
  const height = Math.floor(logicalHeight * scale);
  const originX = left - margin;
  const originY = top - margin;

  const source = document.createElement('canvas');
  source.width = width;
  source.height = height;
  const context = source.getContext('2d', { willReadFrequently: true });
  if (!context) throw new Error('Handwriting preview could not be rendered.');
  for (const { section, scale: sectionScale, offset } of layout) {
    const y = (offset - originY) * scale;
    const firstRow = Math.round(y);
    const nextRow = Math.round((offset + section.height * sectionScale - originY) * scale);
    if (firstRow >= height || nextRow <= 0 || nextRow <= firstRow) continue;
    context.save();
    // Each editor section has its own canvases. Use disjoint rows here too, so
    // pen caps and erasers at a section seam cannot alter another section.
    context.beginPath();
    context.rect(-originX * scale, firstRow, LOGICAL_WIDTH * scale, nextRow - firstRow);
    context.clip();
    const drawScale = sectionScale * scale;
    context.setTransform(drawScale, 0, 0, drawScale, -originX * scale, y);
    const tile = { context, top: 0, bottom: section.height };
    for (const stroke of section.strokes) drawStroke([tile], stroke.tool === 'eraser' ? stroke : { ...stroke, color: '#111827' });
    context.restore();
  }
  const { data } = context.getImageData(0, 0, width, height);
  let minX = width, minY = height, maxX = -1, maxY = -1;
  for (let y = 0; y < height; y += 1) for (let x = 0; x < width; x += 1) {
    if (data[(y * width + x) * 4 + 3] === 0) continue;
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  if (maxX < minX || maxY < minY) {
    source.width = source.height = 1;
    throw new Error('No saved handwriting was found for this answer.');
  }
  const padding = Math.floor(margin * scale);
  minX = Math.max(0, minX - padding); minY = Math.max(0, minY - padding);
  maxX = Math.min(width - 1, maxX + padding); maxY = Math.min(height - 1, maxY + padding);
  const outWidth = maxX - minX + 1;
  const outHeight = maxY - minY + 1;
  const output = document.createElement('canvas');
  output.width = outWidth; output.height = outHeight;
  const out = output.getContext('2d');
  if (!out) throw new Error('Handwriting preview could not be rendered.');
  out.fillStyle = '#fff'; out.fillRect(0, 0, outWidth, outHeight);
  out.drawImage(source, minX, minY, outWidth, outHeight, 0, 0, outWidth, outHeight);
  source.width = source.height = 1;
  let result;
  for (const quality of [0.82, 0.68, 0.54, 0.4, 0.28]) {
    const dataUrl = output.toDataURL('image/jpeg', quality);
    const encodedLength = dataUrl.length - dataUrl.indexOf(',') - 1;
    const paddingBytes = dataUrl.endsWith('==') ? 2 : dataUrl.endsWith('=') ? 1 : 0;
    if (dataUrl.startsWith('data:image/jpeg;base64,') && encodedLength * 0.75 - paddingBytes <= maxBytes) {
      result = { dataUrl, width: outWidth, height: outHeight, format: 'image/jpeg' };
      break;
    }
  }
  output.width = output.height = 1;
  if (!result) throw new Error('Handwritten answer is too large to send. Keep the original writing and shorten the answer.');
  return result;
}
