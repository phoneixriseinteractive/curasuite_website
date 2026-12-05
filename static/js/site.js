/**
 * CuraSuite — public-site interactions (2026 redesign).
 *
 * Loaded (deferred) BEFORE Alpine so the Alpine.data() components below are
 * registered on `alpine:init`. Everything else is plain DOM + IntersectionObserver.
 * All motion respects prefers-reduced-motion.
 */
'use strict';

(function () {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Runs `cb(el)` once when `el` scrolls into view.
  function onceVisible(els, cb, threshold) {
    if (!('IntersectionObserver' in window)) { els.forEach(cb); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) { io.unobserve(e.target); cb(e.target); }
      });
    }, { threshold: threshold || 0.18, rootMargin: '0px 0px -40px 0px' });
    els.forEach((el) => io.observe(el));
  }

  // ── Alpine components ─────────────────────────────────────────────────────
  document.addEventListener('alpine:init', () => {
    /**
     * Auto-advancing sequence, used by the screen-tour player and the animated
     * user journeys. Starts when scrolled into view, pauses on hover/focus or
     * via the toggle, and loops.
     */
    window.Alpine.data('sequence', (count, ms) => ({
      i: 0,
      n: count,
      ms: ms || 4500,
      paused: false,
      hover: false,
      started: false,
      timer: null,
      init() {
        if (reduceMotion) { this.paused = true; this.started = true; return; }
        onceVisible([this.$el], () => { this.started = true; this.schedule(); }, 0.3);
      },
      schedule() {
        clearTimeout(this.timer);
        if (this.halted || this.n < 2) return;
        this.timer = setTimeout(() => { this.i = (this.i + 1) % this.n; this.schedule(); }, this.ms);
      },
      go(k) { this.i = k; this.schedule(); },
      toggle() { this.paused = !this.paused; this.schedule(); },
      hold(v) { this.hover = v; this.schedule(); },
      get halted() { return this.paused || this.hover || !this.started; },
      get progress() { return this.n > 1 ? this.i / (this.n - 1) : 1; },
    }));

    // Product tabs (CuraOS / CuraLabs) — remembers nothing, just switches.
    window.Alpine.data('tabs', (first) => ({ tab: first }));

    // Accordion: one item open at a time.
    window.Alpine.data('accordion', () => ({
      open: 0,
      toggle(k) { this.open = this.open === k ? -1 : k; },
    }));

    /**
     * Lead popup (templates/popups/lead_popup.html). Opens after `delay` seconds or on
     * exit intent; once closed it stays away for `days`, and never returns after a submit.
     */
    window.Alpine.data('leadPopup', (cfg) => ({
      open: false,
      step: 1,
      org: '',
      loc: '',
      done: false,
      armed: false,
      init() {
        let state = null;
        try { state = JSON.parse(localStorage.getItem('cs-lead-popup') || 'null'); } catch (e) { /* ignore */ }
        if (state && state.submitted) return;
        if (state && state.dismissed && Date.now() - state.dismissed < cfg.days * 864e5) return;
        this.armed = true;
        this.timer = setTimeout(() => this.show(), (cfg.delay || 0) * 1000);
        this.onExit = (e) => { if (!e.relatedTarget && e.clientY <= 0) this.show(); };
        document.addEventListener('mouseout', this.onExit);
      },
      show() {
        if (!this.armed || this.open) return;
        this.armed = false;
        clearTimeout(this.timer);
        document.removeEventListener('mouseout', this.onExit);
        this.open = true;
        document.documentElement.style.overflow = 'hidden';
        this.$nextTick(() => {
          const first = this.$refs.dialog && this.$refs.dialog.querySelector('.cs-popup__opt');
          if (first) first.focus();
        });
      },
      close() {
        this.open = false;
        document.documentElement.style.overflow = '';
        this.save(this.done ? { submitted: Date.now() } : { dismissed: Date.now() });
      },
      finish() { this.done = true; this.save({ submitted: Date.now() }); },
      save(v) { try { localStorage.setItem('cs-lead-popup', JSON.stringify(v)); } catch (e) { /* ignore */ } },
      pickOrg(id) { this.org = id; setTimeout(() => { this.step = 2; }, 180); },
      ctaFor(id) { return (cfg.ctas && cfg.ctas[id]) || 'Get my offer'; },
    }));

    // Dismissible top bar, remembered per announcement id.
    window.Alpine.data('topbar', (id) => ({
      show: true,
      init() {
        try { this.show = localStorage.getItem('cs-topbar') !== id; } catch (e) { /* private mode */ }
      },
      close() {
        this.show = false;
        try { localStorage.setItem('cs-topbar', id); } catch (e) { /* ignore */ }
      },
    }));
  });

  document.addEventListener('DOMContentLoaded', () => {
    document.documentElement.classList.remove('no-js');

    // ── Reveal on scroll ───────────────────────────────────────────────────
    const revealEls = Array.from(document.querySelectorAll('[data-reveal], .cs-steps, .cs-ai__card'));
    if (reduceMotion) revealEls.forEach((el) => el.classList.add('is-in'));
    else onceVisible(revealEls, (el) => el.classList.add('is-in'));

    // ── Count-up counters ──────────────────────────────────────────────────
    const counters = Array.from(document.querySelectorAll('[data-count]'));
    const fmt = (v, d) => v.toLocaleString('en-IN', { minimumFractionDigits: d, maximumFractionDigits: d });
    onceVisible(counters, (el) => {
      const target = parseFloat(el.dataset.count);
      const decimals = parseInt(el.dataset.decimals || '0', 10);
      if (reduceMotion) { el.textContent = fmt(target, decimals); return; }
      const start = performance.now();
      const dur = 1800;
      const tick = (now) => {
        const t = Math.min(1, (now - start) / dur);
        const eased = 1 - Math.pow(1 - t, 3);
        el.textContent = fmt(target * eased, decimals);
        if (t < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }, 0.4);

    // ── Rotating hero word ("clinic" → "hospital" → "lab") ─────────────────
    document.querySelectorAll('.cs-rotator[data-words]').forEach((el) => {
      const words = el.dataset.words.split('|');
      if (reduceMotion || words.length < 2) return;
      let k = 0;
      setInterval(() => {
        el.classList.add('is-out');
        setTimeout(() => {
          k = (k + 1) % words.length;
          el.textContent = words[k];
          el.classList.remove('is-out');
        }, 350);
      }, 2600);
    });

    // ── Crossfading hero screens ───────────────────────────────────────────
    document.querySelectorAll('.cs-screens').forEach((box) => {
      const imgs = box.querySelectorAll('img');
      if (reduceMotion || imgs.length < 2) return;
      let k = 0;
      setInterval(() => {
        imgs[k].classList.remove('is-on');
        k = (k + 1) % imgs.length;
        imgs[k].classList.add('is-on');
      }, 3800);
    });

    // ── Header shadow once the page scrolls ────────────────────────────────
    const header = document.getElementById('site-header');
    if (header) {
      const sync = () => header.classList.toggle('is-scrolled', window.scrollY > 8);
      sync();
      window.addEventListener('scroll', sync, { passive: true });
    }
  });
})();
