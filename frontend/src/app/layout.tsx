import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NORMALIZA — revisão técnica de trabalhos acadêmicos",
  description: "Diagnóstico e normalização de documentos acadêmicos com regras rastreáveis, preservando a autoria.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pt-BR" className="h-full antialiased">
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
