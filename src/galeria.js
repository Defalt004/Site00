// Fotos da galeria "A clínica" (arquivos em public/fotos/, tratados por scripts/tratar-fotos.py).
// Os créditos completos estão em public/fotos/CREDITOS.md e aparecem no rodapé (#creditos).
export const galeria = [
  {
    id: 'clinica-recepcao',
    rotulo: 'Recepção',
    alt: 'Recepção clara da clínica, com balcão de atendimento e poltronas azuis ao redor de uma mesa baixa de madeira.',
    autor: 'Cristian Rojas',
    fonte: 'Pexels',
    link: 'https://www.pexels.com/photo/waiting-room-in-a-hospital-8459996/',
  },
  {
    id: 'clinica-consultorio',
    rotulo: 'Consultório',
    alt: 'Consultório amplo e iluminado, com cadeira odontológica azul, pia e carrinho de materiais organizados.',
    autor: 'Tima Miroshnichenko',
    fonte: 'Pexels',
    link: 'https://www.pexels.com/photo/a-clinic-with-dental-equipment-5355920/',
  },
  {
    id: 'clinica-sala-azul',
    rotulo: 'Sala de atendimento',
    alt: 'Sala de atendimento com cadeira odontológica azul, banco giratório e um quadro colorido na parede.',
    autor: 'Ozkan Guner',
    fonte: 'Unsplash',
    link: 'https://unsplash.com/photos/a-dentist-chair-in-a-room-with-a-painting-on-the-wall-aFqSRokmw2E',
  },
  {
    id: 'clinica-equipamento',
    rotulo: 'Equipamento',
    alt: 'Equipamento odontológico com monitor, canetas de alta rotação alinhadas e bandejas de aço limpas.',
    autor: 'Pavel Danilyuk',
    fonte: 'Pexels',
    link: 'https://www.pexels.com/photo/screen-and-dental-instruments-in-doctors-office-6809639/',
  },
  {
    id: 'clinica-instrumentos',
    rotulo: 'Instrumentos',
    alt: 'Detalhe das pontas do equipamento odontológico presas ao braço do refletor, sobre bancada branca.',
    autor: 'Pavel Danilyuk',
    fonte: 'Pexels',
    link: 'https://www.pexels.com/photo/equipment-at-a-dentists-office-6812463/',
  },
  {
    id: 'clinica-cadeira',
    rotulo: 'Cadeira e refletor',
    alt: 'Cadeira odontológica preta e branca com refletor e bancadas brancas, em uma sala de piso escuro.',
    autor: 'Pavel Danilyuk',
    fonte: 'Pexels',
    link: 'https://www.pexels.com/photo/photo-of-a-dental-chair-6812479/',
  },
];

export const LARGURAS = [640, 1280, 1920];
export const srcSet = (id) => LARGURAS.map((w) => `/fotos/${id}-${w}.webp ${w}w`).join(', ');
