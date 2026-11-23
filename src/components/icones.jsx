// Ícones dos tratamentos: desenhados à mão, traço único (um só <path> por ícone), cor herdada.
// A chave é `tratamentos[].icone`, em src/content.js.
const TRACOS = {
  // faísca de quatro pontas com uma pequena ao lado
  brilho: 'M11 3c.6 4.6 2.4 6.4 7 7-4.6.6-6.4 2.4-7 7-.6-4.6-2.4-6.4-7-7 4.6-.6 6.4-2.4 7-7zM18.5 15.5c.2 1.7.8 2.3 2.5 2.5-1.7.2-2.3.8-2.5 2.5-.2-1.7-.8-2.3-2.5-2.5 1.7-.2 2.3-.8 2.5-2.5z',
  // gota
  gota: 'M12 3.5c3.4 4.2 6 7.2 6 10.6a6 6 0 0 1-12 0c0-3.4 2.6-6.4 6-10.6zM9.6 14.6a2.6 2.6 0 0 0 2.2 2.4',
  // alinhador: moldura arredondada com dois dentes
  alinhador: 'M3.5 9.5c0-2 1.6-3.5 3.6-3.5h9.8c2 0 3.6 1.5 3.6 3.5v5c0 2-1.6 3.5-3.6 3.5H7.1c-2 0-3.6-1.5-3.6-3.5zM9 8v8M15 8v8M3.5 12h17',
  // implante: coroa, haste e parafuso
  implante: 'M7.5 3.5h9l-.7 5.5H8.2zM10 9v2.2M14 9v2.2M8.8 11.5h6.4M9.3 14h5.4M9.8 16.5h4.4M10.6 19l1.4 2 1.4-2',
  // lente: fatia fina curva sobre o dente
  lente: 'M5 5.5c4-2 10-2 14 0-.4 5.4-1.8 9.4-3.2 12.8-.8 1.8-2.2 1.8-2.8 0-.5-1.4-1.5-1.4-2 0C10.4 20.300 9 20.300 8.200 18.500 6.800 15.200 5.400 10.900 5 5.500zM8.500 8.500c2.300-.8 4.700-.8 7 0',
  // raiz: dente com duas raízes e o canal no meio
  raiz: 'M6.500 3.500c-1.800.2-3 1.800-2.800 3.800.2 2 1.200 3.200 1.500 5.200l.8 7.500c.2 1.400 1.600 1.400 2-.2l.9-4.500c.2-.8 1.300-.8 1.500 0l.9 4.500c.4 1.600 1.800 1.600 2 .2l.8-7.500c.3-2 1.300-3.200 1.500-5.200.2-2-1-3.600-2.800-3.800-1.600-.2-2.200.8-3.700.8s-2.100-1-3.700-.8zM12 8v8',
  // estrela
  estrela: 'M12 3.500l2.600 5.300 5.800.8-4.200 4.100 1 5.800-5.200-2.700-5.200 2.700 1-5.800-4.200-4.100 5.800-.8z',
  // dente inteiro
  dente: 'M7 3.500c-2.500 0-4 2-4 4.500 0 3 1.500 5 2.200 8.500.4 2 .8 5 2.300 5 1.600 0 1.600-4 3-6.500.4-.7 1.600-.7 2 0 1.400 2.500 1.400 6.500 3 6.500 1.500 0 1.900-3 2.300-5 .7-3.500 2.200-5.500 2.200-8.500 0-2.500-1.500-4.500-4-4.500-2 0-3 1-5 1s-3-1-5-1z',
};

export function Icone({ nome }) {
  const d = TRACOS[nome] ?? TRACOS.dente;
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" focusable="false">
      <path d={d} />
    </svg>
  );
}

export const NOMES_ICONES = Object.keys(TRACOS);
