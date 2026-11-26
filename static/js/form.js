/* Contact form: inline validation, sending without a reload, WhatsApp hand over
   while no form provider is configured. */
(function () {
  var form = document.querySelector('[data-form]');
  if (!form) return;
  var ok = form.querySelector('.notice-ok');
  var bad = form.querySelector('.notice-bad');
  var button = form.querySelector('button[type="submit"]');
  var fields = Array.prototype.slice.call(form.querySelectorAll('.field input, .field select, .field textarea'));
  form.noValidate = true;

  function message(input) {
    if (input.type === 'checkbox') return input.checked ? '' : 'Please tick this box so we can reply.';
    var value = input.value.trim();
    if (input.required && !value) return input.tagName === 'SELECT' ? 'Please choose an option.' : 'Please fill in this field.';
    if (input.type === 'email' && value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) return 'Please enter a valid email address.';
    if (input.type === 'tel' && value && value.replace(/\D/g, '').length < 7) return 'Please check this phone number.';
    return '';
  }

  function check(input) {
    var text = message(input);
    var box = input.closest('.field').querySelector('.error');
    box.textContent = text;
    input.setAttribute('aria-invalid', !!text);
    var ids = (input.getAttribute('aria-describedby') || '').split(' ').filter(function (id) { return id && id !== box.id; });
    if (text) ids.push(box.id);
    if (ids.length) input.setAttribute('aria-describedby', ids.join(' '));
    else input.removeAttribute('aria-describedby');
    return !text;
  }

  fields.forEach(function (input) {
    input.addEventListener('blur', function () { if (input.getAttribute('aria-invalid') === 'true') check(input); });
    input.addEventListener('change', function () { if (input.hasAttribute('aria-invalid')) check(input); });
  });

  function whatsapp() {
    var lines = [form.dataset.greeting, ''];
    fields.forEach(function (input) {
      if (input.type === 'checkbox' || !input.value.trim()) return;
      lines.push(input.closest('.field').querySelector('label').firstChild.textContent.trim() + ': ' + input.value.trim());
    });
    var url = form.dataset.wa + '?text=' + encodeURIComponent(lines.join('\n'));
    if (!window.open(url, '_blank', 'noopener')) location.href = url;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    ok.hidden = bad.hidden = true;
    var invalid = fields.filter(function (input) { return !check(input); });
    if (invalid.length) { invalid[0].focus(); return; }
    if (form.elements.botcheck.checked) return;
    if (form.dataset.live !== 'yes') { whatsapp(); return; }

    button.disabled = true;
    var data = new FormData(form);
    data.delete('redirect');
    fetch(form.action, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (res) {
        if (!res.ok) throw new Error(res.status);
        form.reset();
        fields.forEach(function (input) { input.removeAttribute('aria-invalid'); });
        ok.hidden = false;
      })
      .catch(function () { bad.hidden = false; })
      .then(function () { button.disabled = false; });
  });
})();
