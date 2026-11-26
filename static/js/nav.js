/* Header, mobile menu and the services menu */
(function () {
  var header = document.querySelector('[data-header]');
  if (!header) return;
  var toggle = header.querySelector('.menu-toggle');
  var nav = header.querySelector('.nav');
  var word = header.querySelector('.menu-word');
  var wide = matchMedia('(min-width: 66rem)');
  var outside = document.querySelectorAll('main, .footer, .wa-float');

  function menu(open) {
    header.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', open);
    word.textContent = open ? 'Close' : 'Menu';
    outside.forEach(function (el) { el.inert = open; });
  }

  function sub(item, open) {
    item.classList.toggle('open', open);
    item.querySelector('.sub-toggle').setAttribute('aria-expanded', open);
  }

  toggle.addEventListener('click', function () { menu(!header.classList.contains('open')); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
  wide.addEventListener('change', function () { menu(false); });

  var items = header.querySelectorAll('.has-sub');
  items.forEach(function (item) {
    item.querySelector('.sub-toggle').addEventListener('click', function () {
      item.classList.remove('shut');
      sub(item, !item.classList.contains('open'));
    });
    item.addEventListener('mouseleave', function () { item.classList.remove('shut'); if (wide.matches) sub(item, false); });
    item.addEventListener('focusout', function (e) {
      if (wide.matches && !item.contains(e.relatedTarget)) { sub(item, false); item.classList.remove('shut'); }
    });
  });

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (header.classList.contains('open')) { menu(false); toggle.focus(); return; }
    items.forEach(function (item) {
      if (item.contains(document.activeElement)) item.querySelector('.sub-toggle').focus();
      sub(item, false);
      item.classList.add('shut');
    });
  });
  document.addEventListener('click', function (e) {
    items.forEach(function (item) { if (wide.matches && !item.contains(e.target)) sub(item, false); });
  });
  addEventListener('pageshow', function () { menu(false); });
})();
