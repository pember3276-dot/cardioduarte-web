# Agenda en línea con HiMed

`agenda.php` se publica en `public_html/api/agenda.php` (lo copia `python3 src/build.py` a `dist/hostinger/api/`).
Hace de intermediario entre la web y las API de HiMed para que las llaves nunca lleguen al navegador.

## Instalar en Hostinger
1. En HiMed Web generar las llaves de **API Autoagendamiento** (código de servicio + token) y **API Demográficos** (api_key):
   Cliente → Permisos y Perfiles → activar "Administración de APIs"; luego Cliente → Administración de APIs → Ver detalle → Generar llave.
2. En HiMed Web configurar los horarios que se abren a la web: Actores → Usuarios → "Horario del usuario" (sede, días, hora inicio/fin, duración).
3. En el Administrador de archivos de Hostinger crear `domains/cardioduarte.com/himed-config.php` (un nivel arriba de `public_html`)
   copiando `himed-config.ejemplo.php` y llenando las llaves, la sede y el documento del Dr.
4. Probar con `'entorno' => 'pruebas'`; cuando todo funcione, cambiar a `'produccion'` con las llaves de producción.
5. En `src/datos.py` poner `HIMED_AGENDA = True`, generar y subir.

Si falta el archivo de configuración o alguna llave, `agenda.php` responde 503 y la web solo muestra el botón de Doctoralia.

## Modo de instalación
Mientras `id_sede` sea 0, `agenda.php` solo responde `?accion=diagnostico`: lista sedes, especialidades,
profesionales (documento enmascarado, y si coincide con `id_usuario`) y tipos de cita. No muestra llaves.
Con eso se llena `id_sede` (y `tipos_cita` si se quieren limitar). Después el diagnóstico queda apagado.

## Qué hace
- `GET ?accion=horarios`: horarios libres (consultarDisponibilidad), cache de 60 s.
- `GET ?accion=tipos`: tipos de cita (listarTiposCitas), cache de 1 h.
- `POST ?accion=reservar`: verifica que el horario siga libre, crea el paciente si no existe (API Demográficos) y crea la cita (CrearCita). Límite de 5 reservas por hora por conexión. No guarda datos de pacientes.
