<?php
/** CARDIODUARTE · Pantallas del panel del blog. */
declare(strict_types=1);

function ir(string $a): void
{
    header('Location: ' . $a, true, 303);
    exit;
}

function flash(string $m, bool $error = false): void
{
    $_SESSION['flash'][] = [$m, $error];
}

function mensajes(): string
{
    $o = '';
    foreach ($_SESSION['flash'] ?? [] as [$m, $err]) {
        $o .= '<div class="msg' . ($err ? ' err' : '') . '" role="status">' . h($m) . '</div>';
    }
    unset($_SESSION['flash']);
    return $o;
}

function icono(string $n): string
{
    $p = ['blog' => '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M8 9h8M8 13h8M8 17h5"/>',
          'foto' => '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 17-5-5-8 7"/>',
          'ayuda' => '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17h.01"/>',
          'reg' => '<path d="M5 4h14v16H5z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
          'web' => '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>'][$n] ?? '';
    return '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' . $p . '</svg>';
}

function cabeza(string $titulo): string
{
    return '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
         . '<meta name="robots" content="noindex, nofollow"><title>' . h($titulo) . ' · Panel CARDIODUARTE</title>'
         . '<link rel="icon" href="/assets/img/logo-marca.png"><link rel="stylesheet" href="admin.css?v=3"><script src="admin.js?v=3" defer></script></head>';
}

function pagina_simple(string $titulo, string $html): void
{
    echo cabeza($titulo) . '<body class="solo"><main class="caja">' . marca() . '<h1>' . h($titulo) . '</h1>' . $html . '</main></body></html>';
}

function marca(): string
{
    return '<div class="marca"><span class="lg">' . '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/></svg></span><b>CARDIODUARTE</b><small>Panel del blog</small></div>';
}

function layout(array $u, string $titulo, string $activo, string $contenido): void
{
    $nav = '';
    $items = [['lista', 'Blog, videos y pódcast', 'blog'], ['fotos', 'Fotos', 'foto'], ['ayuda', 'Cómo publicar', 'ayuda']];
    if ($u['rol'] === 'admin') {
        $items[] = ['registro', 'Registro de cambios', 'reg'];
    }
    foreach ($items as [$k, $t, $i]) {
        $nav .= '<a class="nav" href="?p=' . $k . '"' . ($activo === $k ? ' aria-current="page"' : '') . '>' . icono($i) . h($t) . '</a>';
    }
    $nav .= '<a class="nav" href="/blog/" target="_blank" rel="noopener">' . icono('web') . 'Ver el blog en la web</a>';
    echo cabeza($titulo) . '<body><div class="app"><aside>' . marca() . '<nav>' . $nav . '</nav>'
       . '<div class="quien"><b>' . h($u['nombre']) . '</b><span>' . h($u['correo']) . ' · ' . h(ROLES[$u['rol']]) . '</span>'
       . '<form method="post">' . csrf() . '<input type="hidden" name="accion" value="salir"><button class="btn ghost peq" type="submit">Salir</button></form></div>'
       . '</aside><main class="area">' . mensajes() . $contenido . '</main></div></body></html>';
}

// ---------------------------------------------------------------- entrar
function vista_entrar(string $error = ''): void
{
    $e = $error ? '<div class="msg err">' . h($error) . '</div>' : '';
    pagina_simple('Entrar', $e . '<p class="sub">Escriba su correo autorizado. Le enviaremos un código de un solo uso; no hay contraseñas.</p>'
        . '<form method="post" class="stack">' . csrf() . '<input type="hidden" name="accion" value="pedir">'
        . '<label for="correo">Correo</label><input id="correo" name="correo" type="email" autocomplete="email" required autofocus>'
        . '<button class="btn" type="submit">Enviarme el código</button></form>');
}

function vista_codigo(string $correo, string $error = ''): void
{
    $e = $error ? '<div class="msg err">' . h($error) . '</div>' : '';
    pagina_simple('Revise su correo', $e . '<p class="sub">Si <b>' . h($correo) . '</b> está autorizado, le llegó un código de 6 dígitos. Vence en ' . CODIGO_MINUTOS . ' minutos. Si no lo ve, revise Spam.</p>'
        . '<form method="post" class="stack">' . csrf() . '<input type="hidden" name="accion" value="entrar"><input type="hidden" name="correo" value="' . h($correo) . '">'
        . '<label for="codigo">Código</label><input id="codigo" name="codigo" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]{6,7}" maxlength="7" required autofocus class="codigo">'
        . '<button class="btn" type="submit">Entrar</button></form>'
        . '<form method="post" class="otra">' . csrf() . '<input type="hidden" name="accion" value="pedir"><input type="hidden" name="correo" value="' . h($correo) . '">'
        . '<button class="lnk" type="submit">Enviar otro código</button> · <a class="lnk" href="./">Usar otro correo</a></form>');
}

// ---------------------------------------------------------------- lista
function vista_lista(array $u): void
{
    $filas = '';
    foreach (entradas() as $e) {
        [$cls, $txt] = estado($e);
        $ver = publicada($e) ? '<a href="/blog/' . h($e['slug']) . '/" target="_blank" rel="noopener">Ver</a>' : '<a href="?p=vista&amp;id=' . h($e['id']) . '" target="_blank">Vista previa</a>';
        $filas .= '<tr><td><a class="tit" href="?p=editar&amp;id=' . h($e['id']) . '">' . h($e['titulo']) . '</a><small>' . h(CATEGORIAS[$e['categoria']] ?? '') . '</small></td>'
                . '<td>' . h(TIPOS[$e['tipo']]) . '</td><td class="num">' . h(fecha_larga($e['fecha'])) . '</td>'
                . '<td><span class="pill ' . $cls . '">' . h($txt) . '</span></td><td>' . $ver . '</td></tr>';
    }
    if ($filas === '') {
        $filas = '<tr><td colspan="5" class="vacio">Todavía no hay entradas. Use «Nueva entrada» para empezar.</td></tr>';
    }
    $pend = count(array_filter(entradas(), fn ($e) => !revisada($e)));
    $aviso = $u['rol'] === 'medico' && $pend ? '<div class="msg">Hay ' . $pend . ' entrada' . ($pend > 1 ? 's' : '') . ' esperando su revisión.</div>' : '';
    layout($u, 'Blog, videos y pódcast', 'lista', $aviso . '<div class="top"><h1>Blog, videos y pódcast</h1><a class="btn" href="?p=editar">+ Nueva entrada</a></div>'
        . '<div class="tbl"><table><thead><tr><th>Título</th><th>Tipo</th><th>Fecha</th><th>Estado</th><th></th></tr></thead><tbody>' . $filas . '</tbody></table></div>'
        . '<p class="nota">Una entrada aparece en www.CARDIODUARTE.com/blog/ cuando está marcada para publicar, la aprobó el Dr. Duarte y llegó su fecha. Las que tienen fecha futura salen solas ese día.</p>');
}

// ---------------------------------------------------------------- editar
function vista_editar(array $u, ?array $e): void
{
    $nueva = !$e;
    $e = $e ?: ['id' => '', 'tipo' => 'articulo', 'titulo' => '', 'resumen' => '', 'fecha' => hoy(), 'categoria' => 'examenes',
                'imagen' => '', 'imagen_alt' => '', 'enlace' => '', 'duracion' => '', 'cuerpo' => '', 'publicar' => false, 'revisado' => null];
    $sel = function (array $op, string $v): string {
        $o = '';
        foreach ($op as $k => $t) {
            $o .= '<option value="' . h($k) . '"' . ($k === $v ? ' selected' : '') . '>' . h($t) . '</option>';
        }
        return $o;
    };
    $fotos = '<option value="">Sin foto (se usa la del doctor)</option>';
    $lista = fotos();
    if ($e['imagen'] && !in_array($e['imagen'], $lista, true)) {
        array_unshift($lista, $e['imagen']);
    }
    foreach ($lista as $f) {
        $fotos .= '<option value="' . h($f) . '"' . ($f === $e['imagen'] ? ' selected' : '') . '>' . h(basename($f)) . '</option>';
    }
    $prev = $e['imagen'] ? '<img id="foto-prev" src="' . h($e['imagen']) . '" alt="">' : '<img id="foto-prev" alt="" hidden>';
    $rev = revisada($e);
    if ($u['rol'] === 'medico') {
        $caja_rev = '<label class="sw"><input type="checkbox" name="revisado" value="1"' . ($rev ? ' checked' : '') . '><span><b>Revisé y apruebo este contenido</b>'
                  . '<small>Queda registrado con su nombre y la fecha. Si alguien cambia el texto después, vuelve a quedar pendiente de su revisión.</small></span></label>';
    } else {
        $caja_rev = '<div class="sw off"><span class="punto ' . ($rev ? 'ok' : 'no') . '"></span><span><b>' . ($rev ? 'Aprobado por ' . h($e['revisado']['nombre'] ?? 'el doctor') . ' el ' . h(fecha_larga($e['revisado']['fecha'])) : 'Pendiente de la revisión del Dr. Duarte')
                  . '</b><small>Solo el médico puede aprobar. Si cambia el texto de una entrada aprobada, vuelve a revisión.</small></span></div>';
    }
    [$cls, $txt] = $nueva ? ['bor', 'Nueva'] : estado($e);
    $borrar = '';
    if (!$nueva && ($u['rol'] !== 'editor' || !$rev)) {
        $borrar = '<details class="borrar"><summary>Borrar esta entrada</summary><form method="post">' . csrf()
                . '<input type="hidden" name="accion" value="borrar"><input type="hidden" name="id" value="' . h($e['id']) . '">'
                . '<label class="chk"><input type="checkbox" name="confirmo" value="1" required> Confirmo que quiero borrarla. Si está publicada, sale de la web.</label>'
                . '<button class="btn rojo peq" type="submit">Borrar</button></form></details>';
    }
    $medio = $e['tipo'] !== 'articulo' ? '' : ' hidden';
    $html = '<form method="post" enctype="multipart/form-data" class="editor" id="editor">' . csrf()
        . '<input type="hidden" name="accion" value="guardar"><input type="hidden" name="id" value="' . h($e['id']) . '">'
        . '<div class="top"><div class="tl"><a class="btn ghost peq" href="?p=lista">← Volver</a><h1>' . ($nueva ? 'Nueva entrada' : 'Editar entrada') . '</h1></div>'
        . '<div class="acc">' . ($nueva ? '' : '<span class="pill ' . $cls . '">' . h($txt) . '</span>')
        . '<button class="btn ghost" type="submit" name="luego" value="vista" formtarget="_self">Guardar y ver vista previa</button><button class="btn" type="submit">Guardar</button></div></div>'
        . '<div class="cols"><div class="campos">'
        . '<div class="f2"><div class="f"><label for="tipo">Tipo</label><select id="tipo" name="tipo">' . $sel(TIPOS, $e['tipo']) . '</select></div>'
        . '<div class="f"><label for="categoria">Categoría</label><select id="categoria" name="categoria">' . $sel(CATEGORIAS, $e['categoria']) . '</select></div></div>'
        . '<div class="f"><label for="titulo">Título <i>*</i></label><input id="titulo" name="titulo" maxlength="90" required value="' . h($e['titulo']) . '" data-cuenta></div>'
        . '<div class="f"><label for="resumen">Resumen <i>*</i></label><textarea id="resumen" name="resumen" maxlength="160" rows="2" required data-cuenta>' . h($e['resumen']) . '</textarea>'
        . '<small>Una o dos frases. Aparece en la tarjeta del blog y en Google.</small></div>'
        . '<div class="medio"' . $medio . '><div class="f"><label for="enlace">Enlace del video o del episodio</label><input id="enlace" name="enlace" inputmode="url" placeholder="https://www.youtube.com/watch?v=… o https://open.spotify.com/episode/…" value="' . h($e['enlace']) . '">'
        . '<small>Videos: enlace de YouTube. Pódcast: enlace del episodio en Spotify o YouTube. En la web, el reproductor se carga solo cuando el paciente toca «Ver» o «Escuchar».</small></div>'
        . '<div class="f"><label for="duracion">Duración</label><input id="duracion" name="duracion" maxlength="20" placeholder="Ej.: 12 min" value="' . h($e['duracion']) . '"></div></div>'
        . '<div class="f"><label for="cuerpo">Texto</label><div class="barra" data-para="cuerpo"><button type="button" data-md="**" title="Negrita"><b>B</b></button><button type="button" data-md="*" title="Cursiva"><i>I</i></button>'
        . '<button type="button" data-md="## " data-linea="1">Título</button><button type="button" data-md="- " data-linea="1">• Lista</button><button type="button" data-md="link">Enlace</button></div>'
        . '<textarea id="cuerpo" name="cuerpo" rows="16" class="cuerpo">' . h($e['cuerpo']) . '</textarea>'
        . '<small>«Título» separa secciones; «• Lista» hace viñetas. Para videos y pódcast, ponga aquí los temas o un resumen. No incluya precios, testimonios ni datos de pacientes.</small></div>'
        . '</div><div class="lado">'
        . '<section class="caja-l"><h2>Publicación</h2>'
        . '<div class="f"><label for="fecha">Fecha de publicación</label><input id="fecha" name="fecha" type="date" value="' . h($e['fecha']) . '"><small>Si es futura, sale sola ese día.</small></div>'
        . '<label class="sw"><input type="checkbox" name="publicar" value="1"' . (!empty($e['publicar']) ? ' checked' : '') . '><span><b>Publicar en la web</b><small>Apagado = borrador.</small></span></label>'
        . $caja_rev . '</section>'
        . '<section class="caja-l"><h2>Foto de portada</h2>' . $prev
        . '<div class="f"><label for="imagen">Elegir una foto subida</label><select id="imagen" name="imagen">' . $fotos . '</select></div>'
        . '<div class="f"><label for="foto_nueva">O subir una nueva</label><input id="foto_nueva" name="foto_nueva" type="file" accept="image/jpeg,image/png,image/webp"></div>'
        . '<div class="f"><label for="imagen_alt">Qué se ve en la foto</label><input id="imagen_alt" name="imagen_alt" maxlength="140" value="' . h($e['imagen_alt']) . '" placeholder="Ej.: El Dr. Duarte junto al ecógrafo"></div>'
        . '<small>Foto horizontal, sin pacientes reconocibles. La web la reduce y la optimiza sola.</small></section>'
        . '</div></div></form>' . $borrar;
    layout($u, $nueva ? 'Nueva entrada' : $e['titulo'], 'lista', $html);
}

// ---------------------------------------------------------------- fotos
function vista_fotos(array $u): void
{
    $g = '';
    foreach (fotos() as $f) {
        $g .= '<figure><img src="' . h($f) . '" alt="" loading="lazy"><figcaption>' . h(basename($f)) . '</figcaption></figure>';
    }
    $g = $g ?: '<p class="nota">Todavía no hay fotos subidas.</p>';
    layout($u, 'Fotos', 'fotos', '<div class="top"><h1>Fotos del blog</h1></div>'
        . '<form method="post" enctype="multipart/form-data" class="subir">' . csrf() . '<input type="hidden" name="accion" value="subir">'
        . '<div class="f"><label for="foto">Foto (JPG, PNG o WebP, hasta 12 MB)</label><input id="foto" name="foto" type="file" accept="image/jpeg,image/png,image/webp" required></div>'
        . '<div class="f"><label for="nombre">Nombre corto</label><input id="nombre" name="nombre" maxlength="40" placeholder="Ej.: sala-ecocardiografia" required></div>'
        . '<button class="btn" type="submit">Subir foto</button></form><div class="galeria">' . $g . '</div>');
}

// ---------------------------------------------------------------- registro y ayuda
function vista_registro(array $u): void
{
    $f = datos_dir() . '/registro.log';
    $l = is_file($f) ? array_slice(file($f, FILE_IGNORE_NEW_LINES) ?: [], -200) : [];
    $filas = '';
    foreach (array_reverse($l) as $x) {
        [$cuando, $quien, $que] = array_pad(explode("\t", $x, 3), 3, '');
        $filas .= '<tr><td class="num">' . h($cuando) . '</td><td>' . h($quien) . '</td><td>' . h($que) . '</td></tr>';
    }
    layout($u, 'Registro de cambios', 'registro', '<div class="top"><h1>Registro de cambios</h1><form method="post">' . csrf()
        . '<input type="hidden" name="accion" value="regenerar"><button class="btn ghost" type="submit">Volver a publicar el blog</button></form></div>'
        . '<div class="tbl"><table><thead><tr><th>Fecha</th><th>Quién</th><th>Qué</th></tr></thead><tbody>' . ($filas ?: '<tr><td colspan="3" class="vacio">Sin movimientos.</td></tr>') . '</tbody></table></div>'
        . '<p class="nota">Para dar o quitar acceso, edite <code>blog-config.php</code> en el Administrador de archivos de Hostinger (fuera de public_html).</p>');
}

function vista_ayuda(array $u): void
{
    layout($u, 'Cómo publicar', 'ayuda', '<div class="top"><h1>Cómo publicar</h1></div><div class="ayuda">'
        . '<ol><li><b>Nueva entrada.</b> Elija el tipo: artículo, video o pódcast.</li>'
        . '<li><b>Título y resumen.</b> El resumen es lo que se ve en Google y en la tarjeta.</li>'
        . '<li><b>Video o pódcast:</b> primero súbalo a YouTube (video) o a Spotify for Creators (pódcast) y pegue aquí el enlace.</li>'
        . '<li><b>Texto.</b> Escriba o pegue. «Título» separa secciones y «• Lista» hace viñetas.</li>'
        . '<li><b>Foto.</b> Elija una subida o suba una nueva.</li>'
        . '<li><b>Guardar y ver vista previa</b> para revisar cómo queda.</li>'
        . '<li><b>Revisión del doctor.</b> El Dr. Duarte entra con su correo, lee la entrada y marca «Revisé y apruebo».</li>'
        . '<li><b>Publicar.</b> Con «Publicar en la web» activado y la aprobación del doctor, sale en www.CARDIODUARTE.com/blog/ al guardar (o el día de su fecha).</li></ol>'
        . '<h2>Reglas del contenido</h2><ul><li>Informativo: no prometer resultados ni curas, ni comparar con otros médicos.</li>'
        . '<li>Sin precios, testimonios, fotos ni datos de pacientes.</li><li>Solo servicios que presta el consultorio.</li>'
        . '<li>Citar fuentes reconocidas cuando haya cifras o recomendaciones.</li></ul></div>');
}
