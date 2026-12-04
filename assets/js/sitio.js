/* CARDIODUARTE · comportamiento común a las tres propuestas
   - Menú móvil accesible
   - Sombra del encabezado al desplazarse
   - Aparición suave de bloques (respeta "reducir movimiento")
   - Formulario de cita: validación y paso a WhatsApp
   - Botones que preseleccionan un servicio en el formulario */
(function () {
  var doc = document.documentElement;

  /* Menú móvil */
  var b = document.querySelector('.menu-btn'), m = document.getElementById('mnav');
  if (b && m) {
    var set = function (o) {
      m.hidden = !o;
      b.setAttribute('aria-expanded', o);
      b.setAttribute('aria-label', o ? 'Cerrar menú' : 'Abrir menú');
    };
    b.addEventListener('click', function () { set(m.hidden); });
    m.addEventListener('click', function (e) { if (e.target.tagName === 'A') set(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
  }

  /* Medición de contactos (Tag Manager / GA4): cada clic de contacto deja un evento en el dataLayer.
     Eventos: clic_whatsapp, clic_telefono, clic_doctoralia, clic_correo, clic_como_llegar, formulario_cita.
     Parámetros: ubicacion (sección de la página o "flotante") y pagina (ruta). */
  window.dataLayer = window.dataLayer || [];
  var medir = function (ev, el, extra) {
    var sec = el && el.closest ? el.closest('[id]') : null;
    var d = { event: ev, ubicacion: el && el.classList && el.classList.contains('wa-float') ? 'flotante' : (sec ? sec.id : 'pagina'), pagina: location.pathname };
    if (extra) for (var k in extra) d[k] = extra[k];
    window.dataLayer.push(d);
  };
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href');
    if (/wa\.me|whatsapp/i.test(h)) medir('clic_whatsapp', a);
    else if (/^tel:/i.test(h)) medir('clic_telefono', a);
    else if (/doctoralia\./i.test(h)) medir('clic_doctoralia', a);
    else if (/^mailto:/i.test(h)) medir('clic_correo', a);
    else if (/maps\.google|google\.[a-z.]+\/maps|waze\.com/i.test(h)) medir('clic_como_llegar', a, { destino: /waze/i.test(h) ? 'waze' : 'google_maps' });
  }, true);

  /* Encabezado */
  var top = document.querySelector('header.top');
  var onScroll = function () { if (top) top.classList.toggle('scrolled', window.scrollY > 8); };
  window.addEventListener('scroll', onScroll, { passive: true });
  requestAnimationFrame(onScroll);

  /* Aparición suave: lo que ya se ve al abrir la página no se oculta ni se anima
     (así la página pinta completa de inmediato); el resto aparece al desplazarse. */
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var el = en.target;
        if (!el._rv) {                        // primera lectura, justo al observar
          el._rv = 1;
          if (en.boundingClientRect.top < window.innerHeight) io.unobserve(el); else el.classList.add('rv');
        } else if (en.isIntersecting) { el.classList.add('in'); io.unobserve(el); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    document.querySelectorAll('.reveal').forEach(function (el, i) {
      el.style.transitionDelay = (i % 4) * 60 + 'ms';
      io.observe(el);
    });
  }

  /* Contadores: suben al aparecer; si ya están a la vista al abrir, se quedan quietos */
  var nums = document.querySelectorAll('[data-count]');
  if (!reduce && 'IntersectionObserver' in window) {
    var co = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        var el = en.target;
        if (!el._ct) { el._ct = 1; if (en.boundingClientRect.top < window.innerHeight) { co.unobserve(el); return; } }
        if (!en.isIntersecting) return;
        var to = +el.getAttribute('data-count'), suf = el.getAttribute('data-suffix') || '', t0 = null;
        co.unobserve(el);
        (function step(t) { t0 = t0 || t; var k = Math.min(1, (t - t0) / 1100); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))) + suf; if (k < 1) requestAnimationFrame(step); })(performance.now());
      });
    }, { threshold: 0.4 });
    nums.forEach(function (n) { co.observe(n); });
  }

  /* Mapa de Google: se carga cuando el visitante se acerca a la sección (no frena la portada) */
  var maps = document.querySelectorAll('iframe[data-src]');
  var cargar = function (f) { f.src = f.getAttribute('data-src'); f.removeAttribute('data-src'); };
  if ('IntersectionObserver' in window) {
    var mo = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { mo.unobserve(en.target); cargar(en.target); } });
    }, { rootMargin: '300px 0px' });
    maps.forEach(function (f) { mo.observe(f); });
  } else { maps.forEach(cargar); }

  /* Acordeones de un solo elemento abierto */
  document.querySelectorAll('details[data-acc]').forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      document.querySelectorAll('details[data-acc="' + d.getAttribute('data-acc') + '"]').forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  /* Preseleccionar servicio */
  document.querySelectorAll('[data-servicio]').forEach(function (a) {
    a.addEventListener('click', function () {
      var s = document.getElementById('f-servicio');
      if (s) s.value = a.getAttribute('data-servicio');
    });
  });

  /* Agenda en línea con HiMed (php/agenda.php). Si no responde, queda oculta y se usa Doctoralia. */
  var hm = document.getElementById('agenda-himed');
  if (hm && window.fetch) {
    var api = hm.getAttribute('data-api');
    var hDias = hm.querySelector('.hm-dias'), hHoras = hm.querySelector('.hm-horas'), hForm = hm.querySelector('.hm-form');
    var hSel = hm.querySelector('.hm-sel'), hMsg = hm.querySelector('.hm-msg'), hOk = hm.querySelector('.hm-ok');
    var elegido = null, dias = [];
    var boton = function (txt, cls) { var b = document.createElement('button'); b.type = 'button'; b.className = cls; b.textContent = txt; b.setAttribute('role', 'listitem'); return b; };
    var marcar = function (cont, b) { cont.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); };
    var verDia = function (d, b) {
      marcar(hDias, b); hHoras.textContent = ''; hForm.hidden = true; elegido = null;
      d.horas.forEach(function (h) {
        var bh = boton(h.etiqueta, 'hm-h');
        bh.addEventListener('click', function () {
          marcar(hHoras, bh); elegido = { fecha: d.fecha, hora: h.hora };
          hSel.textContent = 'Cita: ' + d.etiqueta + ', ' + h.etiqueta;
          hForm.hidden = false; medir('agenda_himed_horario', hm);
          hForm.querySelector('input,select').focus({ preventScroll: true });
        });
        hHoras.appendChild(bh);
      });
    };
    var cargarHorarios = function () {
      return fetch(api + '?accion=horarios', { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        hDias.textContent = ''; hHoras.textContent = '';
        if (!j || !j.activo) return false;
        dias = j.dias || [];
        if (!dias.length) { hHoras.innerHTML = '<p class="hm-vacio">Por ahora no hay horarios libres en línea. Escríbanos por WhatsApp o reserve en Doctoralia.</p>'; return true; }
        dias.slice(0, 14).forEach(function (d, i) {
          var b = boton(d.etiqueta, 'hm-d');
          b.addEventListener('click', function () { verDia(d, b); });
          hDias.appendChild(b);
          if (i === 0) verDia(d, b);
        });
        return true;
      });
    };
    cargarHorarios().then(function (ok) {
      if (!ok) return;
      hm.hidden = false;
      fetch(api + '?accion=tipos', { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        var t = j && j.tipos || [];
        if (t.length < 2) { if (t.length === 1) hForm.dataset.tipo = t[0].id; return; }
        var s = document.getElementById('h-tipo');
        t.forEach(function (x) { var o = document.createElement('option'); o.value = x.id; o.textContent = x.nombre; s.appendChild(o); });
        hm.querySelector('.hm-tipo').hidden = false;
      });
    }).catch(function () {});
    hForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!elegido) return;
      hForm.querySelectorAll('[data-e]').forEach(function (x) { x.textContent = ''; });
      var fd = new FormData(hForm), d = { fecha: elegido.fecha, hora: elegido.hora };
      fd.forEach(function (v, k) { d[k] = v; });
      d.autorizacion = document.getElementById('h-ok').checked;
      if (!d.tipo_cita && hForm.dataset.tipo) d.tipo_cita = hForm.dataset.tipo;
      var btn = hForm.querySelector('button[type=submit]');
      btn.disabled = true; hMsg.textContent = 'Agendando su cita…';
      fetch(api + '?accion=reservar', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d) })
        .then(function (r) { return r.json().then(function (j) { return { s: r.status, j: j }; }); })
        .then(function (res) {
          btn.disabled = false; var j = res.j || {};
          if (j.ok) {
            medir('agenda_himed_reserva', hm);
            hDias.hidden = hHoras.hidden = hForm.hidden = true; hm.querySelector('.hm-t').hidden = true;
            hOk.innerHTML = '<b>¡Listo! Su cita quedó agendada.</b><p></p><p class="hm-rec"></p><p>Le esperamos 15 minutos antes con su documento. Si necesita cambiarla, escríbanos por WhatsApp al 318 798 4545.</p>';
            hOk.querySelector('p').textContent = j.fecha + ', ' + j.hora;
            hOk.querySelector('.hm-rec').textContent = j.recomendacion || '';
            hOk.hidden = false; hOk.focus();
            return;
          }
          hMsg.textContent = j.mensaje || 'No pudimos agendar su cita. Escríbanos por WhatsApp.';
          if (j.errores) for (var k in j.errores) { var x = hForm.querySelector('[data-e="' + k + '"]'); if (x) x.textContent = j.errores[k]; }
          if (res.s === 409) cargarHorarios();
        })
        .catch(function () { btn.disabled = false; hMsg.textContent = 'No hay conexión con la agenda. Intente de nuevo o escríbanos por WhatsApp.'; });
    });
  }

  /* Formulario de cita */
  var f = document.getElementById('form-cita');
  if (!f) return;
  function v(id) { return document.getElementById(id).value.trim(); }
  function err(id, msg) { document.getElementById('e-' + id).textContent = msg; }
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var ok = true, first = null;
    err('nombre', ''); err('tel', ''); err('ok', '');
    if (v('f-nombre').length < 3) { err('nombre', 'Escriba su nombre para poder llamarle.'); ok = false; first = first || 'f-nombre'; }
    if (v('f-tel').replace(/\D/g, '').length < 7) { err('tel', 'Escriba un número de celular válido, por ejemplo 300 123 4567.'); ok = false; first = first || 'f-tel'; }
    if (!document.getElementById('f-ok').checked) { err('ok', 'Para enviar la solicitud, marque la autorización de tratamiento de datos.'); ok = false; first = first || 'f-ok'; }
    if (!ok) { document.getElementById(first).focus(); return; }
    var txt = 'Hola, soy ' + v('f-nombre') + '. Quisiera una cita de ' + v('f-servicio') + ' (' + v('f-cobertura') + '), preferiblemente en la ' + v('f-franja').toLowerCase() + '.' + (v('f-msg') ? ' ' + v('f-msg') : '');
    document.getElementById('ok-name').textContent = v('f-nombre').split(' ')[0];
    document.getElementById('ok-wa').href = 'https://wa.me/573187984545?text=' + encodeURIComponent(txt);
    medir('formulario_cita', f, { servicio: v('f-servicio'), cobertura: v('f-cobertura') });
    var box = document.getElementById('ok');
    box.hidden = false;
    box.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
    box.focus({ preventScroll: true });
  });
})();
