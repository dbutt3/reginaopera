/* /static/include.js
 *
 * Shell loader for reginaopera.org
 *  - Injects shared partials: utility bar, header, footer
 *  - Injects the page fragment from /pages/<name>.htm into #content
 *  - Updates document.title from the fragment
 *  - Marks the active nav link with .is-active + aria-current="page"
 *  - Optionally intercepts in-shell link clicks for instant navigation
 *
 * Usage:  /index.htm?page=season     (defaults to "home")
 */

(function () {
  'use strict';

  const DEFAULT_PAGE = 'home';
  const SITE_NAME    = 'Regina Opera Company';

  // Set to false if you ever want plain full-page reloads on nav clicks.
  const INTERCEPT_NAV = true;

  const PARTIALS = {
    'utility-bar': '/partials/utility-bar.html',
    'site-header': '/partials/header.html',
    'site-footer': '/partials/footer.html'
  };

  let contentEl; // resolved in init()

  /* ---------- helpers ---------- */

  async function fetchText(url) {
    const res = await fetch(url, { credentials: 'same-origin' });
    if (!res.ok) {
      const err = new Error(`${res.status} ${res.statusText} — ${url}`);
      err.status = res.status;
      throw err;
    }
    return res.text();
  }

  function getPageFromURL() {
    const raw = (new URLSearchParams(location.search).get('page') || DEFAULT_PAGE).trim();
    // allow letters, digits, dash, underscore only — blocks ../ and friends
    return /^[A-Za-z0-9_-]+$/.test(raw) ? raw : DEFAULT_PAGE;
  }

  function setPageTitle(root) {
    const meta   = root.querySelector('meta[name="page-title"]');
    const dataEl = root.querySelector('[data-page-title]');
    const h1     = root.querySelector('h1');
    const t =
      (meta   && meta.getAttribute('content'))      ||
      (dataEl && dataEl.getAttribute('data-page-title')) ||
      (h1     && h1.textContent.trim());

    document.title = t ? `${t} | ${SITE_NAME}` : SITE_NAME;
  }

  function highlightActiveNav(pageName) {
    const header = document.getElementById('site-header');
    if (!header) return;

    header.querySelectorAll('a[href]').forEach(a => {
      let url;
      try { url = new URL(a.getAttribute('href'), location.href); }
      catch { return; }

      const isActive =
        url.pathname === location.pathname &&
        url.searchParams.get('page') === pageName;

      a.classList.toggle('is-active', isActive);
      if (isActive) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    });
  }

  function showError(pageName, err) {
    console.error(err);
    contentEl.innerHTML =
      '<div class="shell-error" role="alert">' +
        '<h2>' + (err && err.status === 404 ? 'Page not found' : 'Something went wrong') + '</h2>' +
        '<p>' +
          (err && err.status === 404
            ? 'We couldn’t find a page called “' + pageName + '”.'
            : 'The page could not be loaded. Please try again.') +
        '</p>' +
        '<p><a href="/index.htm?page=' + DEFAULT_PAGE + '">Return to the home page</a></p>' +
      '</div>';
    highlightActiveNav(pageName);
  }

  /* ---------- page loading ---------- */

  async function loadPage(pageName, { updateHistory = false } = {}) {
    try {
      const html = await fetchText('/pages/' + pageName + '.htm');
      contentEl.innerHTML = html;

      setPageTitle(contentEl);
      highlightActiveNav(pageName);

      if (updateHistory) {
        const url = new URL(location.href);
        url.searchParams.set('page', pageName);
        history.pushState({ page: pageName }, '', url.href);
      }

      // Honour a #hash after content is in place, else jump to top.
      const hash = location.hash.slice(1);
      if (hash) {
        const target = document.getElementById(hash);
        if (target) { target.scrollIntoView(); }
        else { window.scrollTo(0, 0); }
      } else {
        window.scrollTo(0, 0);
      }

      document.dispatchEvent(new CustomEvent('page:loaded', {
        detail: { page: pageName }
      }));
    } catch (err) {
      showError(pageName, err);
    }
  }

  async function loadPartials() {
    await Promise.all(
      Object.entries(PARTIALS).map(async ([id, url]) => {
        const el = document.getElementById(id);
        if (!el) return;
        try { el.innerHTML = await fetchText(url); }
        catch (err) { console.error('Partial failed:', url, err); }
      })
    );
  }

  /* ---------- optional client-side navigation ---------- */

  function setupLinkInterception() {
    if (!INTERCEPT_NAV) return;

    document.addEventListener('click', (e) => {
      if (e.defaultPrevented || e.button !== 0) return;
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;

      const a = e.target.closest('a');
      if (!a || a.target === '_blank' || a.hasAttribute('download')) return;

      let url;
      try { url = new URL(a.getAttribute('href'), location.href); }
      catch { return; }

      if (url.origin !== location.origin) return;
      if (url.pathname !== location.pathname) return; // only within the shell

      const page = url.searchParams.get('page');
      if (!page || !/^[A-Za-z0-9_-]+$/.test(page)) return;
      if (page === getPageFromURL() && !url.hash) return;

      e.preventDefault();

      // Same-page anchor link → just scroll + update history
      if (url.hash) {
        const target = document.getElementById(url.hash.slice(1));
        if (target) {
          target.scrollIntoView();
          history.pushState({ page }, '', url.href);
          return;
        }
      }

      loadPage(page, { updateHistory: true });
    });

    window.addEventListener('popstate', (e) => {
      const page = (e.state && e.state.page) || getPageFromURL();
      loadPage(page);
    });
  }

  /* ---------- boot ---------- */

  async function init() {
    contentEl = document.getElementById('content');
    if (!contentEl) {
      console.error('#content element not found — is include.js running on the shell page?');
      return;
    }

    await loadPartials();
    await loadPage(getPageFromURL());
    setupLinkInterception();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
