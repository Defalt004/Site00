// Gera public/video/reflexo.mp4: luz suave em loop (6 s, sem áudio) para o reflexo do crachá.
// Usa ffmpeg (geq) com ondas periódicas em T, então o fim emenda no começo. Uso: node scripts/gen-reflexo.mjs
// Dependência: ffmpeg no PATH (com libx264); ffprobe (do mesmo pacote) é opcional e confere o arquivo gerado.
// Falha (código 1) se o ffmpeg não existir, se a geração falhar ou se o arquivo passar de 600 KB.
import { spawnSync } from 'node:child_process';
import { mkdirSync, statSync } from 'node:fs';

mkdirSync('public/video', { recursive: true });
const D = 6;
const W = 320;
const H = 480;
const onda = (kx, ky, fase, n) => `sin(2*PI*(${kx}*X/${W}+${ky}*Y/${H}-${n}*T/${D}+${fase}))`;
// duas faixas de luz que atravessam em direções diferentes, em tons de menta e gelo
const luz = `0.5+0.28*${onda(0.8, 0.5, 0, 1)}+0.22*${onda(-0.5, 0.9, 0.3, 2)}`;
const canal = (base, ganho) => `255*clip(${base}+${ganho}*(${luz}-0.5),0,1)`;
const filtro = `geq=r='${canal(0.72, 0.8)}':g='${canal(0.88, 0.7)}':b='${canal(0.87, 0.7)}',gblur=sigma=14,format=yuv420p`;
const r = spawnSync(
  'ffmpeg',
  ['-y', '-v', 'error', '-f', 'lavfi', '-i', `color=c=black:s=${W}x${H}:r=24:d=${D}`, '-vf', filtro, '-an',
   '-c:v', 'libx264', '-preset', 'veryslow', '-crf', '30', '-movflags', '+faststart', 'public/video/reflexo.mp4'],
  { stdio: 'inherit' },
);
if (r.error) {
  console.error(r.error.code === 'ENOENT'
    ? 'ffmpeg não encontrado no PATH. Instale o ffmpeg (com libx264) e rode de novo.'
    : `Falha ao executar o ffmpeg: ${r.error.message}`);
  process.exit(1);
}
if (r.status !== 0) {
  console.error(`ffmpeg terminou com código ${r.status}.`);
  process.exit(r.status ?? 1);
}
const SAIDA = 'public/video/reflexo.mp4';
const LIMITE = 600 * 1024;
const bytes = statSync(SAIDA).size;
console.log(`${SAIDA}: ${(bytes / 1024).toFixed(1)} KB`);
const p = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:stream=width,height,codec_name', '-of', 'default=nw=1', SAIDA], { encoding: 'utf8' });
if (!p.error && p.status === 0) console.log(p.stdout.trim());
else console.log('ffprobe indisponível: só o tamanho foi conferido.');
if (bytes > LIMITE) {
  console.error(`Arquivo grande demais (limite ${LIMITE / 1024} KB).`);
  process.exit(1);
}
