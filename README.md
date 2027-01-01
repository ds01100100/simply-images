<img src="extension/icon.svg" width="72" alt="">

# Simply Images

Firefox 140+ · Chrome · [MIT](LICENSE)

Español · [English](README.en.md)

## Resumen

Abre fotos de Google Imágenes en grande y recorre los resultados con las flechas. Sin precargas ni seguimiento.

## Descripción

¿Buscas la foto adecuada entre decenas de resultados? Abre una miniatura y usa las flechas para comparar las imágenes sin ir y venir entre pestañas.

El visor se adapta al tema claro u oscuro de tu navegador.

- Recorre los resultados con ← y → o con los botones laterales.
- Amplía con la rueda o con doble clic. Arrastra para explorar los detalles y pulsa 0 para ajustar la imagen.
- Al ampliar, los controles que cubren la foto se ocultan tras 1,5 segundos de inactividad. Mueve el puntero o toca la pantalla para recuperarlos.
- Pulsa F para ver a pantalla completa e I para mostrar u ocultar la información.
- Copia el enlace, visita la página de origen o abre la imagen en otra pestaña.
- Pulsa Esc o haz clic en el fondo para volver al mosaico.

Simply Images reorganiza las filas compatibles y oculta los bloques de anuncios y búsquedas relacionadas que reconoce. Pulsa Simply Images en la esquina inferior derecha para recuperar la vista de Google hasta que recargues la página.

Funciona en los resultados de imágenes de www.google.com y www.google.es. Al seleccionar una foto, el navegador intenta cargar el original desde el sitio que lo aloja. Si el sitio lo impide, verás la vista previa. Solo si eliges Google Lens se envía a Google la dirección completa de la imagen para buscar coincidencias. Sin cuenta propia ni seguimiento.

Proyecto independiente de código abierto, sin afiliación con Google o Mozilla.

## Instalación desde las tiendas oficiales

- **Chrome** · [Instalar desde Chrome Web Store](https://chromewebstore.google.com/detail/simply-images/ikddahlpfddmblmghhgcgfnbcfpeiokj)
- **Firefox** · [Instalar desde Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/simply-images/)

También puedes consultar las [instrucciones de instalación manual](#instalación-manual).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/desktop-dark.png">
  <img src="docs/desktop.png" alt="Visor de Simply Images con un paisaje de montaña sobre el mosaico desenfocado">
</picture>

*Capturas con resultados simulados · [Firefox en modo claro](docs/desktop.png) · [Chrome en modo oscuro](docs/desktop-dark.png) · [Ventana estrecha](docs/narrow.png)*

## Instalación manual

**1.2.1** · [Chrome (ZIP)](https://github.com/ds01100100/simply-images/releases/download/v1.2.1/Simply-Images-1.2.1-chrome.zip) · [Firefox (XPI firmado)](https://github.com/ds01100100/simply-images/releases/download/v1.2.1/Simply-Images-1.2.1.xpi) · [Política de privacidad](https://ds01100100.github.io/simply-images/privacy/)

### Firefox

Descarga `Simply-Images-1.2.1.xpi`, abre `about:addons` en Firefox y pulsa el engranaje. Elige **Instalar complemento desde archivo…**, selecciona el XPI y pulsa **Añadir**. Mozilla ha firmado el paquete y la extensión permanece instalada al reiniciar Firefox.

Para instalar una versión permanente, descarga la [1.0.3 firmada](https://github.com/ds01100100/simply-images/releases/tag/v1.0.3) desde GitHub y usa **Instalar complemento desde archivo…** en `about:addons`.

### Chrome

1. Descomprime el ZIP de Chrome en una carpeta que puedas conservar.
2. En `chrome://extensions/`, activa **Modo de desarrollador** y pulsa **Cargar descomprimida**.
3. Selecciona la carpeta que contiene `manifest.json` y recarga las pestañas de Google Imágenes.

Para actualizar, sustituye los archivos en esa misma carpeta y pulsa **Recargar** en la tarjeta de Simply Images.

## Controles

| Acción | Control |
|---|---|
| Anterior y siguiente | ← y →, botones laterales o deslizar horizontalmente con la foto ajustada |
| Pantalla completa | F |
| Mostrar u ocultar información | I |
| Ampliar y reducir | Rueda, +, − o doble clic |
| Mover la foto ampliada | Arrastrar |
| Volver a ajustar | 0 o porcentaje de zoom |
| Cerrar | Esc, botón de cierre o clic en la foto o el fondo |
| Copiar o guardar la foto visible | Botón derecho sobre la foto y menú del navegador |

**Abrir imagen** abre la dirección original y **Visitar** abre su página. El icono de enlace copia la dirección. El de Lens envía la URL de la foto a Google Lens al pulsarlo. Los controles que requieren un enlace solo aparecen si está disponible.

La extensión conserva la disposición de Google en grupos mixtos. Si Google no proporciona el enlace, es HTTP o el servidor rechaza la carga, se mantiene la miniatura con el aviso **Vista previa**. Si solo se ve la miniatura, el menú contextual copia o guarda esa resolución.

## Privacidad

- El manifiesto limita los scripts de contenido a rutas de búsqueda HTTPS en `www.google.com` y `www.google.es`. El código comprueba que la ruta sea `/search` y la búsqueda tenga `udm=2` o el parámetro antiguo `tbm=isch`. Firefox presenta los permisos por dominio.
- Sin permisos generales de sitios, historial, cookies, almacenamiento, descargas ni portapapeles. Sin analítica, servidores propios, librerías externas ni procesos en segundo plano.
- Simply Images no precarga originales al pasar el ratón. Al abrir una foto, el navegador pide la imagen HTTPS al servidor de origen sin enviar la cabecera de referencia. El servidor puede ver tu IP y se aplican las políticas de cookies del navegador. Esta carga ordinaria de una imagen no otorga a la extensión acceso a otras páginas.
- Los diseños de Google cambian. Si un resultado no se reconoce, usa **Simply Images** para desactivar el visor o recarga la búsqueda.

## Historial de cambios

### 1.2.1 · 29/12/2026

- Zoom más fluido y preciso.
- Animaciones de apertura, cierre y navegación inspiradas en Material 3.
- Ocultación automática de los controles durante el zoom tras 1,5 segundos de inactividad.
- Mejoras visuales en ventanas estrechas y compatibilidad con movimiento reducido.

<details>
<summary><strong>Versiones anteriores</strong></summary>

### 1.1.0 · 28/12/2026

- Nueva identidad visual de Simply Images.
- Compatibilidad con Chrome y Firefox.
- Rediseño del visor con temas claro y oscuro, fondo desenfocado y controles flotantes.
- Documentación en español e inglés.

### 1.0.0 · 26/12/2026

- Primera versión para Firefox, originalmente llamada Lupa.
- Visor de imágenes con navegación, zoom y pantalla completa.

</details>

## Proyecto

[Desarrollo, pruebas y firma](docs/desarrollo.md) · [Licencia MIT](LICENSE)
