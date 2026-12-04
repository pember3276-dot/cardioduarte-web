<?php
/**
 * CARDIODUARTE · Arma las páginas estáticas de /blog/ con las plantillas de la web.
 * Se llama al guardar o borrar una entrada, al entrar al panel y cada mañana (tarea programada),
 * para que las entradas con fecha futura salgan solas.
 */
declare(strict_types=1);

const MIC = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
const VID = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/></svg>';
const PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>';

/**
 * Markdown sencillo y seguro: ## y ### títulos, listas con - o 1., **negrita**, *cursiva*,
 * [enlace](https://…), > cita y párrafos. Todo el texto se escapa antes: no pasa HTML del usuario.
 */
function markdown(string $md): string
{
    $lineas = preg_split('/\R/', str_replace("\t", '    ', $md)) ?: [];
    $html = [];
    $lista = null;
    $parrafo = [];
    $cerrar_p = function () use (&$parrafo, &$html) {
        if ($parrafo) {
            $html[] = '<p>' . implode('<br>', $parrafo) . '</p>';
            $parrafo = [];
        }
    };
    $cerrar_l = function () use (&$lista, &$html) {
        if ($lista) {
            $html[] = "</$lista>";
            $lista = null;
        }
    };
    foreach ($lineas as $l) {
        $t = trim($l);
        if ($t === '') {
            $cerrar_p();
            $cerrar_l();
            continue;
        }
        if (preg_match('/^(#{1,3})\s+(.+)$/', $t, $m)) {
            $cerrar_p();
            $cerrar_l();
            $n = strlen($m[1]) === 3 ? 3 : 2;   // el título de la página es el único h1
            $html[] = "<h$n>" . en_linea($m[2]) . "</h$n>";
            continue;
        }
        if (preg_match('/^(?:([-*•])|\d+[.)])\s+(.+)$/u', $t, $m)) {
            $cerrar_p();
            $tipo = $m[1] !== '' ? 'ul' : 'ol';
            if ($lista !== $tipo) {
                $cerrar_l();
                $html[] = "<$tipo>";
                $lista = $tipo;
            }
            $html[] = '<li>' . en_linea($m[2]) . '</li>';
            continue;
        }
        $cerrar_l();
        if (preg_match('/^>\s?(.*)$/', $t, $m)) {
            $cerrar_p();
            $html[] = '<blockquote><p>' . en_linea($m[1]) . '</p></blockquote>';
            continue;
        }
        $parrafo[] = en_linea($t);
    }
    $cerrar_p();
    $cerrar_l();
    return implode("\n", $html);
}

function en_linea(string $t): string
{
    $t = h($t);
    $t = preg_replace_callback('~\[([^\]]+)\]\((https?://[^\s)]+)\)~', function ($m) {
        $url = html_entity_decode($m[2], ENT_QUOTES, 'UTF-8');
        $externo = !preg_match('~^https?://(www\.)?cardioduarte\.com~i', $url);
        return '<a href="' . h($url) . '"' . ($externo ? ' target="_blank" rel="noopener"' : '') . '>' . $m[1] . '</a>';
    }, $t) ?? $t;
    $t = preg_replace('/\*\*(.+?)\*\*/u', '<strong>$1</strong>', $t) ?? $t;
    $t = preg_replace('/(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])/u', '<em>$1</em>', $t) ?? $t;
    return $t;
}

function lectura(string $md): string
{
    $n = count(preg_split('/\s+/u', trim($md), -1, PREG_SPLIT_NO_EMPTY) ?: []);
    return max(1, (int) round($n / 200)) . ' min';
}

function chip(array $e): string
{
    $dur = !empty($e['duracion']) ? ' · ' . h($e['duracion']) : '';
    if ($e['tipo'] === 'podcast') {
        return '<span class="bl-tipo pod">' . MIC . 'Pódcast' . $dur . '</span>';
    }
    if ($e['tipo'] === 'video') {
        return '<span class="bl-tipo pod">' . VID . 'Video' . $dur . '</span>';
    }
    return '<span class="bl-tipo">Artículo · ' . lectura($e['cuerpo']) . '</span>';
}

function foto_html(array $e, bool $principal = false): string
{
    $jpg = foto_valida($e['imagen'] ?? '') ? $e['imagen'] : '/assets/img/dr-duarte.jpg';
    $webp = preg_replace('/\.jpg$/', '.webp', $jpg);
    $src = is_file(public_html() . $webp) ? '<source srcset="' . h($webp) . '" type="image/webp">' : '';
    $alt = h(($e['imagen_alt'] ?? '') !== '' ? $e['imagen_alt'] : $e['titulo']);
    $carga = $principal ? 'fetchpriority="high"' : 'loading="lazy" decoding="async"';
    return "<picture>$src<img src=\"" . h($jpg) . "\" alt=\"$alt\" $carga></picture>";
}

function tarjeta(array $e, bool $destacada): string
{
    $cls = $destacada ? 'bl-card bl-dest reveal' : 'bl-card reveal';
    return '<a class="' . $cls . '" href="' . h($e['slug']) . '/" data-tipo="' . h($e['tipo']) . '">' . foto_html($e)
         . '<div class="bl-body"><div class="bl-meta">' . chip($e) . '<span>' . fecha_larga($e['fecha']) . '</span></div>'
         . '<h3>' . h($e['titulo']) . '</h3><p>' . h($e['resumen']) . '</p></div></a>';
}

function plantilla(string $nombre): string
{
    $f = __DIR__ . '/../plantillas/' . $nombre;
    if (!is_file($f)) {
        throw new RuntimeException("Falta la plantilla $nombre: vuelva a subir la carpeta admin.");
    }
    return (string) file_get_contents($f);
}

function pagina_listado(array $pub): string
{
    $tpl = plantilla('listado.html');
    if (!$pub) {
        $tarjetas = '<div class="bl-vacio"><h2>Muy pronto</h2><p class="lead">Estamos preparando los primeros artículos, videos y episodios del Dr. Duarte.</p></div>';
        return str_replace(['<!--FILTROS-->', '<!--TARJETAS-->'], ['', $tarjetas], $tpl);
    }
    $pub = array_values($pub);
    $filtros = '';
    $hay = [];
    foreach ($pub as $e) {
        $hay[$e['tipo']] = true;
    }
    if (count($hay) > 1) {
        $filtros = '<div class="bl-filtros" role="group" aria-label="Filtrar"><button type="button" data-f="todo" aria-pressed="true">Todo</button>';
        foreach (['articulo' => 'Artículos', 'video' => 'Videos', 'podcast' => 'Pódcast'] as $k => $t) {
            if (isset($hay[$k])) {
                $filtros .= '<button type="button" data-f="' . $k . '" aria-pressed="false">' . $t . '</button>';
            }
        }
        $filtros .= '</div>';
    }
    $tarjetas = tarjeta($pub[0], true);
    if (count($pub) > 1) {
        $tarjetas .= '<div class="bl-grid">' . implode('', array_map(fn ($e) => tarjeta($e, false), array_slice($pub, 1))) . '</div>';
    }
    return str_replace(['<!--FILTROS-->', '<!--TARJETAS-->'], [$filtros, $tarjetas], $tpl);
}

function pagina_entrada(array $e, bool $vista_previa = false): string
{
    $sitio = rtrim(config()['sitio'] ?? 'https://www.cardioduarte.com', '/');
    $url = "$sitio/blog/{$e['slug']}/";
    $medio = $e['tipo'] !== 'articulo';
    $img = foto_valida($e['imagen'] ?? '') ? $e['imagen'] : '/assets/img/dr-duarte.jpg';
    $og = preg_replace(['~^/assets/img/~', '~\.jpg$~'], '', $img);
    $revisado = $e['revisado']['fecha'] ?? $e['fecha'];
    $ld_e = ['@type' => $e['tipo'] === 'podcast' ? 'PodcastEpisode' : ($e['tipo'] === 'video' ? 'VideoObject' : 'BlogPosting'),
             'headline' => $e['titulo'], 'name' => $e['titulo'], 'description' => $e['resumen'],
             'datePublished' => $e['fecha'], 'dateModified' => substr($revisado, 0, 10), 'url' => $url, 'image' => $sitio . $img,
             'inLanguage' => 'es-CO', 'author' => ['@id' => "$sitio/#doctor"], 'publisher' => ['@id' => "$sitio/#clinica"]];
    [$src, $alto] = $medio ? reproductor($e['enlace'] ?? '') : ['', 0];
    if (!$medio) {
        $ld_e['reviewedBy'] = ['@id' => "$sitio/#doctor"];
    } elseif ($e['tipo'] === 'video') {
        $ld_e += ['uploadDate' => $e['fecha'], 'thumbnailUrl' => $sitio . $img] + ($src ? ['embedUrl' => strtok($src, '?')] : []);
    } elseif (!empty($e['enlace'])) {
        $ld_e['associatedMedia'] = ['@type' => 'MediaObject', 'contentUrl' => $e['enlace']];
    }
    $ld = ['@context' => 'https://schema.org', '@graph' => [
        ['@type' => 'MedicalClinic', '@id' => "$sitio/#clinica", 'name' => 'CARDIODUARTE', 'url' => "$sitio/"],
        ['@type' => 'Physician', '@id' => "$sitio/#doctor", 'name' => 'Néstor Ricardo Duarte Suárez', 'url' => "$sitio/dr-nestor-ricardo-duarte-suarez/"],
        $ld_e,
        ['@type' => 'BreadcrumbList', 'itemListElement' => [
            ['@type' => 'ListItem', 'position' => 1, 'name' => 'Inicio', 'item' => "$sitio/"],
            ['@type' => 'ListItem', 'position' => 2, 'name' => 'Blog', 'item' => "$sitio/blog/"],
            ['@type' => 'ListItem', 'position' => 3, 'name' => $e['titulo'], 'item' => $url]]]]];
    $player = '';
    if ($src) {
        $accion = $e['tipo'] === 'video' ? 'Ver el video' : 'Escuchar el episodio';
        $dur = !empty($e['duracion']) ? h($e['duracion']) . ' · ' : '';
        $player = '<div class="player" data-src="' . h($src) . '" data-alto="' . $alto . '" data-ev="' . ($e['tipo'] === 'video' ? 'ver_video' : 'escuchar_podcast') . '">'
                . '<button type="button" aria-label="' . $accion . '">' . PLAY . '</button><div><b>' . $accion . '</b><small>' . $dur
                . '<a href="' . h($e['enlace']) . '" target="_blank" rel="noopener">abrir en la aplicación</a></small></div></div>';
    }
    $portada = $medio ? '' : '<div class="art-cover">' . foto_html($e, true) . '</div>';
    $rep = [
        '%%TITLE%%' => h($e['titulo'] . ' | CARDIODUARTE'), '%%DESC%%' => h($e['resumen']), '%%SLUG%%' => h($e['slug']), '%%OGIMG%%' => h($og),
        '%%LD%%' => json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG),
        '%%CAT%%' => h(CATEGORIAS[$e['categoria']] ?? 'Blog'), '%%CHIP%%' => chip($e), '%%TITULO%%' => h($e['titulo']),
        '%%RESUMEN%%' => h($e['resumen']), '%%PUBLICADO%%' => fecha_larga($e['fecha']), '%%REVISADO%%' => fecha_larga($revisado),
        '<!--PLAYER-->' => $player, '<!--PORTADA-->' => $portada, '<!--CUERPO-->' => markdown($e['cuerpo']),
        '%%URLQ%%' => rawurlencode($e['titulo'] . ' ' . $url), '%%URL%%' => rawurlencode($url),
    ];
    $html = strtr(plantilla('entrada.html'), $rep);
    if (!$medio && foto_valida($e['imagen'] ?? '') && is_file(public_html() . preg_replace('/\.jpg$/', '.webp', $img))) {
        $pre = '<link rel="preload" as="image" href="' . h(preg_replace('/\.jpg$/', '.webp', $img)) . '" type="image/webp" fetchpriority="high">' . "\n";
        $html = preg_replace('/<style>/', $pre . '<style>', $html, 1) ?? $html;
    }
    if ($vista_previa) {
        $aviso = '<div style="position:sticky;top:0;z-index:100;background:#9A5B00;color:#fff;font:600 14px/1.4 system-ui;padding:10px 16px;text-align:center">'
               . 'Vista previa: así se verá. Esta página no está publicada.</div>';
        $html = preg_replace('/<body>/', '<body>' . $aviso, $html, 1) ?? $html;
        $html = str_replace('content="index, follow, max-image-preview:large"', 'content="noindex"', $html);
    }
    return $html;
}

/** Vuelve a escribir /blog/ completo: listado, una carpeta por entrada publicada y sitemap-blog.xml. */
function regenerar(): int
{
    $pub = array_filter(entradas(), 'publicada');
    $base = public_html() . '/blog';
    if (!is_dir($base)) {
        mkdir($base, 0755, true);
    }
    $lock = fopen(datos_dir() . '/regenerar.lock', 'c');
    flock($lock, LOCK_EX);
    try {
        $manifiesto = datos_dir() . '/blog-generado.json';
        $antes = leer_json($manifiesto);
        $ahora = [];
        foreach ($pub as $e) {
            $d = "$base/{$e['slug']}";
            if (!is_dir($d)) {
                mkdir($d, 0755);
            }
            escribir("$d/index.html", pagina_entrada($e));
            $ahora[] = $e['slug'];
        }
        escribir("$base/index.html", pagina_listado($pub));
        // quitar de la web lo que se despublicó o borró (solo carpetas que creó el panel)
        foreach (array_diff($antes, $ahora) as $s) {
            if (preg_match('/^[a-z0-9-]+$/', $s) && is_file("$base/$s/index.html")) {
                unlink("$base/$s/index.html");
                @rmdir("$base/$s");
            }
        }
        guardar_json($manifiesto, $ahora);
        $sitio = rtrim(config()['sitio'] ?? 'https://www.cardioduarte.com', '/');
        $xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n"
             . "<url><loc>$sitio/blog/</loc><lastmod>" . hoy() . "</lastmod></url>\n";
        foreach ($pub as $e) {
            $xml .= '<url><loc>' . h("$sitio/blog/{$e['slug']}/") . '</loc><lastmod>' . h(substr($e['revisado']['fecha'] ?? $e['fecha'], 0, 10)) . "</lastmod></url>\n";
        }
        escribir(public_html() . '/sitemap-blog.xml', $xml . "</urlset>\n");
        escribir(datos_dir() . '/ultima-regeneracion.txt', hoy());
    } finally {
        flock($lock, LOCK_UN);
        fclose($lock);
    }
    return count($pub);
}

/** Regenera si hoy todavía no se hizo (para que las programadas salgan aunque no haya tarea programada). */
function regenerar_si_toca(): void
{
    $f = datos_dir() . '/ultima-regeneracion.txt';
    if (!is_file($f) || trim((string) file_get_contents($f)) !== hoy()) {
        regenerar();
    }
}
