import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { buildCsp } from '../src/lib/csp.js';

const imutavel = 'public, max-age=31536000, immutable';
const umDia = 'public, max-age=86400';

// vercel.json é gerado (npm run build roda este script antes): não editar à mão.
export function buildVercelConfig() {
  return {
    framework: null,
    buildCommand: 'npm run build',
    outputDirectory: 'dist',
    headers: [
      {
        source: '/(.*)',
        headers: [
          { key: 'Content-Security-Policy', value: buildCsp() },
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          { key: 'X-Frame-Options', value: 'DENY' },
          { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
        ],
      },
      { source: '/_next/static/(.*)', headers: [{ key: 'Cache-Control', value: imutavel }] },
      { source: '/fonts/(.*)', headers: [{ key: 'Cache-Control', value: imutavel }] },
      { source: '/fotos/(.*)', headers: [{ key: 'Cache-Control', value: umDia }] },
      { source: '/video/(.*)', headers: [{ key: 'Cache-Control', value: umDia }] },
    ],
  };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const alvo = new URL('../vercel.json', import.meta.url);
  writeFileSync(alvo, JSON.stringify(buildVercelConfig(), null, 2) + '\n');
  console.log('vercel.json gravado');
}
