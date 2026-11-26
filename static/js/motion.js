/* Scroll and pointer motion. Everything here is decoration. */
(function () {
  var doc = document.documentElement;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mouse = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var $ = function (q, root) { return Array.prototype.slice.call((root || document).querySelectorAll(q)); };
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var set = function (el, name, value) { el.style.setProperty(name, value); };

  /* Reveal on entry */
  var watched = $('[data-reveal], h2');
  if ('IntersectionObserver' in window) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting || entry.boundingClientRect.top < 0) {
          entry.target.classList.add('in');
          seen.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -5% 0px' });
    watched.forEach(function (el) { seen.observe(el); });
  } else {
    watched.forEach(function (el) { el.classList.add('in'); });
  }

  /* Scroll driven pieces */
  var header = document.querySelector('[data-header]');
  var float = document.querySelector('.wa-float');
  var footer = document.querySelector('.footer');
  var lit = $('[data-lit]').map(function (el) { return { el: el, words: $('.lw', el), at: -1 }; });
  var cards = $('[data-deck] .card');
  var counter = document.querySelector('[data-counter]');
  var drift = still ? [] : $('[data-speed]');
  var grow = still ? [] : $('[data-grow]');
  var skew = still ? null : document.querySelector('[data-marquee]');
  var bar = document.querySelector('.progress');
  var article = document.querySelector('.prose-post');
  var toc = $('[data-toc] a').map(function (a) {
    return { a: a, target: document.getElementById(decodeURIComponent(a.hash.slice(1))) };
  }).filter(function (t) { return t.target; });
  var last = scrollY, queued = false, settle;

  function frame() {
    queued = false;
    var y = scrollY, h = innerHeight, delta = y - last;
    last = y;
    header.classList.toggle('solid', y > 12);
    if (Math.abs(delta) > 4) header.classList.toggle('away', delta > 0 && y > 320);
    if (float && footer) float.classList.toggle('away', footer.getBoundingClientRect().top < h - 40);

    lit.forEach(function (block) {
      var box = block.el.getBoundingClientRect();
      if (box.top > h || box.bottom < -h) return;
      var p = clamp((h * 0.88 - box.top) / (box.height + h * 0.3));
      if (scrollY + h >= doc.scrollHeight - 4) p = 1;
      var upto = Math.round(p * block.words.length);
      if (upto === block.at) return;
      block.at = upto;
      block.words.forEach(function (w, i) { w.classList.toggle('on', i < upto); });
    });

    if (cards.length) {
      var boxes = cards.map(function (c) { return c.getBoundingClientRect(); });
      var current = 0;
      boxes.forEach(function (box, i) {
        if (box.top < h * 0.55) current = i;
        if (still) return;
        var covered = 0;
        for (var j = i + 1; j < boxes.length; j++) covered += clamp(1 - (boxes[j].top - box.top) / box.height);
        set(cards[i].firstElementChild, '--shrink', (1 - covered * 0.035).toFixed(4));
      });
      if (counter) set(counter, '--at', current);
    }

    drift.forEach(function (el) {
      var box = el.parentElement.getBoundingClientRect();
      if (box.bottom < 0 || box.top > h) return;
      var from = el.classList.contains('phero-tile') ? y : box.top + box.height / 2 - h / 2;
      el.style.translate = '0 ' + (from * -el.dataset.speed).toFixed(1) + 'px';
    });

    grow.forEach(function (el) {
      var p = clamp((el.getBoundingClientRect().top - h * 0.15) / (h * 0.75));
      set(el, '--inset', (p * Math.min(innerWidth * 0.06, 90)).toFixed(1) + 'px');
    });

    if (skew) {
      set(skew, '--skew', Math.max(-9, Math.min(9, delta * 0.18)).toFixed(2) + 'deg');
      clearTimeout(settle);
      settle = setTimeout(function () { set(skew, '--skew', '0deg'); }, 120);
    }

    if (bar && article) {
      var a = article.getBoundingClientRect();
      set(bar, '--read', clamp((h * 0.6 - a.top) / a.height).toFixed(4));
    }

    var active = null;
    toc.forEach(function (t) { if (t.target.getBoundingClientRect().top < h * 0.35) active = t; });
    toc.forEach(function (t, i) { t.a.classList.toggle('on', active ? t === active : i === 0); });
  }

  function queue() { if (!queued) { queued = true; requestAnimationFrame(frame); } }
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', queue);
  frame();

  /* Local time in Kodungallur */
  var clock = document.querySelector('[data-clock]');
  if (clock && window.Intl) {
    var time = new Intl.DateTimeFormat('en-IN', { timeZone: 'Asia/Kolkata', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    var tick = function () { clock.textContent = time.format(new Date()); };
    tick();
    setInterval(tick, 1000);
    clock.parentElement.hidden = false;
  }

  if (!mouse) return;

  /* Light that follows the pointer */
  $('[data-spot], [data-field]').forEach(function (el) {
    var area = el.hasAttribute('data-field') ? el.parentElement : el;
    area.addEventListener('pointermove', function (e) {
      var box = el.getBoundingClientRect();
      set(el, '--mx', e.clientX - box.left + 'px');
      set(el, '--my', e.clientY - box.top + 'px');
    });
  });

  if (still) return;

  $('[data-magnet]').forEach(function (el) {
    el.addEventListener('pointermove', function (e) {
      var box = el.getBoundingClientRect();
      set(el, '--dx', ((e.clientX - box.left - box.width / 2) * 0.12).toFixed(1) + 'px');
      set(el, '--dy', ((e.clientY - box.top - box.height / 2) * 0.22).toFixed(1) + 'px');
    });
    el.addEventListener('pointerleave', function () { set(el, '--dx', '0px'); set(el, '--dy', '0px'); });
  });

  /* Cursor, service preview and tilt share one animation loop */
  var cursor = document.querySelector('.cursor');
  var dot = cursor.firstElementChild;
  var preview = document.querySelector('.svc-preview');
  var list = document.querySelector('[data-preview]');
  var tilt = document.querySelector('[data-tilt]');
  var px = 0, py = 0, cx = 0, cy = 0, vx = 0, vy = 0, running = false;

  function follow() {
    cx += (px - cx) * 0.28;
    cy += (py - cy) * 0.28;
    var lag = (px - vx) * 0.12;
    vx += lag;
    vy += (py - vy) * 0.12;
    cursor.style.transform = 'translate3d(' + cx + 'px,' + cy + 'px,0)';
    if (preview) {
      preview.style.transform = 'translate3d(' + Math.min(vx + 200, innerWidth - 150) + 'px,' + vy + 'px,0)';
      set(preview, '--lean', Math.max(-14, Math.min(14, lag * 0.9)).toFixed(2) + 'deg');
    }
    running = Math.abs(px - vx) + Math.abs(py - vy) + Math.abs(px - cx) > 0.3;
    if (running) requestAnimationFrame(follow);
  }

  addEventListener('pointermove', function (e) {
    if (!cursor.classList.contains('on')) { cx = vx = e.clientX; cy = vy = e.clientY; }
    px = e.clientX;
    py = e.clientY;
    cursor.classList.add('on');
    if (tilt) {
      set(tilt, '--ry', ((px / innerWidth - 0.5) * 22).toFixed(2) + 'deg');
      set(tilt, '--rx', ((0.5 - py / innerHeight) * 18).toFixed(2) + 'deg');
    }
    if (!running) { running = true; requestAnimationFrame(follow); }
  }, { passive: true });
  doc.addEventListener('mouseleave', function () { cursor.classList.remove('on'); });

  document.addEventListener('pointerover', function (e) {
    var labelled = e.target.closest('[data-cursor]');
    cursor.classList.toggle('label', !!labelled);
    cursor.classList.toggle('link', !labelled && !!e.target.closest('a, button, summary, label'));
    dot.textContent = labelled ? labelled.dataset.cursor : '';
    var row = e.target.closest('[data-index]');
    if (preview) {
      preview.classList.toggle('on', !!row);
      if (row) set(preview, '--at', row.dataset.index);
      cursor.classList.toggle('hide', !!row);
    }
  });
  if (list) addEventListener('scroll', function () { preview.classList.remove('on'); }, { passive: true });
})();
