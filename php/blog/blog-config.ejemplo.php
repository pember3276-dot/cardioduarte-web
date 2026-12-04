<?php
/**
 * CARDIODUARTE · Correos autorizados para el panel del blog (www.CARDIODUARTE.com/admin/)
 *
 * Copie este archivo como  domains/cardioduarte.com/blog-config.php  (FUERA de public_html)
 * y escriba los correos reales. Solo estos correos reciben código para entrar.
 *
 * Roles:
 *   'admin'  → todo: entradas, fotos, registro de cambios. (Daniel)
 *   'medico' → escribe y es el ÚNICO que aprueba el contenido para que salga en la web. (Dr. Duarte)
 *   'editor' → escribe, sube fotos y deja listo para revisión. (Xiomara)
 *
 * Para quitar el acceso a alguien, borre su línea y guarde: su sesión se cierra sola.
 */
return [
    'usuarios' => [
        'correo-de-daniel@ejemplo.com'  => ['nombre' => 'Daniel', 'rol' => 'admin'],
        'correo-del-doctor@ejemplo.com' => ['nombre' => 'Dr. Néstor Ricardo Duarte', 'rol' => 'medico'],
        'correo-de-xiomara@ejemplo.com' => ['nombre' => 'Xiomara', 'rol' => 'editor'],
    ],
    // Cuenta que envía los códigos (debe existir en Hostinger Mail).
    'remitente' => 'gerencia@cardioduarte.com',
    'nombre_remitente' => 'CARDIODUARTE',
];
