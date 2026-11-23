// Mapa ilustrado (não é Google Maps): quarteirões, ruas, uma praça e o pino da clínica.
export default function MapaIlustrado() {
  return (
    <svg
      className="mapa"
      viewBox="0 0 480 360"
      role="img"
      aria-label="Mapa ilustrado: a clínica fica na região da Savassi, em Belo Horizonte, ao lado de uma praça, entre duas ruas tranquilas."
      focusable="false"
    >
      <defs>
        <linearGradient id="mapa-fundo" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#eaf8f5" />
          <stop offset="1" stopColor="#dcecfb" />
        </linearGradient>
        <radialGradient id="mapa-halo">
          <stop offset="0" stopColor="#18a99a" stopOpacity="0.35" />
          <stop offset="1" stopColor="#18a99a" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="480" height="360" fill="url(#mapa-fundo)" />
      <g fill="#ffffff" stroke="#c9e1dc" strokeWidth="1.5">
        <rect x="18" y="18" width="120" height="84" rx="10" />
        <rect x="160" y="18" width="130" height="84" rx="10" />
        <rect x="312" y="18" width="150" height="84" rx="10" />
        <rect x="18" y="126" width="120" height="96" rx="10" />
        <rect x="312" y="126" width="150" height="96" rx="10" />
        <rect x="18" y="246" width="120" height="96" rx="10" />
        <rect x="160" y="246" width="130" height="96" rx="10" />
        <rect x="312" y="246" width="150" height="96" rx="10" />
      </g>
      <rect x="160" y="126" width="130" height="96" rx="14" fill="#bfeadf" />
      <g fill="#7fd1bf">
        <circle cx="190" cy="154" r="11" />
        <circle cx="262" cy="150" r="9" />
        <circle cx="272" cy="200" r="8" />
      </g>
      <path d="M170 212 Q225 150 282 140" fill="none" stroke="#ffffff" strokeWidth="5" strokeLinecap="round" />
      <g fill="none" stroke="#cfe3f7" strokeWidth="2" strokeDasharray="6 8">
        <path d="M0 114H480" />
        <path d="M0 234H480" />
        <path d="M149 0V360" />
        <path d="M301 0V360" />
      </g>
      <g fill="#d4e8e3">
        <rect x="36" y="38" width="30" height="44" rx="4" />
        <rect x="84" y="46" width="34" height="36" rx="4" />
        <rect x="334" y="36" width="36" height="46" rx="4" />
        <rect x="386" y="44" width="50" height="38" rx="4" />
        <rect x="340" y="268" width="44" height="50" rx="4" />
        <rect x="36" y="270" width="40" height="48" rx="4" />
      </g>
      <g className="mapa-pino" transform="translate(0 46)">
        <circle className="mapa-halo" cx="225" cy="236" r="46" fill="url(#mapa-halo)" />
        <path d="M225 188c-13 0-23 10-23 22 0 17 23 40 23 40s23-23 23-40c0-12-10-22-23-22z" fill="#0f2b2a" />
        <circle cx="225" cy="210" r="9" fill="#a8efe2" />
      </g>
      <g fontFamily="Manrope, system-ui, sans-serif" fontWeight="700" fill="#0f2b2a">
        <text x="225" y="334" fontSize="13" textAnchor="middle">Ana &amp; Lucas</text>
        <text x="40" y="120" fontSize="11" opacity="0.6">Savassi</text>
        <text x="225" y="210" fontSize="11" opacity="0.7" fill="#1c7c70" textAnchor="middle">Praça</text>
      </g>
    </svg>
  );
}
