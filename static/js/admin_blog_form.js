/**
 * CuraSuite admin — blog post form (templates/admin_panel/blogs/form.html).
 *
 * 1. Auto-fill: the featured-image alt text and the OG title follow the post title
 *    until someone types their own value into them.
 * 2. Autosave: the whole form (including the rich-text content) is saved to this
 *    browser's localStorage every couple of seconds, so closing the page by mistake
 *    loses nothing. Reopening the page offers to restore the unsaved changes.
 */
'use strict';

(function () {
  const form = document.getElementById('blog-form');
  if (!form) return;

  // ── 1. Auto-fill alt text and OG title from the post title ──────────────────
  const title = document.getElementById('post-title');
  const followers = [
    { el: document.getElementById('featured_image_alt'), max: 200 },
    { el: document.getElementById('seo-og-title'), max: 100 },
  ].filter((f) => f.el);

  function syncFollowers() {
    followers.forEach(({ el, max }) => {
      if (el.dataset.auto === '1') el.value = title.value.slice(0, max);
    });
  }

  if (title) {
    followers.forEach(({ el, max }) => {
      // Follow the title while the field is empty or still matches it.
      const linked = () => el.value === '' || el.value === title.value.slice(0, max);
      el.dataset.auto = linked() ? '1' : '0';
      el.addEventListener('input', () => { el.dataset.auto = linked() ? '1' : '0'; });
    });
    title.addEventListener('input', syncFollowers);
    syncFollowers();
  }

  // ── 2. Autosave to localStorage ─────────────────────────────────────────────
  const KEY = form.dataset.draftKey;
  const EDITOR_ID = 'content-editor';
  const SKIP = new Set(['csrfmiddlewaretoken', 'action']);
  const banner = document.getElementById('draft-restore');
  const status = document.getElementById('autosave-status');
  let baseline = null;
  let submitting = false;
  let snapshotting = false;  // new FormData(form) fires 'formdata' too — not a submit

  const editor = () => (window.tinymce ? window.tinymce.get(EDITOR_ID) : null);

  function readDraft(key) {
    try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) { return null; }
  }
  function writeDraft(key, draft) {
    try { localStorage.setItem(key, JSON.stringify(draft)); return true; } catch (e) { return false; }
  }

  // Every named field except files/csrf, with the live editor HTML for the content.
  function snapshot() {
    const entries = [];
    snapshotting = true;
    let fd;
    try { fd = new FormData(form); } finally { snapshotting = false; }
    fd.forEach((value, name) => {
      if (SKIP.has(name) || typeof value !== 'string') return;
      entries.push([name, value]);
    });
    const ed = editor();
    if (ed && ed.initialized) {
      const i = entries.findIndex(([n]) => n === 'content');
      const html = ed.getContent();
      if (i >= 0) entries[i][1] = html; else entries.push(['content', html]);
    }
    return JSON.stringify(entries);
  }

  function restore(data) {
    const entries = JSON.parse(data);
    const values = {};
    entries.forEach(([n, v]) => { (values[n] = values[n] || []).push(v); });
    Array.from(form.elements).forEach((el) => {
      if (!el.name || SKIP.has(el.name) || el.type === 'file') return;
      const v = values[el.name] || [];
      if (el.type === 'checkbox' || el.type === 'radio') el.checked = v.includes(el.value);
      else if (el.name === 'content') {
        const ed = editor();
        if (ed) { ed.setContent(v[0] || ''); ed.save(); } else el.value = v[0] || '';
      } else if (v.length) el.value = v[0];
      el.dispatchEvent(new Event('input', { bubbles: true }));
    });
  }

  function timeLabel(ts) {
    const d = new Date(ts);
    const today = new Date().toDateString() === d.toDateString();
    return (today ? 'today at ' : d.toLocaleDateString() + ' at ') +
      d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  function saveNow(extra) {
    if (baseline === null) return;
    const data = snapshot();
    if (data === baseline && !(extra && extra.submitted)) {
      localStorage.removeItem(KEY);
      return;
    }
    const prev = readDraft(KEY);
    if (!extra && prev && prev.data === data) return;
    const draft = Object.assign({ data, savedAt: Date.now(), title: title ? title.value : '' }, extra || {});
    if (writeDraft(KEY, draft) && status && !extra) {
      status.textContent = 'Autosaved in this browser · ' + timeLabel(draft.savedAt).replace('today at ', '');
    }
  }

  function start() {
    baseline = snapshot();
    const currentTitle = title ? title.value : '';

    // A post just created from the "new" draft: that draft has done its job.
    if (KEY !== 'cs-blog-draft:new') {
      const fresh = readDraft('cs-blog-draft:new');
      if (fresh && fresh.submitted && fresh.title === currentTitle) localStorage.removeItem('cs-blog-draft:new');
    }

    const draft = readDraft(KEY);
    if (draft) {
      const savedOk = draft.submitted && draft.title === currentTitle;
      if (draft.data === baseline || savedOk) {
        localStorage.removeItem(KEY);
      } else if (banner) {
        banner.querySelector('[data-draft-when]').textContent = timeLabel(draft.savedAt);
        banner.style.display = '';
        banner.querySelector('[data-draft-restore]').addEventListener('click', () => {
          restore(draft.data);
          banner.style.display = 'none';
          if (status) status.textContent = 'Unsaved changes restored — remember to save.';
        });
        banner.querySelector('[data-draft-discard]').addEventListener('click', () => {
          localStorage.removeItem(KEY);
          banner.style.display = 'none';
        });
      }
    }

    setInterval(() => { if (!submitting) saveNow(); }, 2000);
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden' && !submitting) saveNow();
    });
  }

  // Save Draft submits normally; Publish/Unpublish call form.submit(), which skips
  // the submit event but still fires formdata — so listen for both.
  function onSubmit() {
    if (submitting || snapshotting) return;
    submitting = true;
    saveNow({ submitted: true });
  }
  form.addEventListener('submit', onSubmit);
  form.addEventListener('formdata', onSubmit);

  // The browser's own "leave site?" prompt if there are unsaved edits.
  window.addEventListener('beforeunload', (e) => {
    if (submitting || baseline === null) return;
    saveNow();
    if (snapshot() !== baseline) { e.preventDefault(); e.returnValue = ''; }
  });

  // Wait for TinyMCE so the baseline includes its normalised HTML.
  let waited = 0;
  (function waitForEditor() {
    const ed = editor();
    if ((ed && ed.initialized) || waited > 10000) { start(); return; }
    waited += 150;
    setTimeout(waitForEditor, 150);
  })();
})();
