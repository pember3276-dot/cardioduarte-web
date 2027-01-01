<?php
// Instalador de un solo uso del panel del blog CARDIODUARTE. Se borra solo al terminar.
$base = 'https://raw.githubusercontent.com/pember3276-dot/cardioduarte-web/e3ec8d5f275f99d09ed0eb0ef671a22df7989312/';
$files = [
    'admin/.htaccess' => 'ca5f4e272ba9f0731efe4d52d25015e34ecf74d6a98803d1e28f20baa9b5a191',
    'admin/admin.css' => '7a2b35fa31ba6714618e4754aa6a22313ee881894130ddf6aa673825acb59fbf',
    'admin/admin.js' => '5f43f4ee5f4f9dbe4f2514769847737c59c00ec4c49cb71336510b4b222b92cd',
    'admin/index.php' => '3f91f027e9f568de4dae79aeedb6cc154275413c6a01a621fb8f061917741c7c',
    'admin/lib/.htaccess' => 'fa28d421a28ed9b6f4b997d5119c2b8adbacff6e2dd119a179b71230f9664934',
    'admin/lib/nucleo.php' => 'bedfb97a27ecee67372d3a979dac1c12d6489b8ce205eab57bca709343c9a8e1',
    'admin/lib/publicar.php' => '86b5070f9dca2564de178c4865bbb1c1147196d590b2ee3918d7dd3dd4df91b3',
    'admin/lib/vistas.php' => 'ecbd7e977e890a6585a3620557086bb7d6148b15507d4184b0712f0af67fab28',
    'admin/plantillas/.htaccess' => 'fa28d421a28ed9b6f4b997d5119c2b8adbacff6e2dd119a179b71230f9664934',
    'admin/plantillas/entrada.html' => 'c4906a94beb0c7c9a37ad4bf22b21c6e67e69df16cf6f9460708a1c4f901a2b7',
    'admin/plantillas/listado.html' => 'fb09edfdcd139bad7bb9a2aa876bb0f98b6a086688524c0743ba8c13b7933149',
    'admin/semilla/.htaccess' => 'fa28d421a28ed9b6f4b997d5119c2b8adbacff6e2dd119a179b71230f9664934',
    'admin/semilla/ecocardiograma-que-es-y-como-prepararse.json' => 'aa125b5c09350ef3a8ce126a0a37f615d0b986ad9dee003c83abb89720e4f376',
    'admin/semilla/holter-24-horas-que-esperar.json' => '402c70de6ecf0530c3981565adcfaa6798bfb80f199397fb10865740e12001dc',
    'admin/semilla/mapa-presion-arterial-24-horas.json' => '3eacd72b998384828536c249f096edd5433d655cef1a79aa7d71a607bf305857',
    'admin/semilla/podcast-01-palpitaciones.json' => '603f0d231c771ae982380bfa09bdf078e5f620c07074ab84f81dff7bda4d0620',
    'assets/img/v-recep2.jpg' => 'a1b66601e7ba18b69a1d4209405cfb0724425a2e8e54b01ce2c441542800071f',
    'assets/img/v-recep2.webp' => '7c3247e9565914aece63ec35c21533ff132f5636abbb7706ff69ca2085dd78b6',
    'robots.txt' => 'f2266c95fb648ee5a7cfdac36e25fd759ee950ac0f3db9f01fe0e1408417d377',
];
function bajar($u) {
    if (function_exists('curl_init')) { $c = curl_init($u); curl_setopt_array($c, [CURLOPT_RETURNTRANSFER => 1, CURLOPT_FOLLOWLOCATION => 1, CURLOPT_TIMEOUT => 30]); $r = curl_exec($c); curl_close($c); return $r; }
    return @file_get_contents($u);
}
header('Content-Type: text/plain; charset=utf-8');
$ok = 0;
foreach ($files as $f => $h) {
    $d = bajar($base . $f);
    if ($d === false || hash('sha256', $d) !== $h) { echo "ERROR $f\n"; continue; }
    $dest = dirname($_SERVER['SCRIPT_FILENAME']) . '/' . $f;
    if (!is_dir(dirname($dest))) mkdir(dirname($dest), 0755, true);
    file_put_contents($dest, $d);
    $ok++;
}
echo "INSTALADOS $ok de " . count($files) . "\n";
if ($ok === count($files)) { unlink($_SERVER['SCRIPT_FILENAME']); echo "INSTALADOR BORRADO\n"; }
