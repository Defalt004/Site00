import Head from 'next/head';
import Clinica from '../src/Clinica';

export default function Home() {
  return (
    <>
      <Head>
        <title>Ana &amp; Lucas Odontologia</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <Clinica />
    </>
  );
}
