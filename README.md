<img src="extension/icon.svg" width="72" alt="">

# Simply Images

**Google Images, simplified.** · Firefox 140+ · [MIT](LICENSE)

Español · [English](README.en.md)

Abre una foto de Google Imágenes y recorre el resto con las flechas sin perder tu posición. El mosaico se desenfoca detrás de la imagen y los controles flotan sobre un fondo translúcido.

[**Descargar Simply Images 1.0.1 para Firefox**](https://github.com/ds01100100/simply-images/releases/download/v1.0.1/Simply-Images-1.0.1-firmada.xpi)

![Visor con el mosaico desenfocado detrás de un paisaje alpino](docs/desktop.png)

*Captura de Firefox con resultados simulados. [Ver en ventana estrecha](docs/narrow.png).*

## Instalación y actualizaciones

1. Descarga el archivo firmado del enlace anterior.
2. En Firefox de escritorio abre `about:addons`, pulsa el engranaje y elige **Instalar complemento desde archivo…**.
3. Selecciona el archivo XPI, confirma y recarga las pestañas de [Google Imágenes](https://www.google.com/imghp).

¿Ya tienes Lupa 1.0.0? Instala el archivo encima. Simply Images conserva el identificador de Lupa. Las [actualizaciones](https://github.com/ds01100100/simply-images/releases/latest) son manuales. Mozilla firma el complemento sin listarlo en su tienda.

Pulsa **Simply Images** abajo a la derecha para recuperar la vista de Google en esa pestaña hasta que recargues la página.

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
- Simply Images no precarga originales al pasar el ratón. Al abrir una foto, Firefox pide la imagen HTTPS al servidor de origen sin enviar la cabecera de referencia. El servidor puede ver tu IP y se aplican las políticas de cookies de Firefox. Esta carga ordinaria de una imagen no otorga a la extensión acceso a otras páginas.
- Los diseños de Google cambian. Si un resultado no se reconoce, usa **Simply Images** para desactivar el visor o recarga la búsqueda.

## Proyecto

[Desarrollo, pruebas y firma](docs/desarrollo.md) · [Licencia MIT](LICENSE)

Proyecto independiente, sin afiliación con Google ni Mozilla.
