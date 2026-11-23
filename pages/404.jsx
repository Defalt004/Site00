import Head from 'next/head';

export default function NaoEncontrada() {
  return (
    <>
      <Head>
        <title>Página não encontrada · Ana &amp; Lucas Odontologia</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="robots" content="noindex" />
      </Head>
      <main>
        <h1>Essa página não existe.</h1>
        <a href="/">Voltar para o início</a>
      </main>
    </>
  );
}
