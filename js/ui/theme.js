// Light / dark theme. The preference ('light' | 'dark' | 'system') is a per-device
// convenience kept in localStorage; index.html applies it before first paint.

import { APP } from '../config/app.config.js';

const KEY = `${APP.storageNamespace}:theme`;
const systemDark = matchMedia('(prefers-color-scheme: dark)');

export function getThemePreference() {
  try {
    return localStorage.getItem(KEY) || 'system';
  } catch {
    return 'system';
  }
}

export const activeTheme = () => document.documentElement.dataset.theme || 'light';

export function applyTheme(preference = getThemePreference()) {
  const dark = preference === 'dark' || (preference === 'system' && systemDark.matches);
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
}

export function setThemePreference(preference) {
  try {
    localStorage.setItem(KEY, preference);
  } catch {
    /* the theme still applies for this visit */
  }
  applyTheme(preference);
}

export const toggleTheme = () => setThemePreference(activeTheme() === 'dark' ? 'light' : 'dark');

systemDark.addEventListener('change', () => {
  if (getThemePreference() === 'system') applyTheme('system');
});

// ── other display settings (per device, like the theme) ──
// 'flat'            → cards sit straight instead of tilted
// 'large'           → larger text for questions and mark schemes
// 'right-questions' → question on the right, answer box on the left (left-handed stylus)
const DISPLAY_KEYS = {
  flat: `${APP.storageNamespace}:flat`,
  large: `${APP.storageNamespace}:large`,
  'right-questions': `${APP.storageNamespace}:right-questions`,
};

export function getDisplayPref(name) {
  try {
    return localStorage.getItem(DISPLAY_KEYS[name]) === '1';
  } catch {
    return false;
  }
}

export function setDisplayPref(name, on) {
  try {
    localStorage.setItem(DISPLAY_KEYS[name], on ? '1' : '0');
  } catch {
    /* still applies for this visit */
  }
  document.documentElement.toggleAttribute(`data-${name}`, on);
}
