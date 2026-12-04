<?php
/**
 * CARDIODUARTE · Panel del blog, videos y pódcast  —  www.CARDIODUARTE.com/admin/
 *
 * Entra solo quien esté en blog-config.php, con un código de un solo uso que llega a su correo.
 * Roles: admin (todo, ve el registro), medico (aprueba textos), editor (escribe y sube fotos).
 * Una entrada sale en la web solo si está marcada para publicar, la aprobó un médico y ya llegó su fecha.
 * Tarea diaria opcional (hPanel → Avanzado → Cron Jobs): php /home/USUARIO/domains/cardioduarte.com/public_html/admin/index.php regenerar
 */
declare(strict_types=1);

require __DIR__ . '/lib/nucleo.php';
require __DIR__ . '/lib/publicar.php';
require __DIR__ . '/lib/vistas.php';

if (PHP_SAPI === 'cli') {   // tarea programada
    if (($argv[1] ?? '') === 'regenerar') {
        echo 'Entradas publicadas: ' . regenerar() . "\n";
    }
    exit;
}

header('X-Frame-Options: DENY');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: same-origin');
header('X-Robots-Tag: noindex, nofollow');
header('Cache-Control: no-store');
header("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'");

if (!config() || empty(config()['usuarios'])) {
    pagina_simple('Panel sin instalar', '<p>Falta el archivo <code>blog-config.php</code> con los correos autorizados, fuera de <code>public_html</code>. Ver las instrucciones de instalación.</p>');
    exit;
}

iniciar_sesion();
$u = usuario();
if ($u) {
    sembrar();
}
$p = $_GET['p'] ?? 'lista';
$post = $_SERVER['REQUEST_METHOD'] === 'POST';

// ---------------------------------------------------------------- entrar
if (!$u) {
    if ($post) {
        verificar_csrf();
        $correo = strtolower(trim((string) ($_POST['correo'] ?? '')));
        if (($_POST['accion'] ?? '') === 'pedir') {
            pedir_codigo($correo);
            vista_codigo($correo);
            exit;
        }
        if (($_POST['accion'] ?? '') === 'entrar') {
            if (validar_codigo($correo, (string) ($_POST['codigo'] ?? ''))) {
                regenerar_si_toca();
                ir('?p=lista');
            }
            vista_codigo($correo, 'El código no es válido o ya venció. Revise el último correo o pida uno nuevo.');
            exit;
        }
    }
    vista_entrar();
    exit;
}

// ---------------------------------------------------------------- con sesión
if ($post) {
    verificar_csrf();
    $accion = $_POST['accion'] ?? '';
    try {
        switch ($accion) {
            case 'salir':
                registrar($u['correo'], 'salió');
                cerrar_sesion();
                ir('./');
            case 'guardar':
                $e = guardar_desde_form($u);
                regenerar();
                flash(publicada($e) ? 'Guardado y publicado en la web.' : 'Guardado. ' . estado($e)[1] . '.');
                ir(($_POST['luego'] ?? '') === 'vista' ? '?p=vista&id=' . $e['id'] : '?p=editar&id=' . $e['id']);
            case 'borrar':
                $e = entrada((string) ($_POST['id'] ?? ''));
                if (!$e) {
                    throw new RuntimeException('La entrada no existe.');
                }
                if ($u['rol'] === 'editor' && revisada($e)) {
                    throw new RuntimeException('Una entrada aprobada por el doctor solo la puede borrar el médico o el administrador.');
                }
                if (empty($_POST['confirmo'])) {
                    throw new RuntimeException('Marque la casilla de confirmación para borrar.');
                }
                unlink(entradas_dir() . '/' . $e['id'] . '.json');
                registrar($u['correo'], 'borró «' . $e['titulo'] . '»');
                regenerar();
                flash('Entrada borrada.');
                ir('?p=lista');
            case 'subir':
                $ruta = subir_foto($_FILES['foto'] ?? [], (string) ($_POST['nombre'] ?? 'foto'));
                registrar($u['correo'], 'subió ' . $ruta);
                flash('Foto subida. Ya puede elegirla como portada.');
                ir('?p=fotos');
            case 'regenerar':
                $n = regenerar();
                flash("Blog actualizado en la web: $n entradas publicadas.");
                ir('?p=lista');
        }
    } catch (RuntimeException $ex) {
        flash($ex->getMessage(), true);
        ir($_SERVER['REQUEST_URI'] ?? '?p=lista');
    }
}

switch ($p) {
    case 'editar':
        $e = isset($_GET['id']) ? entrada((string) $_GET['id']) : null;
        vista_editar($u, $e);
        break;
    case 'vista':
        $e = entrada((string) ($_GET['id'] ?? ''));
        if (!$e) {
            ir('?p=lista');
        }
        header("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; font-src 'self'; frame-src https://open.spotify.com https://www.youtube-nocookie.com; frame-ancestors 'none'");
        echo pagina_entrada($e, true);
        break;
    case 'fotos':
        vista_fotos($u);
        break;
    case 'registro':
        $u['rol'] === 'admin' ? vista_registro($u) : ir('?p=lista');
        break;
    case 'ayuda':
        vista_ayuda($u);
        break;
    default:
        vista_lista($u);
}

// ---------------------------------------------------------------- guardar
function guardar_desde_form(array $u): array
{
    $id = (string) ($_POST['id'] ?? '');
    $antes = $id !== '' ? entrada($id) : null;
    if ($id !== '' && !$antes) {
        throw new RuntimeException('La entrada no existe.');
    }
    $txt = fn ($k, $max) => mb_substr(trim(str_replace("\r", '', (string) ($_POST[$k] ?? ''))), 0, $max);
    $e = $antes ?: ['id' => bin2hex(random_bytes(8)), 'creado' => ['por' => $u['correo'], 'fecha' => ahora()], 'revisado' => null, 'slug' => ''];
    $e['tipo'] = isset(TIPOS[$_POST['tipo'] ?? '']) ? $_POST['tipo'] : 'articulo';
    $e['titulo'] = preg_replace('/\s+/u', ' ', $txt('titulo', 90));
    $e['resumen'] = preg_replace('/\s+/u', ' ', $txt('resumen', 160));
    $e['categoria'] = isset(CATEGORIAS[$_POST['categoria'] ?? '']) ? $_POST['categoria'] : 'examenes';
    $f = (string) ($_POST['fecha'] ?? '');
    $e['fecha'] = preg_match('/^\d{4}-\d{2}-\d{2}$/', $f) && checkdate((int) substr($f, 5, 2), (int) substr($f, 8, 2), (int) substr($f, 0, 4)) ? $f : hoy();
    $img = (string) ($_POST['imagen'] ?? '');
    $e['imagen'] = foto_valida($img) ? $img : '';
    $e['imagen_alt'] = $txt('imagen_alt', 140);
    $e['enlace'] = $e['tipo'] === 'articulo' ? '' : $txt('enlace', 300);
    $e['duracion'] = $e['tipo'] === 'articulo' ? '' : $txt('duracion', 20);
    $e['cuerpo'] = $txt('cuerpo', 40000);
    $e['publicar'] = !empty($_POST['publicar']);
    if ($e['titulo'] === '' || $e['resumen'] === '') {
        throw new RuntimeException('Faltan el título o el resumen.');
    }
    if ($e['enlace'] !== '' && !reproductor($e['enlace'])[0]) {
        throw new RuntimeException('El enlace debe ser de un episodio de Spotify o de un video de YouTube.');
    }
    if (!empty($_FILES['foto_nueva']['name'])) {
        $e['imagen'] = subir_foto($_FILES['foto_nueva'], $e['titulo']);
    }
    // la dirección de la página no cambia una vez publicada (los enlaces compartidos siguen funcionando)
    if ($e['slug'] === '' || empty($e['salio'])) {
        $e['slug'] = slug_unico(slug($e['titulo']), $e['id']);
    }
    if ($u['rol'] === 'medico') {
        $e['revisado'] = !empty($_POST['revisado'])
            ? ['por' => $u['correo'], 'nombre' => $u['nombre'], 'fecha' => hoy(), 'huella' => huella($e)]
            : null;
    }
    if (publicada($e)) {
        $e['salio'] = true;
    }
    $e['editado'] = ['por' => $u['correo'], 'fecha' => ahora()];
    guardar_entrada($e);
    $perdio = $antes && revisada($antes) && !revisada($e) && $u['rol'] !== 'medico';
    registrar($u['correo'], ($antes ? 'editó' : 'creó') . ' «' . $e['titulo'] . '» · ' . estado($e)[1] . ($perdio ? ' (cambió el texto: vuelve a revisión)' : ''));
    if ($perdio) {
        flash('Cambió el contenido después de la aprobación del doctor: queda pendiente de una nueva revisión.', true);
    }
    return $e;
}
