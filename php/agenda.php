<?php
/**
 * CARDIODUARTE · Intermediario de la agenda en línea con HiMed Web.
 *
 * Se publica en public_html/api/agenda.php. Las llaves NO van aquí: se leen de
 * un archivo privado fuera de public_html (ver php/LEEME.md). Este archivo
 * no guarda ni registra datos de pacientes.
 *
 *   GET  ?accion=horarios  -> días y horas libres del Dr. en HiMed
 *   GET  ?accion=tipos     -> tipos de cita habilitados
 *   POST ?accion=reservar  -> crea (si hace falta) el paciente y agenda la cita
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');

const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
const DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const TIPOS_DOC = ['CC', 'CE', 'TI', 'PA', 'RC', 'PT'];

function salir(int $codigo, array $datos): void
{
    http_response_code($codigo);
    echo json_encode($datos, JSON_UNESCAPED_UNICODE);
    exit;
}

function config(): array
{
    $ruta = getenv('CARDIODUARTE_HIMED') ?: dirname(__DIR__, 2) . '/himed-config.php';
    if (!is_file($ruta)) {
        salir(503, ['activo' => false]);
    }
    $c = require $ruta;
    foreach (['codigo_servicio', 'token'] as $k) {
        if (empty($c[$k])) {
            salir(503, ['activo' => false]);
        }
    }
    $prod = ($c['entorno'] ?? 'pruebas') === 'produccion';
    // Si url_agenda trae solo el dominio, se completa con la ruta del servicio (indicada por soporte HiMed).
    if (!empty($c['url_agenda']) && in_array(parse_url($c['url_agenda'], PHP_URL_PATH) ?? '', ['', '/'], true)) {
        $c['url_agenda'] = rtrim($c['url_agenda'], '/') . '/notificaciones/envioConsumoAutoagendamiento';
    }
    return $c + [
        'url_agenda' => $c['url_agenda'] ?? ($prod ? 'https://notificaciones.medsas.co' : 'https://demo-notificaciones.medsas.co/notificaciones/envioConsumoAutoagendamiento'),
        'url_pacientes' => $c['url_pacientes'] ?? (($prod ? 'https://m.medsas.co' : 'https://demo.medsas.co') . '/interoperabilidad/Api/Controllers/Demograficos/crearPaciente.php'),
        'modalidad' => 1,
        'tipos_cita' => [],
        'dias' => 30,
        'anticipacion_horas' => 12,
        'forma' => 'texto',
        'origen' => 'https://www.cardioduarte.com',
        'zona' => 'America/Bogota',
        'max_reservas_hora' => 5,
    ];
}

function himed(string $url, array $cuerpo): array
{
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => json_encode($cuerpo, JSON_UNESCAPED_UNICODE),
        CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Accept: application/json'],
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_CONNECTTIMEOUT => 8,
        CURLOPT_TIMEOUT => ($_GET['accion'] ?? '') === 'diagnostico' ? 45 : 20,
    ]);
    $resp = curl_exec($ch);
    $codigo = (int) curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    $red = ['error_curl' => curl_error($ch), 'segundos' => round((float) curl_getinfo($ch, CURLINFO_TOTAL_TIME), 1),
        'host' => parse_url($url, PHP_URL_HOST), 'ruta' => parse_url($url, PHP_URL_PATH), 'ip' => curl_getinfo($ch, CURLINFO_PRIMARY_IP)];
    curl_close($ch);
    if (($resp === false || $codigo === 0) && ($_GET['accion'] ?? '') === 'diagnostico') {
        salir(502, ['ok' => false, 'diagnostico_red' => $red]);
    }
    $secretos = array_filter([$cuerpo['codigo_servicio'] ?? '', $cuerpo['token'] ?? '', $cuerpo['api_key'] ?? ''], 'strlen');
    $GLOBALS['ultima_respuesta'] = ['http' => $codigo, 'cuerpo' => mb_substr(str_replace($secretos, '[oculto]', (string) $resp), 0, 800)];
    if ($resp === false || $codigo === 0) {
        salir(502, ['ok' => false, 'mensaje' => 'La agenda no responde en este momento. Intente de nuevo o escríbanos por WhatsApp.']);
    }
    $json = json_decode((string) $resp, true);
    return is_array($json) ? $json : [];
}

function agenda(array $c, string $accion, array $extra = []): array
{
    return himed($c['url_agenda'], ['accion' => $accion] + $extra + [
        'codigo_servicio' => $c['codigo_servicio'],
        'token' => $c['token'],
    ]);
}

function cache(string $clave, int $segundos, callable $fn): array
{
    $f = sys_get_temp_dir() . '/cdh_' . hash('sha256', $clave) . '.json';
    if (is_file($f) && time() - filemtime($f) < $segundos) {
        $d = json_decode((string) file_get_contents($f), true);
        if (is_array($d)) {
            return $d;
        }
    }
    $d = $fn();
    @file_put_contents($f, json_encode($d), LOCK_EX);
    return $d;
}

/** Normaliza la respuesta de consultarDisponibilidad a [['fecha'=>'Y-m-d','hora'=>'H:i'], ...]. */
function horarios(array $c, DateTimeImmutable $desde, DateTimeImmutable $hasta): array
{
    $r = agenda($c, 'consultarDisponibilidad', [
        'idUsuario' => (string) $c['id_usuario'],
        'idEspecialista' => (string) $c['id_usuario'],
        'idSede' => (string) $c['id_sede'],
        'fechaInicial' => $desde->format('d/m/Y'),
        'fechaFinal' => $hasta->format('d/m/Y'),
        'forma' => $c['forma'],
    ]);
    $minimo = (new DateTimeImmutable('now', new DateTimeZone($c['zona'])))->modify('+' . (int) $c['anticipacion_horas'] . ' hours');
    $out = [];
    foreach ($r as $s) {
        if (!is_array($s) || empty($s['fecha']) || empty($s['hora'])) {
            continue;
        }
        $f = DateTimeImmutable::createFromFormat('!d-m-Y H:i:s', $s['fecha'] . ' ' . $s['hora'], new DateTimeZone($c['zona']))
            ?: DateTimeImmutable::createFromFormat('!Y-m-d H:i:s', $s['fecha'] . ' ' . $s['hora'], new DateTimeZone($c['zona']));
        if (!$f || $f < $minimo) {
            continue;
        }
        $out[$f->format('Y-m-d H:i')] = ['fecha' => $f->format('Y-m-d'), 'hora' => $f->format('H:i')];
    }
    ksort($out);
    return array_values($out);
}

function etiqueta(string $ymd): string
{
    $d = new DateTimeImmutable($ymd);
    return ucfirst(DIAS[(int) $d->format('w')]) . ' ' . (int) $d->format('j') . ' de ' . MESES[(int) $d->format('n') - 1];
}

function hora12(string $hm): string
{
    [$h, $m] = array_map('intval', explode(':', $hm));
    return sprintf('%d:%02d %s', ($h % 12) ?: 12, $m, $h < 12 ? 'a. m.' : 'p. m.');
}

function tipos(array $c): array
{
    return cache('tipos' . $c['id_usuario'], 3600, function () use ($c) {
        $out = [];
        foreach (agenda($c, 'listarTiposCitas', ['idUsuario' => (string) $c['id_usuario']]) as $t) {
            if (!is_array($t) || !isset($t['ID'])) {
                continue;
            }
            if ($c['tipos_cita'] && !in_array((int) $t['ID'], array_map('intval', $c['tipos_cita']), true)) {
                continue;
            }
            $out[] = ['id' => (int) $t['ID'], 'nombre' => (string) ($t['nombre'] ?? ''), 'recomendacion' => (string) ($t['recomendacion'] ?? '')];
        }
        return $out;
    });
}

function limite(array $c): void
{
    $ip = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . date('YmdH'));
    $f = sys_get_temp_dir() . '/cdh_rl_' . $ip;
    $n = is_file($f) ? (int) file_get_contents($f) : 0;
    if ($n >= (int) $c['max_reservas_hora']) {
        salir(429, ['ok' => false, 'mensaje' => 'Recibimos varias solicitudes desde su conexión. Por favor escríbanos por WhatsApp.']);
    }
    file_put_contents($f, (string) ($n + 1), LOCK_EX);
}

function texto(string $s, int $max): string
{
    $s = trim(preg_replace('/\s+/u', ' ', $s) ?? '');
    return mb_substr($s, 0, $max);
}

// ---------------------------------------------------------------------------

$c = config();
date_default_timezone_set($c['zona']);
$accion = $_GET['accion'] ?? '';
// Las funciones de prueba solo se activan si la URL de HiMed es la del sandbox (demo-), no por la etiqueta
// 'entorno': así un error al escribir 'produccion' no expone datos reales.
$pruebas = ($c['entorno'] ?? 'pruebas') !== 'produccion'
    && str_starts_with((string) parse_url($c['url_agenda'], PHP_URL_HOST), 'demo-');

// Solo en el sandbox de HiMed (datos ficticios): ?sede=N&usuario=DOC permite probar con un
// profesional de prueba sin editar himed-config.php. En producción se ignora.
if ($pruebas && $accion !== 'diagnostico' && isset($_GET['sede'], $_GET['usuario'])
    && ctype_digit((string) $_GET['sede']) && ctype_digit((string) $_GET['usuario'])) {
    $c['id_sede'] = (int) $_GET['sede'];
    $c['id_usuario'] = (string) $_GET['usuario'];
}

// Modo de instalación: mientras id_sede sea 0, ?accion=diagnostico muestra sedes,
// especialidades, profesionales (documento enmascarado) y tipos de cita. No muestra llaves.
if (empty($c['id_sede'])) {
    if ($accion !== 'diagnostico') {
        salir(503, ['activo' => false]);
    }
    $out = ['entorno' => $c['entorno'] ?? 'pruebas', 'sedes' => []];
    $sedes = agenda($c, 'listarSedes');
    if (isset($sedes['mensaje']) || isset($sedes['error'])) {
        salir(200, ['error_himed' => str_replace(array_filter([$c['codigo_servicio'], $c['token'], $c['api_key'] ?? ''], 'strlen'), '[oculto]', (string) json_encode($sedes['mensaje'] ?? $sedes['error'], JSON_UNESCAPED_UNICODE)), 'respuesta_listarSedes' => $GLOBALS['ultima_respuesta'] ?? null]);
    }
    $crudo = $GLOBALS['ultima_respuesta'] ?? null;
    foreach ($sedes as $sd) {
        if (!is_array($sd) || !isset($sd['idSede'])) continue;
        $item = ['idSede' => $sd['idSede'], 'sede' => $sd['sede'] ?? '', 'especialidades' => []];
        foreach (agenda($c, 'listarEspecialidades', ['idSede' => $sd['idSede']]) as $e) {
            if (!is_array($e) || !isset($e['idEspecialidad'])) continue;
            $us = [];
            foreach (agenda($c, 'listarUsuarios', ['idEspecialidad' => (string) $e['idEspecialidad'], 'idSede' => $sd['idSede']]) as $u) {
                if (!is_array($u) || !isset($u['idUsuario'])) continue;
                $id = (string) $u['idUsuario'];
                $fila = ['usuario' => $u['usuario'] ?? '', 'documento' => $pruebas ? $id : str_repeat('•', max(0, strlen($id) - 3)) . substr($id, -3),
                    'coincide_con_config' => $id === (string) ($c['id_usuario'] ?? '')];
                if ($pruebas) {
                    // Sandbox: cuántas horas libres tiene en los próximos 30 días.
                    $hoy = new DateTimeImmutable('today', new DateTimeZone($c['zona']));
                    $fila['horas_libres_30_dias'] = count(horarios(['id_usuario' => $id, 'id_sede' => $sd['idSede']] + $c, $hoy, $hoy->modify('+30 days')));
                }
                $us[] = $fila;
            }
            $item['especialidades'][] = ['idEspecialidad' => $e['idEspecialidad'], 'descripcion' => $e['descripcion'] ?? '', 'profesionales' => $us];
        }
        $out['sedes'][] = $item;
    }
    if (!empty($c['id_usuario'])) {
        $out['tipos_cita'] = agenda($c, 'listarTiposCitas', ['idUsuario' => (string) $c['id_usuario']]);
    }
    if (!$out['sedes']) {
        // HiMed respondió algo que no son sedes: se muestra tal cual para diagnosticar (no contiene llaves).
        $out['respuesta_listarSedes'] = $crudo;
    }
    $out['api_key_demograficos'] = empty($c['api_key']) ? 'falta' : 'configurada';
    salir(200, $out);
}
foreach (['api_key', 'id_usuario'] as $k) {
    if (empty($c[$k])) {
        salir(503, ['activo' => false]);
    }
}

if (!empty($_SERVER['HTTP_ORIGIN']) && rtrim($_SERVER['HTTP_ORIGIN'], '/') !== rtrim($c['origen'], '/')) {
    salir(403, ['ok' => false]);
}

if ($pruebas && $accion === 'citas_prueba' && ctype_digit((string) ($_GET['paciente'] ?? ''))) {
    salir(200, ['citas' => agenda($c, 'citasPaciente', ['idPaciente' => (string) $_GET['paciente'], 'forma' => 'array'])]);
}
if ($pruebas && $accion === 'cancelar_prueba' && ctype_digit((string) ($_GET['cita'] ?? '')) && ctype_digit((string) ($_GET['paciente'] ?? ''))) {
    salir(200, ['resultado' => agenda($c, 'cancelarCita', ['idCita' => (string) $_GET['cita'], 'idPaciente' => (string) $_GET['paciente']])]);
}

if ($accion === 'horarios' && $_SERVER['REQUEST_METHOD'] === 'GET') {
    $d = cache('horarios' . $c['id_usuario'] . $c['id_sede'], 60, function () use ($c) {
        $hoy = new DateTimeImmutable('today', new DateTimeZone($c['zona']));
        $dias = [];
        foreach (horarios($c, $hoy, $hoy->modify('+' . min(60, (int) $c['dias']) . ' days')) as $s) {
            $dias[$s['fecha']]['fecha'] = $s['fecha'];
            $dias[$s['fecha']]['etiqueta'] = etiqueta($s['fecha']);
            $dias[$s['fecha']]['horas'][] = ['hora' => $s['hora'], 'etiqueta' => hora12($s['hora'])];
        }
        return ['activo' => true, 'dias' => array_values($dias)];
    });
    salir(200, $d);
}

if ($accion === 'tipos' && $_SERVER['REQUEST_METHOD'] === 'GET') {
    salir(200, ['activo' => true, 'tipos' => tipos($c)]);
}

if ($accion === 'reservar' && $_SERVER['REQUEST_METHOD'] === 'POST') {
    $p = json_decode((string) file_get_contents('php://input'), true);
    if (!is_array($p) || !empty($p['web'])) {
        salir(400, ['ok' => false, 'mensaje' => 'Solicitud no válida.']);
    }
    $errores = [];
    $tipoDoc = strtoupper((string) ($p['tipo_documento'] ?? ''));
    $doc = preg_replace('/[^0-9A-Za-z]/', '', (string) ($p['documento'] ?? '')) ?? '';
    $nombres = texto((string) ($p['nombres'] ?? ''), 60);
    $apellidos = texto((string) ($p['apellidos'] ?? ''), 60);
    $nac = (string) ($p['fecha_nacimiento'] ?? '');
    $cel = preg_replace('/\D/', '', (string) ($p['celular'] ?? '')) ?? '';
    $email = trim((string) ($p['email'] ?? ''));
    $fecha = (string) ($p['fecha'] ?? '');
    $hora = (string) ($p['hora'] ?? '');
    $tipoCita = (int) ($p['tipo_cita'] ?? 0);
    $obs = texto((string) ($p['observaciones'] ?? ''), 300);

    if (!in_array($tipoDoc, TIPOS_DOC, true)) $errores['tipo_documento'] = 'Seleccione el tipo de documento.';
    if (!preg_match('/^[0-9A-Za-z]{4,20}$/', $doc)) $errores['documento'] = 'Escriba su número de documento.';
    if (!preg_match('/^\p{L}[\p{L} \'.-]{1,59}$/u', $nombres)) $errores['nombres'] = 'Escriba su nombre.';
    if (!preg_match('/^\p{L}[\p{L} \'.-]{1,59}$/u', $apellidos)) $errores['apellidos'] = 'Escriba sus apellidos.';
    $dn = DateTimeImmutable::createFromFormat('!Y-m-d', $nac);
    if (!$dn || $dn > new DateTimeImmutable('today') || $dn < new DateTimeImmutable('-120 years')) $errores['fecha_nacimiento'] = 'Escriba su fecha de nacimiento.';
    if (!preg_match('/^3\d{9}$/', $cel)) $errores['celular'] = 'Escriba un celular de 10 dígitos, por ejemplo 300 123 4567.';
    if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) $errores['email'] = 'Revise su correo.';
    $df = DateTimeImmutable::createFromFormat('!Y-m-d', $fecha);
    if (!$df || !preg_match('/^\d{2}:\d{2}$/', $hora)) $errores['horario'] = 'Elija el día y la hora.';
    if (empty($p['autorizacion'])) $errores['autorizacion'] = 'Marque la autorización de tratamiento de datos.';
    $tipos = tipos($c);
    if ($tipos && !in_array($tipoCita, array_column($tipos, 'id'), true)) $errores['tipo_cita'] = 'Elija el tipo de cita.';
    if ($errores) {
        salir(422, ['ok' => false, 'mensaje' => 'Revise los datos marcados.', 'errores' => $errores]);
    }

    limite($c);

    // 1. ¿El horario sigue libre?
    // HiMed no devuelve nada si fechaInicial = fechaFinal: se consulta hasta el día siguiente y se filtra.
    $libres = array_filter(horarios($c, $df, $df->modify('+1 day')), fn($s) => $s['fecha'] === $df->format('Y-m-d'));
    if (!in_array($hora, array_column($libres, 'hora'), true)) {
        salir(409, ['ok' => false, 'mensaje' => 'Ese horario acaba de ocuparse. Por favor elija otro.']);
    }

    // 2. Paciente: si no existe en HiMed, se crea (API Demográficos).
    $existe = agenda($c, 'existePaciente', ['idPaciente' => $doc]);
    $cantidad = (int) ($existe[0]['cantidad'] ?? $existe['cantidad'] ?? 0);
    if ($cantidad < 1) {
        $n = preg_split('/\s+/u', $nombres, 2);
        $a = preg_split('/\s+/u', $apellidos, 2);
        $nuevo = himed($c['url_pacientes'], array_filter([
            'tipo_documento' => $tipoDoc,
            'id_paciente' => $doc,
            'primer_nombre' => $n[0],
            'segundo_nombre' => $n[1] ?? '',
            'primer_apellido' => $a[0],
            'segundo_apellido' => $a[1] ?? '',
            'fecha_nacimiento' => $dn->format('Y-m-d'),
            'indicativo_celular' => '57',
            'celular' => $cel,
            'email' => $email,
            'observaciones' => 'Registrado desde www.CARDIODUARTE.com',
            'api_key' => $c['api_key'],
        ], fn($v) => $v !== ''));
        if (($nuevo['estado'] ?? '') === 'error' || !isset($nuevo['estado'])) {
            salir(502, ['ok' => false, 'mensaje' => 'No pudimos registrar sus datos. Por favor escríbanos por WhatsApp y le agendamos.']);
        }
    }

    // 3. Crear la cita.
    $cita = agenda($c, 'CrearCita', [
        'observaciones' => trim('Agendada desde www.CARDIODUARTE.com. ' . $obs),
        'nombrePideCita' => '',
        'apellidoPideCita' => '',
        'parentescoPideCita' => 15,
        'fechaCita' => $df->format('d-m-Y'),
        'horaInicioCita' => $hora . ':00',
        'idSede' => (int) $c['id_sede'],
        'idUsuario' => (string) $c['id_usuario'],
        'idPaciente' => $doc,
        'modalidadAtencion' => (int) $c['modalidad'],
        'tipo' => 'paciente',
        'strModulo' => 'himed',
    ] + ($tipoCita ? ['idTipoCita' => $tipoCita] : []));
    if (empty($cita['success'])) {
        salir(409, ['ok' => false, 'mensaje' => 'No pudimos guardar la cita en ese horario. Por favor elija otro o escríbanos por WhatsApp.']);
    }
    @unlink(sys_get_temp_dir() . '/cdh_' . hash('sha256', 'horarios' . $c['id_usuario'] . $c['id_sede']) . '.json');

    $rec = '';
    foreach ($tipos as $t) {
        if ($t['id'] === $tipoCita) $rec = $t['recomendacion'];
    }
    salir(201, [
        'ok' => true,
        'mensaje' => 'Su cita quedó agendada.',
        'fecha' => etiqueta($df->format('Y-m-d')),
        'hora' => hora12($hora),
        'recomendacion' => $rec,
    ]);
}

salir(404, ['ok' => false]);
