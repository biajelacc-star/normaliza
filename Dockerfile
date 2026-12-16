# NORMALIZA em serviço único (deploy gratuito, 512 MB):
# interface estática exportada do Next.js, servida pela própria API FastAPI
# na mesma origem. Sem servidor Node em execução, sobra memória para o
# LibreOffice gerar o PDF de conferência.
# Nenhuma senha entra na imagem: a senha de convidados vem só do ambiente.

FROM node:22-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
ENV NEXT_TELEMETRY_DISABLED=1 \
    NORMALIZA_STATIC_EXPORT=1 \
    NEXT_PUBLIC_API_URL=""
RUN npm run build

FROM python:3.12-slim
# LibreOffice Writer para o PDF de conferência, poppler para conferir o PDF,
# fontes métricas compatíveis com Times/Arial para a paginação não mentir.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libreoffice-writer poppler-utils fonts-liberation \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY rules/ rules/
COPY profiles/ profiles/
COPY --from=frontend /build/out/ frontend-out/
RUN useradd --create-home normaliza \
 && mkdir -p /tmp/normaliza-documents \
 && chown -R normaliza:normaliza /app /tmp/normaliza-documents
USER normaliza
ENV PYTHONUNBUFFERED=1 \
    HOME=/home/normaliza \
    NORMALIZA_STORAGE=/tmp/normaliza-documents \
    NORMALIZA_FRONTEND_DIR=/app/frontend-out \
    PORT=10000
EXPOSE 10000
# Um worker só: o plano gratuito tem 512 MB e o processamento já é limitado
# por vagas internas. Bind na porta que o Render define em PORT.
CMD ["sh", "-c", "cd /app/backend && exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1"]
