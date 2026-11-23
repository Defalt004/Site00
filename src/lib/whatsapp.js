import { WHATSAPP_NUMBER } from '../config/site.js';

export const PLACEMENTS = ['cabecalho', 'topo', 'tratamento', 'clareamento', 'contato', 'flutuante'];

const MENSAGENS = {
  cabecalho: 'Olá! Vi o site da clínica e quero agendar uma avaliação.',
  topo: 'Olá! Gostaria de agendar uma consulta. Quais horários vocês têm?',
  clareamento: 'Olá! Vi a simulação de clareamento no site e quero agendar uma avaliação.',
  contato: 'Olá! Tenho uma dúvida e queria falar com a clínica.',
  flutuante: 'Olá! Vim pelo site e queria tirar uma dúvida.',
};

function mensagemTratamento(nome) {
  return nome
    ? `Olá! Tenho interesse em ${nome} e quero agendar uma avaliação.`
    : 'Olá! Tenho interesse em um tratamento e quero agendar uma avaliação.';
}

export function whatsappUrl(number, text) {
  const digits = String(number).replace(/\D/g, '');
  return `https://wa.me/${digits}?text=${encodeURIComponent(text)}`;
}

export function contactHref(placement, extra) {
  if (!PLACEMENTS.includes(placement)) {
    throw new Error(`Placement desconhecido: ${placement}`);
  }
  const texto = placement === 'tratamento' ? mensagemTratamento(extra) : MENSAGENS[placement];
  return whatsappUrl(WHATSAPP_NUMBER, texto);
}
