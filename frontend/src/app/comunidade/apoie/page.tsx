import { existsSync } from "node:fs";
import { join } from "node:path";

import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";

import CopyPixKey from "../../../components/CopyPixKey";
import { PIX_QR_PUBLIC_PATH, PIX_RECEIVER_CITY, PIX_RECEIVER_NAME } from "../../../lib/apoie";

export const metadata: Metadata = {
  title: "Apoie o NORMALIZA",
  description: "Contribuição voluntária por Pix para a manutenção do NORMALIZA, um projeto independente.",
};

// A imagem do QR Code é fornecida por Bianca e copiada para public/ sem alteração.
const qrAvailable = existsSync(join(process.cwd(), "public", PIX_QR_PUBLIC_PATH));

export default function ApoiePage() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-rule bg-surface">
        <div className="mx-auto flex max-w-[1400px] items-baseline justify-between gap-6 px-6 py-4">
          <Link href="/" className="font-serif text-2xl tracking-[0.18em]">NORMALIZA</Link>
          <Link href="/" className="text-sm text-accent underline-offset-4 hover:underline">Voltar à revisão</Link>
        </div>
      </header>

      <main className="mx-auto w-full max-w-3xl flex-1 px-6 py-12">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted">Comunidade</p>
        <h1 className="mt-2 font-serif text-3xl leading-tight">Apoie o NORMALIZA</h1>

        <div className="mt-6 space-y-4 text-ink/90">
          <p>O NORMALIZA é um projeto independente dedicado a tornar a normalização acadêmica mais acessível, clara e confiável.</p>
          <p>Se a plataforma contribuiu com seu trabalho ou se você acredita na importância desse projeto, considere fazer uma contribuição voluntária.</p>
          <p>Sua ajuda contribui para a manutenção da plataforma, melhorias contínuas, infraestrutura e desenvolvimento de novas funcionalidades.</p>
          <p>Toda contribuição é espontânea e faz diferença.</p>
          <p className="font-medium">O acesso às funcionalidades não depende de doações.</p>
        </div>

        <section aria-labelledby="pix-titulo" className="mt-10 grid gap-8 rounded border border-rule bg-surface p-6 sm:grid-cols-[minmax(0,280px)_1fr] sm:items-start">
          <figure className="mx-auto w-full max-w-[280px]">
            {qrAvailable ? (
              <>
                <a href={PIX_QR_PUBLIC_PATH} target="_blank" rel="noopener" className="block bg-white p-3">
                  <Image
                    src={PIX_QR_PUBLIC_PATH}
                    alt={`QR Code Pix estático, sem valor definido, para contribuição voluntária ao NORMALIZA. Recebedor: ${PIX_RECEIVER_NAME}.`}
                    width={256}
                    height={256}
                    unoptimized
                    priority
                    className="h-auto w-full [image-rendering:pixelated]"
                    style={{ aspectRatio: "auto" }}
                    data-testid="pix-qr"
                  />
                </a>
                <figcaption className="mt-2 text-center text-xs">
                  <a href={PIX_QR_PUBLIC_PATH} target="_blank" rel="noopener" className="text-accent underline-offset-4 hover:underline">
                    Ver QR Code ampliado
                  </a>
                </figcaption>
              </>
            ) : (
              <p role="status" className="rounded border border-dashed border-rule px-4 py-10 text-center text-sm text-muted">
                O QR Code ainda não foi publicado nesta versão. Você pode usar a chave Pix desta página.
              </p>
            )}
          </figure>

          <div>
            <h2 id="pix-titulo" className="font-serif text-xl">Contribuir por Pix</h2>
            <ol className="mt-3 list-decimal space-y-1 pl-5 text-sm">
              <li>Abra o aplicativo do seu banco e escolha pagar com Pix.</li>
              <li>Escaneie o QR Code ou use a chave Pix.</li>
              <li>O valor é livre: você escolhe quanto quer contribuir.</li>
              <li>
                Antes de confirmar, confira no aplicativo se o recebedor é <strong>{PIX_RECEIVER_NAME}</strong> ({PIX_RECEIVER_CITY.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase())}).
              </li>
            </ol>
            <CopyPixKey />
            <p className="mt-4 border-t border-rule pt-4 text-xs text-muted">
              A contribuição é voluntária e não interfere no acesso à plataforma. O NORMALIZA não recebe, não confirma e não
              registra pagamentos: a transferência acontece só entre você e o seu banco.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
