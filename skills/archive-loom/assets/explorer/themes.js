/* Appearance only: no player render, library write, fetch or route change. */
(function (root) {
'use strict';
const THEMES = ['threadspace', 'lightfield', 'monolith'];
function validTheme(value) { return THEMES.includes(value) ? value : 'threadspace'; }
function preferenceKey(archiveId) { return 'archive-loom:theme:v1:' + String(archiveId || 'offline'); }
const API = {THEMES, validTheme, preferenceKey};
if (typeof module !== 'undefined' && module.exports) module.exports = API;
if (!root.document) return;
const picker = root.document.getElementById('theme-choice');
const label = root.document.getElementById('theme-name');
const status = root.document.getElementById('theme-status');
const key = preferenceKey(root.ARCHIVE_LOOM?.archive_id || root.ARCHIVE_LOOM?.name);
function applyTheme(value, persist = true) {
  const theme = validTheme(value);
  root.document.body.dataset.theme = theme;
  if (picker) picker.value = theme;
  if (label) label.textContent = theme.toUpperCase();
  if (persist) {
    try { root.localStorage.setItem(key, theme); if (status) status.textContent = 'Theme saved in this browser.'; }
    catch (_) { if (status) status.textContent = 'Theme applied for this visit. Browser saving is unavailable.'; }
  }
  return theme;
}
let saved = null;
try { saved = root.localStorage.getItem(key); } catch (_) {}
const requested = new URLSearchParams(root.location?.search||'').get('theme');
applyTheme(THEMES.includes(requested)?requested:saved, THEMES.includes(requested));
if (picker) picker.addEventListener('change', event => applyTheme(event.target.value));
root.ArchiveLoomThemes = {...API, applyTheme};
})(typeof window !== 'undefined' ? window : globalThis);
