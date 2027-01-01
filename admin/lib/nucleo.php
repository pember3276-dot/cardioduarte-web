<?php
/**
 * CARDIODUARTE · Panel del blog: configuración, datos, sesión y acceso por código al correo.
 *
 * Rutas en Hostinger (domains/cardioduarte.com/):
 *   public_html/admin/        este panel
 *   blog-config.php           correos autorizados y remitente (FUERA de public_html)
 *   blog-datos/               entradas, códigos de acceso y registro (FUERA de public_html, lo crea el panel)
 */
declare(strict_types=1);

const ROLES = ['admin' => 'Administrador', 'medico' => 'Médico', 'editor' => 'Editor'];
const TIPOS = ['articulo' => 'Artículo', 'video' => 'Video', 'podcast' => 'Pódcast'];
const CATEGORIAS = ['examenes' => 'Exámenes', 'prevencion' => 'Prevención', 'sintomas' => 'Síntomas',
                    'tratamientos' => 'Tratamientos', 'video' => 'Videos', 'podcast' => 'Pódcast'];
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];

const CODIGO_MINUTOS = 10;      // vigencia del código de acceso
const CODIGO_INTENTOS = 5;      // intentos por código
const SESION_HORAS = 12;        // duración máxima de una sesión
const INACTIVIDAD_HORAS = 3;    // se cierra si no se usa

function h(?string $s): string
{
    return htmlspecialchars((string) $s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function raiz_dominio(): string
{
    return dirname(__DIR__, 3);   // domains/cardioduarte.com (admin/lib -> admin -> public_html -> dominio)
}

function public_html(): string
{
    return getenv('CD_BLOG_PUBLIC') ?: dirname(__DIR__, 2);
}

function config(): array
{
    static $c = null;
    if ($c !== null) {
        return $c;
    }
    $ruta = getenv('CD_BLOG_CONFIG') ?: raiz_dominio() . '/blog-config.php';
    if (!is_file($ruta)) {
        return $c = [];
    }
    $c = require $ruta;
    $c['usuarios'] = array_change_key_case($c['usuarios'] ?? [], CASE_LOWER);
    $c += ['remitente' => 'gerencia@cardioduarte.com', 'nombre_remitente' => 'CARDIODUARTE', 'sitio' => 'https://www.cardioduarte.com',
           'zona' => 'America/Bogota'];
    return $c;
}

function datos_dir(string $sub = ''): string
{
    $d = getenv('CD_BLOG_DATOS') ?: raiz_dominio() . '/blog-datos';
    $d .= $sub !== '' ? '/' . $sub : '';
    if (!is_dir($d)) {
        mkdir($d, 0750, true);
    }
    return $d;
}

function hoy(): string
{
    return (new DateTimeImmutable('now', new DateTimeZone(config()['zona'] ?? 'America/Bogota')))->format('Y-m-d');
}

function ahora(): string
{
    return (new DateTimeImmutable('now', new DateTimeZone(config()['zona'] ?? 'America/Bogota')))->format('Y-m-d H:i');
}

function fecha_larga(string $iso): string
{
    [$a, $m, $d] = array_map('intval', explode('-', substr($iso, 0, 10)));
    return $d . ' de ' . MESES[max(0, $m - 1)] . ' de ' . $a;
}

/** Escribe un archivo de forma atómica (temporal + renombrar). */
function escribir(string $ruta, string $contenido): void
{
    $tmp = $ruta . '.' . bin2hex(random_bytes(4)) . '.tmp';
    if (file_put_contents($tmp, $contenido, LOCK_EX) === false || !rename($tmp, $ruta)) {
        @unlink($tmp);
        throw new RuntimeException('No se pudo guardar ' . basename($ruta));
    }
}

function leer_json(string $ruta, $defecto = [])
{
    if (!is_file($ruta)) {
        return $defecto;
    }
    $v = json_decode((string) file_get_contents($ruta), true);
    return is_array($v) ? $v : $defecto;
}

function guardar_json(string $ruta, array $v): void
{
    escribir($ruta, json_encode($v, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
}

function registrar(string $quien, string $que): void
{
    $linea = ahora() . "\t" . $quien . "\t" . str_replace(["\n", "\t"], ' ', $que) . "\n";
    file_put_contents(datos_dir() . '/registro.log', $linea, FILE_APPEND | LOCK_EX);
}

function ip_huella(): string
{
    return substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? 'cli') . '|cardioduarte'), 0, 24);
}

// ---------------------------------------------------------------- sesión
function iniciar_sesion(): void
{
    if (session_status() === PHP_SESSION_ACTIVE || PHP_SAPI === 'cli') {
        return;
    }
    $https = ($_SERVER['HTTPS'] ?? '') !== '' && ($_SERVER['HTTPS'] ?? '') !== 'off';
    ini_set('session.use_strict_mode', '1');
    ini_set('session.use_only_cookies', '1');
    session_name('cd_panel');
    session_set_cookie_params(['lifetime' => 0, 'path' => '/admin/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Strict']);
    session_start();
    $t = time();
    if (isset($_SESSION['correo'])) {
        $vencida = $t - ($_SESSION['inicio'] ?? 0) > SESION_HORAS * 3600 || $t - ($_SESSION['uso'] ?? 0) > INACTIVIDAD_HORAS * 3600;
        // si a alguien le quitan el acceso en blog-config.php, su sesión se cierra en el siguiente clic
        if ($vencida || !isset(config()['usuarios'][$_SESSION['correo']])) {
            cerrar_sesion();
            session_start();
        }
    }
    $_SESSION['uso'] = $t;
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
}

function cerrar_sesion(): void
{
    $_SESSION = [];
    if (session_status() === PHP_SESSION_ACTIVE) {
        session_destroy();
    }
}

function usuario(): ?array
{
    $c = $_SESSION['correo'] ?? null;
    if (!$c || !isset(config()['usuarios'][$c])) {
        return null;
    }
    $u = config()['usuarios'][$c];
    return ['correo' => $c, 'nombre' => $u['nombre'] ?? $c, 'rol' => isset(ROLES[$u['rol'] ?? '']) ? $u['rol'] : 'editor'];
}

function csrf(): string
{
    return '<input type="hidden" name="csrf" value="' . h($_SESSION['csrf'] ?? '') . '">';
}

function verificar_csrf(): void
{
    if (!hash_equals($_SESSION['csrf'] ?? '', (string) ($_POST['csrf'] ?? ''))) {
        http_response_code(400);
        exit('La sesión expiró. Vuelva atrás y recargue la página.');
    }
}

// ---------------------------------------------------------------- acceso por código al correo
function limite(string $clave, int $max, int $segundos): bool
{
    // true si todavía se permite; registra el intento
    $f = datos_dir('limites') . '/' . hash('sha256', $clave) . '.json';
    $t = time();
    $marcas = array_values(array_filter(leer_json($f), fn ($x) => is_int($x) && $x > $t - $segundos));
    if (count($marcas) >= $max) {
        return false;
    }
    $marcas[] = $t;
    guardar_json($f, $marcas);
    return true;
}

/** Envía el código si el correo está autorizado. Nunca revela si lo está. */
function pedir_codigo(string $correo): void
{
    $correo = strtolower(trim($correo));
    if (!filter_var($correo, FILTER_VALIDATE_EMAIL)) {
        return;
    }
    if (!limite('ip-envio|' . ip_huella(), 10, 3600) || !limite('correo-envio|' . $correo, 3, 900)) {
        return;
    }
    if (!isset(config()['usuarios'][$correo])) {
        registrar($correo, 'pidió código (correo NO autorizado)');
        return;
    }
    $codigo = str_pad((string) random_int(0, 999999), 6, '0', STR_PAD_LEFT);
    guardar_json(datos_dir('codigos') . '/' . hash('sha256', $correo) . '.json', [
        'hash' => password_hash($codigo, PASSWORD_DEFAULT), 'vence' => time() + CODIGO_MINUTOS * 60, 'intentos' => 0]);
    $c = config();
    if (getenv('CD_BLOG_PRUEBA')) {
        escribir(datos_dir() . '/ultimo-codigo.txt', $correo . ' ' . $codigo);   // solo en pruebas
        return;
    }
    $asunto = '=?UTF-8?B?' . base64_encode('Su código para el panel de CARDIODUARTE: ' . $codigo) . '?=';
    $texto = "Hola,\n\nSu código para entrar al panel del blog de CARDIODUARTE es:\n\n    $codigo\n\n"
           . 'Vence en ' . CODIGO_MINUTOS . " minutos y sirve una sola vez.\n"
           . "Si usted no lo pidió, ignore este correo: nadie puede entrar sin el código.\n\nwww.CARDIODUARTE.com/admin/\n";
    $de = '=?UTF-8?B?' . base64_encode($c['nombre_remitente']) . '?= <' . $c['remitente'] . '>';
    $cab = "From: $de\r\nReply-To: {$c['remitente']}\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit";
    $ok = mail($correo, $asunto, $texto, $cab, '-f' . $c['remitente']);
    registrar($correo, $ok ? 'código enviado' : 'ERROR al enviar el código');
}

function validar_codigo(string $correo, string $codigo): bool
{
    $correo = strtolower(trim($correo));
    $codigo = preg_replace('/\D/', '', $codigo) ?? '';
    if (!limite('ip-codigo|' . ip_huella(), 20, 900)) {
        return false;
    }
    $f = datos_dir('codigos') . '/' . hash('sha256', $correo) . '.json';
    $r = leer_json($f, null);
    if (!$r || !isset(config()['usuarios'][$correo])) {
        return false;
    }
    if (time() > $r['vence'] || $r['intentos'] >= CODIGO_INTENTOS) {
        @unlink($f);
        return false;
    }
    if (!password_verify($codigo, $r['hash'])) {
        $r['intentos']++;
        guardar_json($f, $r);
        registrar($correo, 'código incorrecto');
        return false;
    }
    @unlink($f);   // un solo uso
    session_regenerate_id(true);
    $_SESSION['correo'] = $correo;
    $_SESSION['inicio'] = time();
    $_SESSION['csrf'] = bin2hex(random_bytes(32));
    registrar($correo, 'entró al panel');
    return true;
}

// ---------------------------------------------------------------- entradas
function entradas_dir(): string
{
    return datos_dir('entradas');
}

/** La primera vez que se abre el panel, carga como borradores los textos de ejemplo de semilla/ (para que el doctor los revise). */
function sembrar(): void
{
    $marca = datos_dir() . '/semilla-cargada.txt';
    if (is_file($marca)) {
        return;
    }
    escribir($marca, ahora());
    if (glob(entradas_dir() . '/*.json')) {
        return;
    }
    foreach (glob(dirname(__DIR__) . '/semilla/*.json') ?: [] as $f) {
        $s = leer_json($f, null);
        if (!$s || empty($s['titulo'])) {
            continue;
        }
        $e = ['id' => bin2hex(random_bytes(8)), 'creado' => ['por' => 'ejemplo', 'fecha' => ahora()], 'revisado' => null, 'slug' => '',
              'tipo' => isset(TIPOS[$s['tipo'] ?? '']) ? $s['tipo'] : 'articulo', 'titulo' => $s['titulo'], 'resumen' => $s['resumen'] ?? '',
              'categoria' => isset(CATEGORIAS[$s['categoria'] ?? '']) ? $s['categoria'] : 'examenes', 'fecha' => hoy(),
              'imagen' => foto_valida($s['imagen'] ?? '') ? $s['imagen'] : '', 'imagen_alt' => $s['imagen_alt'] ?? '',
              'enlace' => $s['enlace'] ?? '', 'duracion' => $s['duracion'] ?? '', 'cuerpo' => $s['cuerpo'] ?? '', 'publicar' => false];
        $e['slug'] = slug_unico(slug($e['titulo']), $e['id']);
        guardar_entrada($e);
    }
    registrar('panel', 'cargó los textos de ejemplo como borradores');
}

function entradas(): array
{
    $out = [];
    foreach (glob(entradas_dir() . '/*.json') ?: [] as $f) {
        $e = leer_json($f, null);
        if ($e && !empty($e['id'])) {
            $out[$e['id']] = $e;
        }
    }
    uasort($out, fn ($a, $b) => strcmp($b['fecha'] ?? '', $a['fecha'] ?? '') ?: strcmp($a['titulo'] ?? '', $b['titulo'] ?? ''));
    return $out;
}

function entrada(string $id): ?array
{
    if (!preg_match('/^[a-f0-9]{16}$/', $id)) {
        return null;
    }
    return leer_json(entradas_dir() . "/$id.json", null);
}

function guardar_entrada(array $e): void
{
    guardar_json(entradas_dir() . '/' . $e['id'] . '.json', $e);
}

function huella(array $e): string
{
    return hash('sha256', implode("\x1f", [$e['tipo'], $e['titulo'], $e['resumen'], $e['cuerpo'], $e['enlace'], $e['imagen']]));
}

function publicada(array $e): bool
{
    return !empty($e['publicar']) && revisada($e) && ($e['fecha'] ?? '9999') <= hoy();
}

function revisada(array $e): bool
{
    return !empty($e['revisado']) && ($e['revisado']['huella'] ?? '') === huella($e);
}

function estado(array $e): array
{
    if (publicada($e)) {
        return ['pub', 'Publicada'];
    }
    if (!empty($e['publicar']) && revisada($e)) {
        return ['prog', 'Programada · ' . fecha_larga($e['fecha'])];
    }
    if (!revisada($e)) {
        return ['bor', 'Falta revisión del Dr.'];
    }
    return ['bor', 'Borrador'];
}

function slug(string $t): string
{
    $t = strtolower(trim($t));
    $t = strtr($t, ['á' => 'a', 'é' => 'e', 'í' => 'i', 'ó' => 'o', 'ú' => 'u', 'ü' => 'u', 'ñ' => 'n', 'Á' => 'a', 'É' => 'e', 'Í' => 'i', 'Ó' => 'o', 'Ú' => 'u', 'Ñ' => 'n']);
    $t = preg_replace('/[^a-z0-9]+/', '-', $t) ?? '';
    $t = trim(substr($t, 0, 70), '-');
    return $t !== '' ? $t : 'entrada';
}

function slug_unico(string $base, string $id): string
{
    $usados = [];
    foreach (entradas() as $e) {
        if ($e['id'] !== $id) {
            $usados[$e['slug']] = true;
        }
    }
    $s = $base;
    for ($i = 2; isset($usados[$s]); $i++) {
        $s = $base . '-' . $i;
    }
    return $s;
}

/** Convierte el enlace de Spotify o YouTube en la dirección del reproductor. [src, alto] o ['', 0]. */
function reproductor(string $url): array
{
    $url = trim($url);
    if (preg_match('~^https://open\.spotify\.com/(?:intl-[a-z]+/)?(episode|show)/([A-Za-z0-9]+)~', $url, $m)) {
        return ["https://open.spotify.com/embed/{$m[1]}/{$m[2]}", 152];
    }
    if (preg_match('~^https://(?:www\.|m\.)?(?:youtube\.com/watch\?(?:.*&)?v=|youtu\.be/|youtube\.com/shorts/|youtube\.com/live/)([\w-]{11})~', $url, $m)) {
        return ["https://www.youtube-nocookie.com/embed/{$m[1]}?autoplay=1", 0];
    }
    return ['', 0];
}

// ---------------------------------------------------------------- fotos
function fotos_dir(): string
{
    $d = public_html() . '/assets/img/blog';
    if (!is_dir($d)) {
        mkdir($d, 0755, true);
    }
    if (!is_file("$d/.htaccess")) {   // en esta carpeta nunca se ejecuta código
        file_put_contents("$d/.htaccess", "Options -Indexes -ExecCGI\n<FilesMatch \"\\.(?i:php\\d?|phtml|phar|cgi|pl|py|sh)$\">\nRequire all denied\n</FilesMatch>\n");
    }
    return $d;
}

/** Recibe una foto, la vuelve a dibujar (quita metadatos y cualquier cosa rara) y guarda JPG + WebP de máx. 1600 px. */
function subir_foto(array $f, string $nombre_base): string
{
    if (($f['error'] ?? 1) !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name']) && PHP_SAPI !== 'cli') {
        throw new RuntimeException('No llegó la foto. Intente de nuevo.');
    }
    if ($f['size'] > 12 * 1024 * 1024) {
        throw new RuntimeException('La foto pesa más de 12 MB.');
    }
    $info = @getimagesize($f['tmp_name']);
    $tipos = [IMAGETYPE_JPEG => 'imagecreatefromjpeg', IMAGETYPE_PNG => 'imagecreatefrompng', IMAGETYPE_WEBP => 'imagecreatefromwebp'];
    if (!$info || !isset($tipos[$info[2]])) {
        throw new RuntimeException('Use una foto JPG, PNG o WebP.');
    }
    if ($info[0] * $info[1] > 40_000_000) {
        throw new RuntimeException('La foto es demasiado grande en píxeles.');
    }
    $img = @$tipos[$info[2]]($f['tmp_name']);
    if (!$img) {
        throw new RuntimeException('No se pudo leer la foto.');
    }
    if ($info[2] === IMAGETYPE_JPEG && function_exists('exif_read_data')) {   // enderezar fotos de celular
        $o = @exif_read_data($f['tmp_name'])['Orientation'] ?? 1;
        $rot = [3 => 180, 6 => -90, 8 => 90][$o] ?? 0;
        if ($rot) {
            $img = imagerotate($img, $rot, 0);
        }
    }
    $w = imagesx($img);
    $hh = imagesy($img);
    $k = min(1, 1600 / max($w, $hh));
    $nw = (int) round($w * $k);
    $nh = (int) round($hh * $k);
    $out = imagecreatetruecolor($nw, $nh);
    imagefill($out, 0, 0, imagecolorallocate($out, 255, 255, 255));
    imagecopyresampled($out, $img, 0, 0, 0, 0, $nw, $nh, $w, $hh);
    $nombre = slug($nombre_base) . '-' . bin2hex(random_bytes(3));
    $d = fotos_dir();
    imagejpeg($out, "$d/$nombre.jpg", 82);
    if (function_exists('imagewebp')) {
        imagewebp($out, "$d/$nombre.webp", 80);
    }
    imagedestroy($img);
    imagedestroy($out);
    return "/assets/img/blog/$nombre.jpg";
}

function fotos(): array
{
    $l = glob(fotos_dir() . '/*.jpg') ?: [];
    usort($l, fn ($a, $b) => filemtime($b) <=> filemtime($a));
    return array_map(fn ($f) => '/assets/img/blog/' . basename($f), $l);
}

function foto_valida(string $ruta): bool
{
    return (bool) preg_match('~^/assets/img/(blog/)?[a-z0-9-]+\.jpg$~', $ruta) && is_file(public_html() . $ruta);
}
