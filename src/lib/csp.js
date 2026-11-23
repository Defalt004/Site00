// Política de segurança de conteúdo de produção. Sem scripts de terceiros, sem medição.
// media-src: o vídeo do reflexo (public/video/reflexo.mp4) é do mesmo domínio e vira textura WebGL.
// img-src data: blob: cobre os mapas do vidro (data URL) e as texturas geradas em tempo de execução.
export function buildCsp() {
  return [
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "media-src 'self'",
    "font-src 'self'",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'none'",
    "frame-ancestors 'none'",
  ].join('; ');
}
