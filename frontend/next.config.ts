import type { NextConfig } from "next";

// Serviço único do deploy gratuito: NORMALIZA_STATIC_EXPORT=1 gera a
// interface estática em out/, servida pela própria API (mesma origem).
// A exportação estática não aceita cacheComponents nem partialPrefetching,
// então os dois só valem no servidor Next de desenvolvimento.
const staticExport = process.env.NORMALIZA_STATIC_EXPORT === "1";

const nextConfig: NextConfig = {
  ...(staticExport
    ? { output: "export" as const }
    : { cacheComponents: true, partialPrefetching: true }),
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
