# Desarrollo de Simply Images

Si distribuyes una variante propia, usa tu propio identificador de Firefox y adapta las comprobaciones de identidad antes de firmarla.

## Chrome de escritorio

Ejecuta `python3 build.py chrome` desde la raíz. La generación de iconos PNG a partir de `extension/icon.svg` requiere PyGObject, GdkPixbuf y el cargador SVG. El ZIP de Chrome contiene los mismos archivos que la carpeta descomprimida.

En `chrome://extensions/`, activa **Modo de desarrollador**, pulsa **Cargar descomprimida** y selecciona `dist/chrome/`. Conserva esa carpeta mientras uses la extensión. Después de cada cambio vuelve a generar el paquete, pulsa **Recargar** en la tarjeta de Simply Images y actualiza las pestañas de Google Imágenes.

## Firefox de escritorio

1. Escribe `about:debugging#/runtime/this-firefox` en la barra de direcciones.
2. Pulsa **Cargar complemento temporal…** y selecciona `dist/Simply-Images-1.2.1.xpi`. También puedes seleccionar `extension/manifest.json` si estás editando el código.
3. Abre [Google Imágenes](https://www.google.com/imghp) y haz una búsqueda. Si ya tenías resultados abiertos, recarga la pestaña.
4. Pulsa una foto. El botón **Simply Images** de la esquina inferior derecha permite recuperar la vista de Google en esa pestaña. La preferencia se restablece al recargar.

La [instalación temporal](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/) termina al reiniciar el navegador. El archivo `dist/Simply-Images-1.2.1.xpi` generado por `build.py` está sin firmar. Para instalarlo de forma permanente en Firefox estándar hace falta la [firma de Mozilla](https://extensionworkshop.com/documentation/publish/signing-and-distribution-overview/), que admite distribución privada.

## Desarrollo

Edita los archivos de `extension/`. Ejecuta `python3 build.py` para Firefox o `python3 build.py all` para ambos navegadores. El visor y sus estilos se comparten. El empaquetado de Chrome adapta el manifiesto y los iconos sin modificar los originales.

Ejecuta `python3 tests/check.py` con Python 3, OpenSSL y `firefox-esr`. La prueba instala el paquete temporalmente en un perfil desechable y usa páginas HTTPS sintéticas servidas en el equipo. Solo el perfil de prueba resuelve los dominios de prueba como locales y acepta el certificado temporal. Comprueba los controles, el alcance, las peticiones de originales y el diseño a 320, 360 y 1280 píxeles. Las vistas de prueba se generan en `work/` y quedan fuera de Git.

## Firma privada y actualizaciones manuales

La firma usa `web-ext` 10.10.0 con el canal `unlisted`. Mozilla recibe el código de los cinco archivos del visor para revisarlo y firmarlo. El complemento no se lista en la tienda. No hay servidor de actualizaciones.

Desde la raíz del proyecto, en el PC de desarrollo con Firefox ESR y KDE:

1. Ejecuta `python3 firma.py comprobar` para validar la versión y probar el visor sin subirlo.
2. La primera vez, entra en [Credenciales de la API de Mozilla](https://addons.mozilla.org/developers/addon/api/key/). Inicia sesión y genera el acceso si hace falta. Ejecuta `python3 firma.py configurar` y pega **JWT issuer** y **JWT secret**, en ese orden, en las ventanas locales. El llavero del escritorio guarda ambos datos. No los incluyas en el chat, el código, el historial del terminal ni archivos del repositorio.
3. Ejecuta `python3 firma.py firmar`. Tras las pruebas, el comando envía la extensión para la firma privada. Una vez descargada compara el contenido y comprueba la instalación normal en un perfil temporal de Firefox con verificación de firma. La copia lista para instalar queda en `dist/Simply-Images-<versión>-firmada.xpi` para esta versión.
4. Abre `about:addons`, pulsa el engranaje y elige **Instalar complemento desde archivo…**. Selecciona la copia terminada en `-firmada.xpi`.

Si la revisión sigue pendiente, usa `python3 firma.py recuperar`. Consulta la versión exacta enviada como privada sin crear otro envío. Cuando esté aprobada, descarga el XPI, contrasta su SHA-256 con el de Mozilla y comprueba su contenido y la instalación en Firefox. Si ya lo descargaste desde [Mis complementos](https://addons.mozilla.org/developers/addons), también puedes usar `python3 firma.py verificar /ruta/al/archivo.xpi`.

Para una actualización, conserva el identificador de Simply Images, aumenta `version` en `extension/manifest.json`, vuelve a firmar e instala el nuevo archivo. Las pruebas y `build.py` generan exclusivamente la copia sin firmar. No sustituyen la firmada.

### Herramientas de firma

Se necesitan Node.js 20 o posterior, Python 3 con PyGObject y libsecret, KDialog y un llavero compatible con Secret Service. Las dependencias de desarrollo se instalan localmente en `tools/` con `pnpm --dir tools install --frozen-lockfile --ignore-scripts`. No se incluyen en el XPI. Ejecuta `python3 -m unittest discover -s tests` para comprobar los límites del envío sin acceder al llavero ni a Mozilla.
