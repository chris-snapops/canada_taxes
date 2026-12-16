// Shared behaviour for summary pages and source copies.
// 1. Adds a "#" anchor link to every heading that has an id.
// 2. For reference tags (<a class="ref">), shows a hover preview of the local
//    source copy (scrolled to the cited section). Clicking opens it in a new tab.
(function () {
  'use strict';

  function addHeadingAnchors() {
    var headings = document.querySelectorAll('h1[id], h2[id], h3[id], h4[id], h5[id], h6[id]');
    headings.forEach(function (h) {
      if (h.querySelector('a.anchor')) return;
      var a = document.createElement('a');
      a.className = 'anchor';
      a.href = '#' + h.id;
      a.setAttribute('aria-label', 'Link to this section');
      a.textContent = '#';
      h.appendChild(a);
    });
  }

  function setupRefPreviews() {
    var refs = document.querySelectorAll('a.ref');
    if (!refs.length) return;

    var preview = null;
    var showTimer = null;
    var hideTimer = null;

    function hide() {
      clearTimeout(showTimer);
      hideTimer = setTimeout(function () {
        if (preview) { preview.remove(); preview = null; }
      }, 200);
    }

    function show(link) {
      clearTimeout(hideTimer);
      if (preview) preview.remove();
      preview = document.createElement('div');
      preview.className = 'ref-preview';
      var frame = document.createElement('iframe');
      frame.src = link.href;
      frame.title = 'Source preview';
      frame.loading = 'lazy';
      preview.appendChild(frame);
      document.body.appendChild(preview);

      var r = link.getBoundingClientRect();
      var top = window.scrollY + r.bottom + 6;
      var left = window.scrollX + r.left;
      var maxLeft = window.scrollX + document.documentElement.clientWidth - preview.offsetWidth - 8;
      preview.style.top = top + 'px';
      preview.style.left = Math.max(8, Math.min(left, maxLeft)) + 'px';

      preview.addEventListener('mouseenter', function () { clearTimeout(hideTimer); });
      preview.addEventListener('mouseleave', hide);
    }

    refs.forEach(function (link) {
      link.target = '_blank';
      link.rel = 'noopener';
      if (!link.title) link.title = 'Open source in a new tab';
      link.addEventListener('mouseenter', function () {
        clearTimeout(hideTimer);
        showTimer = setTimeout(function () { show(link); }, 250);
      });
      link.addEventListener('mouseleave', hide);
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    addHeadingAnchors();
    setupRefPreviews();
  });
})();
