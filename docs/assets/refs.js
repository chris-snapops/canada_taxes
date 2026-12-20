// Shared behaviour for summary pages and source copies.
// 1. Adds a "#" anchor link to every heading that has an id.
// 2. Runs the topics sidebar: collapse to icons on wide screens (remembered),
//    and the drawer on narrow screens.
// 3. Tables: wide ones scroll inside their own box; header rows stay in view.
//    On phones (640px and narrower) each row shows as a card instead.
// 4. For reference tags (<a class="ref">), shows a preview of the local source
//    copy, scrolled to the cited section, on mouse hover or keyboard focus
//    (Escape closes it). It opens above the tag when there is no room below.
//    Clicking opens the source in a new tab. Touch screens skip the preview.
// 5. On the live site (taxes.snappeas.ca), drops ".html" from internal links,
//    since GitHub Pages serves pages without it. Local copies keep ".html".
// 6. Links to other sites always open in a new tab.
// 7. Chart or table switches (.view-toggle) show one view at a time.
(function () {
  'use strict';

  var LIVE_HOST = 'taxes.snappeas.ca';

  function cleanLinks() {
    if (location.hostname !== LIVE_HOST) return;
    document.querySelectorAll('a[href]').forEach(function (a) {
      var url = new URL(a.href);
      if (url.origin !== location.origin) return;
      var path = url.pathname;
      if (/\/index\.html$/.test(path)) path = path.slice(0, -'index.html'.length);
      else if (/\.html$/.test(path)) path = path.slice(0, -'.html'.length);
      else return;
      a.href = path + url.search + url.hash;
    });
  }

  function externalLinksInNewTab() {
    document.querySelectorAll('a[href]').forEach(function (a) {
      var url = new URL(a.href);
      if (url.protocol !== 'http:' && url.protocol !== 'https:') return;
      if (url.origin === location.origin) return;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    });
  }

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

  function setupSidebar() {
    var root = document.documentElement;
    var sidebar = document.getElementById('sidebar');
    if (!sidebar) return;
    var openBtn = document.querySelector('.sidebar-open');
    var closeBtn = sidebar.querySelector('.sidebar-close');
    var collapseBtn = sidebar.querySelector('.sidebar-collapse');
    var backdrop = document.querySelector('.sidebar-backdrop');

    function setCollapseLabel() {
      var collapsed = root.classList.contains('sidebar-collapsed');
      var label = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
      collapseBtn.title = label;
      collapseBtn.setAttribute('aria-label', label);
      collapseBtn.querySelector('span').textContent = collapsed ? 'Expand' : 'Collapse';
    }
    if (collapseBtn) {
      setCollapseLabel();
      collapseBtn.addEventListener('click', function () {
        var collapsed = root.classList.toggle('sidebar-collapsed');
        try { localStorage.setItem('sidebarCollapsed', collapsed ? '1' : '0'); } catch (e) { /* convenience only */ }
        setCollapseLabel();
      });
    }

    function setOpen(open) {
      root.classList.toggle('sidebar-open', open);
      if (backdrop) backdrop.hidden = !open;
      if (openBtn) openBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open && closeBtn) closeBtn.focus();
      else if (!open && openBtn && sidebar.contains(document.activeElement)) openBtn.focus();
    }
    if (openBtn) openBtn.addEventListener('click', function () { setOpen(true); });

    // Phones: a header bar across the top holds the menu button and the page
    // title. It shows at the top of the page, slides away while the reader
    // scrolls down, and comes back as soon as they scroll up.
    if (openBtn) {
      var bar = document.createElement('header');
      bar.className = 'topbar show';
      var menu = document.createElement('button');
      menu.type = 'button';
      menu.className = 'topbar-menu';
      menu.setAttribute('aria-label', 'Show topics');
      menu.setAttribute('aria-controls', 'sidebar');
      var icon = openBtn.querySelector('svg');
      if (icon) menu.appendChild(icon.cloneNode(true));
      var h1 = document.querySelector('h1');
      var title = document.createElement('span');
      title.className = 'topbar-title';
      title.textContent = h1 ? h1.textContent.trim() : document.title;
      bar.appendChild(menu);
      bar.appendChild(title);
      document.body.insertBefore(bar, document.body.firstChild);
      root.classList.add('has-topbar');
      menu.addEventListener('click', function () { setOpen(true); });
      var lastY = window.scrollY;
      window.addEventListener('scroll', function () {
        var y = window.scrollY;
        var dy = y - lastY;
        if (y <= bar.offsetHeight) { bar.classList.add('show'); lastY = y; return; }
        if (Math.abs(dy) < 6) return;
        bar.classList.toggle('show', dy < 0);
        lastY = y;
      }, { passive: true });
    }
    if (closeBtn) closeBtn.addEventListener('click', function () { setOpen(false); });
    if (backdrop) backdrop.addEventListener('click', function () { setOpen(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && root.classList.contains('sidebar-open')) setOpen(false);
    });

    // Keep the current page in view in a long list.
    var list = sidebar.querySelector('.sidebar-items');
    var active = sidebar.querySelector('.nav-item.active');
    if (list && active && active.offsetTop + active.offsetHeight > list.clientHeight) {
      list.scrollTop = active.offsetTop - list.clientHeight / 2;
    }
  }

  // Tables: wrap each one so a wide table scrolls inside its own box instead of
  // widening the page, and keep its header row (and the current group row, such
  // as "Ontario") stuck to the top of the screen while scrolling through it.
  // A table that fits stays in the page's own scroll, so its header sticks to
  // the window. One that is too wide scrolls in a box of at most 80% of the
  // screen height, and its header sticks to the top of that box.
  // On phones (CARDS_MEDIA) each table row is shown as a card: the row's first
  // cell is the card title, and every other cell is a "label  value" line, the
  // label being that column's header. Here each cell gets its column header in
  // data-label (headers spanning rows or columns are joined), empty cells get
  // .empty so the card can skip them, and the table gets .cards. Tables with no
  // header row (no thead, and a first row that is not all th) stay tables.
  var CARDS_MEDIA = '(max-width: 640px)';
  function cardsOn() {
    return !!(window.matchMedia && window.matchMedia(CARDS_MEDIA).matches);
  }
  // Lays rows out as a grid, so rowspan and colspan land in the right columns.
  // Calls fn(cell, firstColumn, columnCount) for each cell.
  function eachCell(rows, fn) {
    var taken = [];
    for (var r = 0; r < rows.length; r++) {
      var c = 0;
      var cells = rows[r].children;
      for (var i = 0; i < cells.length; i++) {
        var cell = cells[i];
        while (taken[r] && taken[r][c]) c++;
        var span = Math.max(1, cell.colSpan || 1);
        var down = Math.max(1, cell.rowSpan || 1);
        for (var dr = 0; dr < down; dr++) {
          taken[r + dr] = taken[r + dr] || [];
          for (var dc = 0; dc < span; dc++) taken[r + dr][c + dc] = true;
        }
        fn(cell, c, span);
        c += span;
      }
    }
  }
  function labelCells(t) {
    var headRows = t.tHead ? Array.prototype.slice.call(t.tHead.rows) : [];
    var bodyRows = [];
    Array.prototype.forEach.call(t.tBodies, function (b) {
      Array.prototype.forEach.call(b.rows, function (tr) { bodyRows.push(tr); });
    });
    if (!headRows.length && bodyRows.length) {
      var first = bodyRows[0];
      var allTh = first.children.length > 1 && Array.prototype.every.call(first.children, function (c) { return c.tagName === 'TH'; });
      if (!allTh) return;
      first.classList.add('card-head');
      headRows = [bodyRows.shift()];
    }
    if (!headRows.length) return;
    var labels = [];
    eachCell(headRows, function (cell, c, span) {
      var text = cell.textContent.replace(/\s+/g, ' ').trim();
      if (!text) return;
      for (var k = c; k < c + span; k++) {
        labels[k] = labels[k] || [];
        if (labels[k].indexOf(text) < 0) labels[k].push(text);
      }
    });
    var rows = bodyRows.filter(function (tr) { return !tr.classList.contains('group'); });
    eachCell(rows, function (cell, c) {
      cell.setAttribute('data-label', (labels[c] || []).join(', '));
      // Keep the cell's content in one box, so text plus a reference tag stays
      // together in card view.
      if (!(cell.children.length === 1 && cell.firstElementChild.classList.contains('cell-v') && cell.childNodes.length === 1)) {
        var v = document.createElement('span');
        v.className = 'cell-v';
        while (cell.firstChild) v.appendChild(cell.firstChild);
        cell.appendChild(v);
      }
      if (!cell.textContent.trim() && !cell.querySelector('img, svg')) cell.classList.add('empty');
    });
    t.classList.add('cards');
  }

  function setupTables() {
    var wraps = [];
    document.querySelectorAll('table').forEach(function (t) {
      var w = t.parentNode;
      if (!(w.classList && w.classList.contains('table-wrap'))) {
        w = document.createElement('div');
        w.className = 'table-wrap';
        t.parentNode.insertBefore(w, t);
        w.appendChild(t);
      }
      // A body row that is a single heading cell across the table is a group row.
      t.querySelectorAll('tbody > tr').forEach(function (tr) {
        if (tr.children.length === 1 && tr.children[0].tagName === 'TH' && tr.children[0].colSpan > 1) {
          tr.classList.add('group');
        }
      });
      labelCells(t);
      wraps.push(w);
    });
    // Let a table that wants more room than the text column grow into the free
    // space beside it: centred on the column where possible, never under the
    // sidebar or past the window edge, and no wider than its content needs
    // (or 70rem). Small tables keep the column width.
    function widen(w) {
      var t = w.firstElementChild;
      w.style.width = '';
      w.style.marginLeft = '';
      var col = w.getBoundingClientRect();
      if (!col.width) return;
      var vw = document.documentElement.clientWidth;
      var rem = parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;
      var L = rem, R = vw - rem;
      var sb = document.getElementById('sidebar');
      if (sb) {
        var sr = sb.getBoundingClientRect();
        if (sr.right > 0 && sr.left < vw / 2) L = Math.max(L, sr.right + 1.5 * rem);
      }
      // The width the table would like: its content laid out with room to spare.
      w.style.width = '9999px';
      t.style.width = 'auto';
      var want = t.getBoundingClientRect().width;
      t.style.width = '';
      w.style.width = '';
      var width = Math.min(want, R - L, 70 * rem);
      if (width <= col.width + 1) return;
      var left = col.left + (col.width - width) / 2;
      left = Math.max(L, Math.min(left, R - width));
      w.style.width = width + 'px';
      w.style.marginLeft = (left - col.left) + 'px';
    }

    function fit() {
      if (cardsOn()) {
        // Cards stack in the text column: no widening, no inner scroll box.
        wraps.forEach(function (w) {
          w.style.width = '';
          w.style.marginLeft = '';
          w.classList.remove('scrolls');
        });
        return;
      }
      wraps.forEach(widen);
      wraps.forEach(function (w) {
        var t = w.firstElementChild;
        w.classList.toggle('scrolls', t.scrollWidth > w.clientWidth + 1);
        var head = t.tHead;
        // Exact (fractional) height, less 1px so the group row tucks under the
        // header instead of leaving a hairline gap at some zoom levels.
        var h = head ? head.getBoundingClientRect().height : 0;
        t.style.setProperty('--head-h', Math.max(0, h - 1) + 'px');
      });
    }
    // Browsers keep a stuck table row in place until the table ends, so the next
    // group row would slide over it. Instead, as the next one arrives, move the
    // stuck one up by the same amount, and hide it once it is fully pushed out.
    function push() {
      var cards = cardsOn();
      wraps.forEach(function (w) {
        var cells = w.querySelectorAll('tr.group > th');
        if (cards) {
          // Group rows do not stick in card view.
          for (var j = 0; j < cells.length; j++) {
            cells[j]._dy = 0;
            cells[j].style.transform = '';
            cells[j].style.visibility = '';
          }
          return;
        }
        for (var i = 0; i < cells.length; i++) {
          var g = cells[i];
          var dy = 0;
          if (i + 1 < cells.length) {
            var n = cells[i + 1];
            var r = g.getBoundingClientRect();
            var top = r.top - (g._dy || 0);
            var nextTop = n.getBoundingClientRect().top - (n._dy || 0);
            dy = Math.min(0, nextTop - (top + r.height));
          }
          if (dy !== (g._dy || 0)) {
            g._dy = dy;
            g.style.transform = dy ? 'translateY(' + dy + 'px)' : '';
          }
          var r2 = g.getBoundingClientRect();
          g.style.visibility = (dy && -dy >= r2.height - 1) ? 'hidden' : '';
        }
      });
    }
    var queued = false;
    function schedule() {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; push(); });
    }

    fit();
    push();
    window.addEventListener('resize', function () { fit(); schedule(); });
    // Collapsing or expanding the sidebar changes the room beside the column.
    var sidebar = document.getElementById('sidebar');
    if (sidebar) sidebar.addEventListener('transitionend', function (e) {
      if (e.target === sidebar) { fit(); schedule(); }
    });
    window.addEventListener('scroll', schedule, { passive: true });
    wraps.forEach(function (w) { w.addEventListener('scroll', schedule, { passive: true }); });
    // Web fonts or zoom can change the header height after the first pass.
    window.addEventListener('load', fit);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  }

  function setupRefPreviews() {
    var refs = document.querySelectorAll('a.ref');
    if (!refs.length) return;
    // Touch screens have no hover: a tap simply opens the source.
    var canHover = window.matchMedia && window.matchMedia('(hover: hover)').matches;

    var preview = null;
    var owner = null;
    var showTimer = null;
    var hideTimer = null;

    function remove() {
      if (preview) { preview.remove(); preview = null; }
      if (owner) { owner.removeAttribute('aria-describedby'); owner = null; }
    }

    function hide(now) {
      clearTimeout(showTimer);
      clearTimeout(hideTimer);
      if (now === true) remove();
      else hideTimer = setTimeout(remove, 200);
    }

    // Scroll only the preview frame to the cited section. Loading the frame
    // with a #fragment would make the browser scroll the main page as well.
    function scrollFrame(frame, hash) {
      if (!hash) return;
      try {
        var doc = frame.contentDocument;
        var id = decodeURIComponent(hash.slice(1));
        var el = doc.getElementById(id);
        if (!el) return;
        frame.contentWindow.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + frame.contentWindow.scrollY - 8));
        el.classList.add('cited');
      } catch (e) { /* cross-origin or file:// in some browsers: show the top */ }
    }

    function place(link) {
      var r = link.getBoundingClientRect();
      var vw = document.documentElement.clientWidth;
      var vh = window.innerHeight;
      var h = preview.offsetHeight;
      var w = preview.offsetWidth;
      var below = vh - r.bottom;
      var top = (below < h + 12 && r.top > below) ? r.top - h - 6 : r.bottom + 6;
      top = Math.max(8, Math.min(top, vh - h - 8));
      var left = Math.max(8, Math.min(r.left, vw - w - 8));
      preview.style.top = (window.scrollY + top) + 'px';
      preview.style.left = (window.scrollX + left) + 'px';
    }

    function show(link) {
      clearTimeout(hideTimer);
      remove();
      preview = document.createElement('div');
      preview.className = 'ref-preview';
      preview.id = 'ref-preview';
      preview.setAttribute('role', 'tooltip');
      var frame = document.createElement('iframe');
      var url = link.href.split('#');
      frame.title = 'Source preview';
      frame.tabIndex = -1;
      frame.addEventListener('load', function () { scrollFrame(frame, url[1] ? '#' + url[1] : ''); });
      frame.src = url[0];
      preview.appendChild(frame);
      document.body.appendChild(preview);
      owner = link;
      link.setAttribute('aria-describedby', 'ref-preview');
      place(link);

      preview.addEventListener('mouseenter', function () { clearTimeout(hideTimer); });
      preview.addEventListener('mouseleave', hide);
    }

    function soon(link) {
      clearTimeout(hideTimer);
      clearTimeout(showTimer);
      showTimer = setTimeout(function () { show(link); }, 250);
    }

    refs.forEach(function (link) {
      link.target = '_blank';
      link.rel = 'noopener';
      // No title attribute: the browser's own tooltip would cover the preview.
      link.removeAttribute('title');
      if (!link.hasAttribute('aria-label')) {
        link.setAttribute('aria-label', 'Source ' + link.textContent.replace(/[\[\]]/g, '') + ' (opens in a new tab)');
      }
      if (canHover) {
        link.addEventListener('mouseenter', function () { soon(link); });
        link.addEventListener('mouseleave', hide);
      }
      link.addEventListener('focus', function () { if (link.matches(':focus-visible')) soon(link); });
      link.addEventListener('blur', function () { hide(); });
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && preview) hide(true);
    });
    window.addEventListener('resize', function () { hide(true); });
  }

  // Chart or table switch: buttons with data-view="chart" or "table" inside a
  // .view-toggle show the matching [data-view-pane] blocks on the page and hide
  // the others. The choice is remembered for the session.
  function setupViewToggles() {
    var toggles = document.querySelectorAll('.view-toggle');
    if (!toggles.length) return;
    var key = 'view:' + location.pathname;
    function choose(view) {
      document.querySelectorAll('[data-view-pane]').forEach(function (p) {
        p.hidden = p.getAttribute('data-view-pane') !== view;
      });
      document.querySelectorAll('.view-toggle button[data-view]').forEach(function (b) {
        b.setAttribute('aria-pressed', b.getAttribute('data-view') === view ? 'true' : 'false');
      });
      try { sessionStorage.setItem(key, view); } catch (e) {}
    }
    toggles.forEach(function (g) {
      g.addEventListener('click', function (e) {
        var b = e.target.closest('button[data-view]');
        if (!b) return;
        // Switching changes the height of the views above this switch too, so
        // keep the clicked switch where it was on screen instead of letting
        // the page jump.
        var root = document.documentElement;
        // The browser's own scroll anchoring would correct a second time.
        root.style.overflowAnchor = 'none';
        var before = g.getBoundingClientRect().top;
        choose(b.getAttribute('data-view'));
        // Tables measured while hidden need sizing again (widening, sticky rows).
        window.dispatchEvent(new Event('resize'));
        var shift = g.getBoundingClientRect().top - before;
        if (shift) window.scrollBy(0, shift);
        requestAnimationFrame(function () { root.style.overflowAnchor = ''; });
      });
    });
    var saved = null;
    try { saved = sessionStorage.getItem(key); } catch (e) {}
    var first = document.querySelector('.view-toggle button[data-view]');
    choose(saved || (first && first.getAttribute('data-view')));
  }

  document.addEventListener('DOMContentLoaded', function () {
    cleanLinks();
    externalLinksInNewTab();
    addHeadingAnchors();
    setupSidebar();
    setupViewToggles();
    setupTables();
    setupRefPreviews();
  });
})();
