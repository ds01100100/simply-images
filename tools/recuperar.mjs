// Consulta la versión exacta ya enviada. Nunca crea versiones ni modifica el canal.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { JwtApiAuth } from './node_modules/web-ext/lib/util/submit-addon.js';

const origin = 'https://addons.mozilla.org';
const id = 'simply-images@ds01100100.github.io';

async function main() {
  const [apiKey, apiSecret] = JSON.parse(readFileSync(0, 'utf8'));
  const auth = new JwtApiAuth({ apiKey, apiSecret });
  const version = process.argv[2];
  const endpoint = new URL('/api/v5/addons/addon/' + id + '/versions/' +
                           encodeURIComponent(version) + '/', origin);

  async function get(url) {
    if (url.origin !== origin || url.username || url.password) throw Error();
    const res = await fetch(url, {
      headers: { Authorization: await auth.getAuthHeader() },
      signal: AbortSignal.timeout(30000)
    });
    if (!res.ok) {
      console.error('Respuesta de Mozilla HTTP ' + res.status);
      throw Error();
    }
    return res;
  }

  const record = await (await get(endpoint)).json();
  if (record.channel !== 'unlisted' || record.version !== version) throw Error();
  const file = record.file;
  if (file?.status === 'unreviewed') {
    console.error('Mozilla ha recibido la versión privada y todavía no la ha aprobado.');
    process.exitCode = 2;
    return;
  }
  // En la API de Mozilla, el estado del archivo indica aprobación.
  // La visibilidad de la extensión la determina record.channel.
  if (file?.status !== 'public' || !file.url) throw Error();
  const archive = Buffer.from(await (await get(new URL(file.url))).arrayBuffer());
  const digest = 'sha256:' + createHash('sha256').update(archive).digest('hex');
  if (file.hash !== digest) throw Error();
  process.stdout.write(archive);
}
main().catch(() => {
  console.error('No se pudo obtener y comprobar el archivo privado de Mozilla.');
  process.exitCode = 1;
});
