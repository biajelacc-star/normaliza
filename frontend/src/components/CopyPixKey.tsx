"use client";

import { useRef, useState } from "react";

import { PIX_KEY } from "../lib/apoie";

/** Copia exatamente a chave Pix definida em lib/apoie.ts. Sem envio de dados. */
export default function CopyPixKey() {
  const [status, setStatus] = useState<"idle" | "copied" | "manual">("idle");
  const keyRef = useRef<HTMLElement>(null);

  async function copy() {
    try {
      await navigator.clipboard.writeText(PIX_KEY);
      setStatus("copied");
    } catch {
      // Sem permissão de área de transferência: seleciona a chave para cópia manual.
      const el = keyRef.current;
      if (el) {
        const range = document.createRange();
        range.selectNodeContents(el);
        const sel = window.getSelection();
        sel?.removeAllRanges();
        sel?.addRange(range);
      }
      setStatus("manual");
    }
  }

  return (
    <div className="mt-4">
      <p className="text-sm text-muted">Chave Pix (aleatória)</p>
      <div className="mt-1 flex flex-wrap items-center gap-3">
        <code ref={keyRef} data-testid="pix-key" className="select-all break-all rounded border border-rule bg-paper px-3 py-2 text-sm text-ink">
          {PIX_KEY}
        </code>
        <button
          type="button"
          onClick={copy}
          className="rounded border border-accent px-3 py-2 text-sm text-accent hover:bg-accent-soft focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
        >
          Copiar chave Pix
        </button>
      </div>
      <p aria-live="polite" className="mt-2 min-h-5 text-xs text-muted">
        {status === "copied" && "Chave copiada. Cole no aplicativo do seu banco, na opção Pix com chave."}
        {status === "manual" && "Não foi possível copiar automaticamente; a chave foi selecionada para você copiar."}
      </p>
    </div>
  );
}
