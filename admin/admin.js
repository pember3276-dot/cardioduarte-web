/* CARDIODUARTE · Panel del blog (sin scripts en línea por la política de seguridad) */
(function () {
  'use strict';

  // contadores de caracteres
  document.querySelectorAll('[data-cuenta]').forEach(function (el) {
    var lab = document.querySelector('label[for="' + el.id + '"]');
    if (!lab) return;
    var c = document.createElement('span');
    c.className = 'cuenta';
    lab.appendChild(c);
    var act = function () {
      var n = el.value.length, m = +el.getAttribute('maxlength');
      c.textContent = n + ' / ' + m;
      c.classList.toggle('lim', n >= m);
    };
    el.addEventListener('input', act);
    act();
  });

  // enlace y duración solo para video y pódcast
  var tipo = document.getElementById('tipo');
  var medio = document.querySelector('.medio');
  if (tipo && medio) {
    tipo.addEventListener('change', function () { medio.hidden = tipo.value === 'articulo'; });
  }

  // vista de la foto elegida
  var sel = document.getElementById('imagen');
  var prev = document.getElementById('foto-prev');
  if (sel && prev) {
    sel.addEventListener('change', function () {
      if (sel.value) { prev.src = sel.value; prev.hidden = false; } else { prev.hidden = true; }
    });
    var nueva = document.getElementById('foto_nueva');
    if (nueva && window.URL) {
      nueva.addEventListener('change', function () {
        if (nueva.files && nueva.files[0]) { prev.src = URL.createObjectURL(nueva.files[0]); prev.hidden = false; }
      });
    }
  }

  // barra de formato del texto
  document.querySelectorAll('.barra').forEach(function (b) {
    var ta = document.getElementById(b.getAttribute('data-para'));
    b.addEventListener('click', function (ev) {
      var btn = ev.target.closest('button');
      if (!btn || !ta) return;
      var md = btn.getAttribute('data-md');
      var s = ta.selectionStart, e = ta.selectionEnd, v = ta.value, sel = v.slice(s, e), ins, cur;
      if (md === 'link') {
        var url = window.prompt('Dirección del enlace (https://…)', 'https://');
        if (!url || !/^https:\/\//.test(url)) return;
        ins = '[' + (sel || 'texto del enlace') + '](' + url + ')';
        cur = s + ins.length;
      } else if (btn.hasAttribute('data-linea')) {
        var ini = v.lastIndexOf('\n', s - 1) + 1;
        var bloque = v.slice(ini, e).split('\n').map(function (l) { return l.indexOf(md) === 0 ? l : md + l; }).join('\n');
        ta.setRangeText(bloque, ini, e, 'end');
        ta.focus();
        return;
      } else {
        ins = md + (sel || 'texto') + md;
        cur = sel ? s + ins.length : s + md.length;
      }
      ta.setRangeText(ins, s, e, 'end');
      if (!sel && md !== 'link') ta.setSelectionRange(cur, cur + 5);
      ta.focus();
    });
  });

  // avisar si se va sin guardar
  var form = document.getElementById('editor');
  if (form) {
    var sucio = false;
    form.addEventListener('input', function () { sucio = true; });
    form.addEventListener('submit', function () { sucio = false; });
    window.addEventListener('beforeunload', function (ev) { if (sucio) { ev.preventDefault(); ev.returnValue = ''; } });
  }

  // código: solo números
  var cod = document.getElementById('codigo');
  if (cod) cod.addEventListener('input', function () { cod.value = cod.value.replace(/[^0-9 ]/g, ''); });
})();
