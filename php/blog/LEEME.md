# Panel del blog, videos y pódcast · www.CARDIODUARTE.com/admin/

Panel propio en Hostinger (PHP), sin GitHub y sin contraseñas. Entra solo quien esté en la lista de correos
autorizados: escribe su correo, recibe un código de 6 dígitos (vale 10 minutos, un solo uso) y entra.

## Cómo funciona

- El consultorio crea artículos, videos (YouTube) o episodios de pódcast (Spotify o YouTube) desde el panel.
- Una entrada sale en www.CARDIODUARTE.com/blog/ solo si: está marcada **Publicar en la web**, la **aprobó el médico**
  y ya llegó su **fecha**. Si alguien cambia el texto después de la aprobación, vuelve a quedar pendiente.
- Al guardar, el panel escribe páginas HTML estáticas en `public_html/blog/` y `public_html/sitemap-blog.xml`
  (la web sigue igual de rápida). Las fotos se reducen y se guardan en JPG y WebP en `public_html/assets/img/blog/`.
- La primera vez que alguien entra, se cargan como **borradores** 4 textos de ejemplo para que el doctor los revise.

## Archivos

| Dónde (Hostinger) | Qué |
|---|---|
| `public_html/admin/` | el panel (copia de `dist/hostinger/admin/`, incluye `plantillas/`) |
| `domains/cardioduarte.com/blog-config.php` | correos autorizados y roles (fuera de public_html, **no** va en el repositorio) |
| `domains/cardioduarte.com/blog-datos/` | entradas, códigos, registro de cambios (lo crea el panel solo) |
| `public_html/blog/`, `public_html/sitemap-blog.xml` | lo publicado (lo escribe el panel) |

## Instalación (una sola vez)

1. `python3 src/build.py` y subir `dist/hostinger/admin/` a `public_html/admin/` con el Administrador de archivos
   (incluidos los `.htaccess`).
2. Copiar `php/blog/blog-config.ejemplo.php` como `domains/cardioduarte.com/blog-config.php` y escribir los correos reales.
3. Abrir www.CARDIODUARTE.com/admin/, pedir el código y entrar. Si el código no llega, revisar Spam y que
   `remitente` sea una cuenta existente de Hostinger Mail.
4. Opcional, para que las entradas con fecha futura salgan solas aunque nadie entre ese día:
   hPanel → Avanzado → Cron Jobs → diario 6:00 →
   `php /home/USUARIO/domains/cardioduarte.com/public_html/admin/index.php regenerar`
   (sin el cron, se publican al primer ingreso al panel ese día).
5. Cuando la primera entrada esté publicada: `BLOG_ACTIVO = True` en `src/datos.py`, `python3 src/build.py` y volver a
   subir la web (agrega «Blog» al menú, `/blog/` al sitemap y `sitemap-blog.xml` a robots.txt). Al re-subir la web
   **no** borrar `public_html/blog/`, `public_html/sitemap-blog.xml` ni `public_html/assets/img/blog/`.

## Seguridad

- Código de un solo uso guardado con `password_hash`, 10 minutos, 5 intentos; límites por IP y por correo.
  La pantalla no revela si un correo está autorizado.
- Sesión: cookie `HttpOnly`, `Secure`, `SameSite=Strict`, solo en `/admin/`; se cierra a las 3 h sin uso o 12 h en total.
- Todos los formularios con token CSRF; cabeceras CSP, `X-Frame-Options`, `noindex`.
- Fotos re-codificadas con GD (se descarta cualquier contenido que no sea imagen); la carpeta de fotos no ejecuta scripts.
- `lib/`, `plantillas/` y `semilla/` no se pueden abrir desde el navegador.
- Registro de cambios (quién creó, editó, aprobó o borró) visible para el administrador.

## Pruebas locales

```
python3 src/build.py
export CD_BLOG_PUBLIC=/tmp/pub CD_BLOG_CONFIG=/tmp/blog-config.php CD_BLOG_DATOS=/tmp/blog-datos CD_BLOG_PRUEBA=1
php -S 127.0.0.1:8080 -t dist/hostinger
```

Con `CD_BLOG_PRUEBA=1` el código no se envía por correo: queda en `blog-datos/ultimo-codigo.txt`. Nunca usarlo en Hostinger.
