# Lupa 1.0.0

## Visor y privacidad · 26/12/2026

El visor se activa en Google Imágenes en `www.google.com` y `www.google.es`. Los patrones de `extension/manifest.json` y la comprobación de parámetros en `extension/results.js` limitan la ejecución a los resultados de imágenes.

Para evitar el permiso sobre todas las webs, `extension/viewer.js` carga el original al abrir cada foto y conserva la miniatura si la carga falla. Copiar y guardar la imagen se delegan al menú de Firefox.

## Firma y distribución · 26/12/2026

Mozilla firmó la versión 1.0.0 por el canal privado `unlisted`. Las actualizaciones son manuales y conservan el identificador de la extensión. La distribución mediante el NAS queda aplazada.

`firma.py` usa el llavero del escritorio y envía solo los cinco archivos de `build.FILES`. Al comprobar el contenido acepta la representación exacta de `manifest.json` que genera Mozilla con sangría de dos espacios y escapes Unicode. El SHA-256 de `dist/Lupa-1.0.0-firmada.xpi` coincide con el de Mozilla. Los paquetes generados quedan fuera de Git.

## Validación de la versión · 27/12/2026

El usuario confirmó que Lupa funciona en Google Imágenes en su Firefox. Esta prueba real cierra la comprobación que quedó pendiente cuando Google pidió una verificación automática al perfil de pruebas.

Por separado, `tests/check.py` comprobó el visor con resultados simulados a 320, 360 y 1280 píxeles en Firefox ESR. El paquete firmado se instaló con la verificación de firmas activa y siguió funcionando tras reiniciar el perfil de prueba.
