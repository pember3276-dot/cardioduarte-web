<?php
/**
 * Copia de ejemplo. El archivo real se llama himed-config.php y va en Hostinger
 * FUERA de public_html: domains/cardioduarte.com/himed-config.php
 * Nunca subir el archivo real a GitHub.
 */
return [
    'entorno' => 'pruebas',          // 'pruebas' (demo de HiMed) o 'produccion'

    // API Autoagendamiento (HiMed Web → Cliente → Administración de APIs)
    'codigo_servicio' => '',
    'token' => '',

    // API Demográficos (misma ruta en HiMed Web)
    'api_key' => '',

    // Agenda que se publica en la web
    'id_sede' => 0,                  // id de la sede (listarSedes)
    'id_usuario' => '',              // número de documento del Dr. en HiMed
    'modalidad' => 1,                // 1 = presencial
    'tipos_cita' => [],              // ids de tipos de cita permitidos en la web; vacío = todos
    'dias' => 30,                    // días hacia adelante que se muestran (máximo 60)
    'anticipacion_horas' => 12,      // no ofrecer horarios con menos de estas horas
];
