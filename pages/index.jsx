import Head from 'next/head';
import Clinica from '../src/Clinica';
import { clinica } from '../src/content';
import { SITE_URL } from '../src/config/site';

const TITULO = clinica.nome;
const DESCRICAO = 'Clínica odontológica em Belo Horizonte para a família inteira: clareamento, ortodontia e implante, com avaliação sem pressa.';
const IMAGEM = `${SITE_URL}/share.jpg`;

export default function Home() {
  return (
    <>
      <Head>
        <title>{TITULO}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="description" content={DESCRICAO} />
        <link rel="canonical" href={`${SITE_URL}/`} />
        <meta property="og:type" content="website" />
        <meta property="og:locale" content="pt_BR" />
        <meta property="og:site_name" content={TITULO} />
        <meta property="og:title" content={TITULO} />
        <meta property="og:description" content={DESCRICAO} />
        <meta property="og:url" content={`${SITE_URL}/`} />
        <meta property="og:image" content={IMAGEM} />
        <meta property="og:image:width" content="1200" />
        <meta property="og:image:height" content="630" />
        <meta property="og:image:alt" content="Ana & Lucas Odontologia: cuidado de verdade para o seu sorriso" />
        <meta name="twitter:card" content="summary_large_image" />
        <meta name="twitter:title" content={TITULO} />
        <meta name="twitter:description" content={DESCRICAO} />
        <meta name="twitter:image" content={IMAGEM} />
      </Head>
      <Clinica />
    </>
  );
}
