# Lupa para Google Imágenes

Extensión local para Firefox 140 o posterior. Pulsa una miniatura para verla en grande y recorrer los resultados sin perder la posición de la búsqueda.

## Instalar la versión firmada

Abre `about:addons` en Firefox y pulsa el engranaje. Elige **Instalar complemento desde archivo…**, selecciona `dist/Lupa-1.0.0-firmada.xpi` y confirma con **Añadir**. Recarga las pestañas de Google Imágenes que estuvieran abiertas. Si todavía tienes activa la prueba temporal de Lupa, quítala desde `about:debugging#/runtime/this-firefox` antes de instalar el paquete firmado.

## Prueba temporal durante el desarrollo

1. Escribe `about:debugging#/runtime/this-firefox` en la barra de direcciones.
2. Pulsa **Cargar complemento temporal…** y selecciona `dist/Lupa-1.0.0.xpi`. También puedes seleccionar `extension/manifest.json` si estás editando el código.
3. Abre [Google Imágenes](https://www.google.com/imghp) y haz una búsqueda. Si ya tenías resultados abiertos, recarga la pestaña.
4. Pulsa una foto. El botón **Lupa** de la esquina inferior derecha permite recuperar la vista de Google en esa pestaña. La preferencia se restablece al recargar.

La [instalación temporal](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/) termina al reiniciar el navegador. El archivo `dist/Lupa-1.0.0.xpi` generado por `build.py` está sin firmar. Para instalarlo de forma permanente en Firefox estándar hace falta la [firma de Mozilla](https://extensionworkshop.com/documentation/publish/signing-and-distribution-overview/), que admite distribución privada.

## Controles

| Acción | Control |
|---|---|
| Anterior y siguiente | ← y →, botones laterales o deslizar horizontalmente con la foto ajustada |
| Pantalla completa | F |
| Mostrar u ocultar información | I |
| Ampliar y reducir | Rueda, +, − o doble clic |
| Mover la foto ampliada | Arrastrar |
| Volver a ajustar | 0 o porcentaje de zoom |
| Cerrar | Esc o botón de cierre |
| Copiar o guardar la foto visible | Botón derecho sobre la foto y menú de Firefox |

**Abrir imagen** abre la dirección original y **Visitar** abre su página. El icono de enlace copia la dirección. El de Lens envía la URL de la foto a Google Lens al pulsarlo. Los controles que requieren un enlace solo aparecen si está disponible.

La extensión ordena las filas compatibles en cuadrícula y oculta los anuncios y las búsquedas relacionadas que reconoce. Conserva la disposición de Google en grupos mixtos. Si Google no proporciona el enlace, es HTTP o el servidor rechaza la carga, se mantiene la miniatura con el aviso **Vista previa**. Si solo se ve la miniatura, el menú contextual copia o guarda esa resolución.

## Privacidad

- El manifiesto limita los scripts de contenido a rutas de búsqueda HTTPS en `www.google.com` y `www.google.es`. El código comprueba que la ruta sea `/search` y la búsqueda tenga `udm=2` o el parámetro antiguo `tbm=isch`. Firefox presenta los permisos por dominio.
- Sin permisos generales de sitios, historial, cookies, almacenamiento, descargas ni portapapeles. Sin analítica, servidores propios, librerías externas ni procesos en segundo plano.
- Lupa no precarga originales al pasar el ratón. Al abrir una foto, Firefox pide la imagen HTTPS al servidor de origen sin enviar la cabecera de referencia. El servidor puede ver tu IP y se aplican las políticas de cookies de Firefox. Esta carga ordinaria de una imagen no otorga a la extensión acceso a otras páginas.
- Los diseños de Google cambian. Si un resultado no se reconoce, usa **Lupa** para desactivar el visor o recarga la búsqueda.

## Desarrollo

Desde la raíz, ejecuta `python3 build.py` para crear el paquete a partir de los cinco archivos de `extension/`.

Ejecuta `python3 tests/check.py` con Python 3, OpenSSL y `firefox-esr`. La prueba instala el paquete temporalmente en un perfil desechable y usa páginas HTTPS sintéticas servidas en el equipo. Solo el perfil de prueba resuelve los dominios de prueba como locales y acepta el certificado temporal. Comprueba los controles, el alcance, las peticiones de originales y el diseño a 320, 360 y 1280 píxeles. Las vistas de prueba se generan en `work/` y quedan fuera de Git.

## Firma privada y actualizaciones manuales

La firma usa `web-ext` 10.10.0 con el canal `unlisted`. Mozilla recibe el código de los cinco archivos del visor para revisarlo y firmarlo. El complemento no se lista en la tienda. No hay servidor de actualizaciones.

Desde la raíz del proyecto, en el PC de desarrollo con Firefox ESR y KDE:

1. Ejecuta `python3 firma.py comprobar` para validar la versión y probar el visor sin subirlo.
2. La primera vez, entra en [Credenciales de la API de Mozilla](https://addons.mozilla.org/developers/addon/api/key/). Inicia sesión y genera el acceso si hace falta. Ejecuta `python3 firma.py configurar` y pega **JWT issuer** y **JWT secret**, en ese orden, en las ventanas locales. El llavero del escritorio guarda ambos datos. No los incluyas en el chat, el código, el historial del terminal ni archivos del repositorio.
3. Ejecuta `python3 firma.py firmar`. Tras las pruebas, el comando envía la extensión para la firma privada. Una vez descargada compara el contenido y comprueba la instalación normal en un perfil temporal de Firefox con verificación de firma. La copia lista para instalar queda en `dist/Lupa-1.0.0-firmada.xpi` para esta versión.
4. Abre `about:addons`, pulsa el engranaje y elige **Instalar complemento desde archivo…**. Selecciona la copia terminada en `-firmada.xpi`.

Si la revisión sigue pendiente, usa `python3 firma.py recuperar`. Consulta la versión exacta enviada como privada sin crear otro envío. Cuando esté aprobada, descarga el XPI, contrasta su SHA-256 con el de Mozilla y comprueba su contenido y la instalación en Firefox. Si ya lo descargaste desde [Mis complementos](https://addons.mozilla.org/developers/addons), también puedes usar `python3 firma.py verificar /ruta/al/archivo.xpi`.

Para una actualización, conserva el identificador de Lupa, aumenta `version` en `extension/manifest.json`, vuelve a firmar e instala el nuevo archivo. Las pruebas y `build.py` generan exclusivamente la copia sin firmar. No sustituyen la firmada.

### Herramientas de firma

Se necesitan Node.js 20 o posterior, Python 3 con PyGObject y libsecret, KDialog y un llavero compatible con Secret Service. Las dependencias de desarrollo se instalan localmente en `tools/` con `pnpm --dir tools install --frozen-lockfile --ignore-scripts`. No se incluyen en el XPI. Ejecuta `python3 -m unittest discover -s tests` para comprobar los límites del envío sin acceder al llavero ni a Mozilla.
