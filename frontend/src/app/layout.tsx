import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "NORMALIZA — revisão técnica de trabalhos acadêmicos",
  description: "Diagnóstico e normalização de documentos acadêmicos com regras rastreáveis, preservando a autoria.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pt-BR" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        {children}
        <footer className="border-t border-rule bg-surface">
          <div className="mx-auto flex max-w-[1400px] flex-wrap items-baseline justify-between gap-3 px-6 py-4 text-xs text-muted">
            <span>NORMALIZA — projeto independente de revisão técnica de trabalhos acadêmicos.</span>
            <Link href="/comunidade/apoie" className="underline-offset-4 hover:text-accent hover:underline">Apoie o NORMALIZA</Link>
          </div>
        </footer>
      </body>
    </html>
  );
}
