// The parts of .assetsignore that apply under /data/: exact paths, dir/* and dir/,
// with ! exceptions, last match wins (the forms the file uses there). Returns a test
// for a path relative to data/: true when Cloudflare publishes it.
export function publishedFilter(text) {
  const rules = text.split('\n').map(line => line.trim()).filter(line => line && !line.startsWith('#'))
    .map(line => ({ negate: line.startsWith('!'), pattern: line.replace(/^!/, '') }))
    .filter(rule => rule.pattern.startsWith('/data/'));
  for (const { pattern } of rules) {
    if (/[*?[]/.test(pattern.replace(/\/\*$/, ''))) throw new Error(`.assetsignore pattern not understood by tools/perf/assets-ignore.mjs: ${pattern}`);
  }
  const matches = (pattern, path) => {
    // dir/* names every entry of dir, and an excluded folder hides all it holds.
    if (pattern.endsWith('/*')) return path.startsWith(pattern.slice(0, -1));
    if (pattern.endsWith('/')) return path.startsWith(pattern);
    return path === pattern || path.startsWith(`${pattern}/`);
  };
  return (dataPath) => {
    const path = `/data/${dataPath}`;
    let excluded = false;
    for (const rule of rules) if (matches(rule.pattern, path)) excluded = !rule.negate;
    return !excluded;
  };
}
