"use client";

import { useEffect, useMemo, useState } from "react";
import {
  AnalysisResult,
  AuthStatus,
  Finding,
  ProfileSummary,
  Revision,
  Severity,
  RuleResult,
  ProfileDetail,
  createRevision,
  deleteDocument,
  getHealth,
  getProfileDetail,
  diagnosisReportUrl,
  downloadUrl,
  getAuthStatus,
  getProfiles,
  loginGuest,
  logoutGuest,
  uploadDocument,
} from "../lib/api";

const SEV: Record<Severity, { label: string; cls: string }> = {
  critical: { label: "Crítico", cls: "bg-error text-white" },
  error: { label: "Erro", cls: "bg-error-soft text-error" },
  attention: { label: "Atenção", cls: "bg-attention-soft text-attention" },
  suggestion: { label: "Sugestão", cls: "bg-suggestion-soft text-suggestion" },
};
const AUTOMATION: Record<string, string> = {
  safe: "Correção segura disponível",
  assisted: "Correção assistida disponível",
  none: "Ação manual",
};
const CONFIDENCE: Record<string, string> = { high: "alta", medium: "média", low: "baixa" };
const VALIDATION: Record<string, string> = {
  source_located: "Fonte localizada, sem conferência humana",
  human_verified: "Fonte conferida",
  auxiliary_check: "Verificação técnica auxiliar",
  pending_source_verification: "Fonte pendente",
};

function SeverityTag({ s }: { s: Severity }) {
  return <span className={`rounded px-1.5 py-0.5 text-[11px] font-medium uppercase tracking-wide ${SEV[s].cls}`}>{SEV[s].label}</span>;
}

function locationText(f: Finding) {
  const l = f.location;
  if (l.sections) return `Seção ${l.sections.join(", ")}`;
  if (l.paragraphs) return `${l.paragraphs.length} parágrafo${l.paragraphs.length > 1 ? "s" : ""}`;
  if (l.footnotes) return `${l.footnotes.length} nota(s) de rodapé`;
  if (l.headers) return "Cabeçalho ou rodapé";
  return "Documento";
}

export default function Revisor() {
  const [profiles, setProfiles] = useState<ProfileSummary[]>([]);
  const [profileId, setProfileId] = useState("UFMG_TCC_GRADUACAO");
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [selected, setSelected] = useState<Set<string>>(new Set());
  const [active, setActive] = useState<string | null>(null);
  const [filterSev, setFilterSev] = useState<Severity | "all">("all");
  const [filterCat, setFilterCat] = useState<string>("all");
  const [onlyFixable, setOnlyFixable] = useState(false);
  const [revision, setRevision] = useState<Revision | null>(null);
  const [choices, setChoices] = useState<Record<string, string>>({});
  const [profileDetail, setProfileDetail] = useState<ProfileDetail | null>(null);
  const [retention, setRetention] = useState<number | null>(null);
  const [auth, setAuth] = useState<AuthStatus | null>(null);
  const [authChecked, setAuthChecked] = useState(false);
  const [password, setPassword] = useState("");
  const [loginError, setLoginError] = useState<string | null>(null);
  const [loggingIn, setLoggingIn] = useState(false);
  const authenticated = auth?.authenticated ?? false;

  useEffect(() => {
    getAuthStatus()
      .then((a) => {
        setAuth(a);
        setRetention(a.retention_hours ?? null);
      })
      .catch(() => setAuth(null))
      .finally(() => setAuthChecked(true));
  }, []);

  useEffect(() => {
    if (!authenticated) return;
    getProfileDetail(profileId).then(setProfileDetail).catch(() => setProfileDetail(null));
  }, [profileId, authenticated]);

  useEffect(() => {
    if (!authenticated) return;
    getHealth()
      .then((h) => setRetention(h.retention_hours ?? null))
      .catch(() => setRetention(null));
  }, [authenticated]);

  useEffect(() => {
    if (!authenticated) return;
    getProfiles()
      .then(setProfiles)
      .catch(() => setError("Não foi possível conectar ao servidor do NORMALIZA. Verifique se a API está em execução."));
  }, [authenticated]);

  async function login(e: React.FormEvent) {
    e.preventDefault();
    setLoggingIn(true);
    setLoginError(null);
    try {
      await loginGuest(password);
      setPassword("");
      setAuth(await getAuthStatus());
    } catch (err) {
      setLoginError((err as Error).message);
    } finally {
      setLoggingIn(false);
    }
  }

  async function logout() {
    await logoutGuest();
    setResult(null);
    setRevision(null);
    setFile(null);
    setAuth(await getAuthStatus().catch(() => null));
  }

  const findings = useMemo(() => result?.diagnosis.findings ?? [], [result]);
  const categories = useMemo(() => Array.from(new Set(findings.map((f) => f.category_label))), [findings]);
  const visible = [...findings].sort((a, b) => Number(a.unverifiable) - Number(b.unverifiable)).filter(
    (f) =>
      (filterSev === "all" || f.severity === filterSev) &&
      (filterCat === "all" || f.category_label === filterCat) &&
      (!onlyFixable || f.fix || f.fix_options),
  );
  const activeFinding = findings.find((f) => f.id === active) ?? null;

  function chooseFile(f: File | null) {
    // Usuário descuidado: barra aqui, com mensagem curta, antes de enviar
    // arquivo gigante ou de outro formato e esperar o servidor recusar.
    if (!f) { setFile(null); return; }
    if (!f.name.toLowerCase().endsWith(".docx")) {
      setFile(null);
      setError("Esse arquivo não termina em .docx. Salve o trabalho como .docx no Word ou LibreOffice e escolha de novo.");
      return;
    }
    if (f.size === 0) {
      setFile(null);
      setError("O arquivo está vazio, sem nada dentro. Confira se escolheu o arquivo certo.");
      return;
    }
    if (f.size > 30 * 1024 * 1024) {
      setFile(null);
      setError(`O arquivo tem ${Math.round(f.size / 1024 / 1024)} MB e o limite é 30 MB. Comprima as imagens do documento e tente de novo.`);
      return;
    }
    setError(null);
    setFile(f);
  }

  async function analyze() {
    if (!file || busy) return;
    setBusy("Analisando o documento…");
    setError(null);
    setRevision(null);
    try {
      const r = await uploadDocument(file, profileId);
      setResult(r);
      setSelected(new Set());
      setChoices({});
      setActive(r.diagnosis.findings[0]?.id ?? null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(null);
    }
  }

  async function apply() {
    if (!result || selected.size === 0) return;
    setBusy("Gerando cópia corrigida e conferindo integridade e PDF. Pode levar alguns minutos no servidor gratuito…");
    setError(null);
    try {
      setRevision(await createRevision(result.meta.id, Array.from(selected), choices));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(null);
    }
  }

  async function discard() {
    if (!result) return;
    if (!window.confirm("Excluir do servidor o original, as cópias e os relatórios deste documento?")) return;
    await deleteDocument(result.meta.id).catch(() => undefined);
    setResult(null);
    setRevision(null);
    setFile(null);
  }

  function toggle(id: string) {
    setRevision(null);
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function choose(id: string, option: string) {
    setRevision(null);
    setChoices((prev) => ({ ...prev, [id]: option }));
    setSelected((prev) => new Set(prev).add(id));
  }

  function canSelect(f: Finding) {
    return !!f.fix || (!!f.fix_options && !!choices[f.id]);
  }

  function selectSafe() {
    setRevision(null);
    setSelected(new Set(findings.filter((f) => f.fix && f.automation === "safe").map((f) => f.id)));
  }

  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-rule bg-surface">
        <div className="mx-auto flex max-w-[1400px] flex-wrap items-baseline justify-between gap-x-6 gap-y-2 px-4 py-4 sm:px-6">
          <div className="flex items-baseline gap-3">
            <h1 className="font-serif text-2xl tracking-[0.18em]">NORMALIZA</h1>
            <span className="hidden text-sm text-muted sm:inline">revisão técnica de trabalhos acadêmicos</span>
          </div>
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
            {auth?.feedback_url && (
              <a
                href={auth.feedback_url}
                target="_blank"
                rel="noopener noreferrer"
                className="rounded border border-accent px-3 py-1.5 font-medium text-accent underline-offset-4 hover:underline"
                title="Formulário curto e anônimo. Não cole trecho do seu trabalho."
              >
                Dar feedback
              </a>
            )}
          {result && (
            <>
              <span className="max-w-[260px] truncate text-muted" title={result.meta.filename}>{result.meta.filename}</span>
              <a href={diagnosisReportUrl(result.meta.id)} className="text-accent underline-offset-4 hover:underline">Baixar relatório do diagnóstico</a>
              <button onClick={discard} className="text-muted underline-offset-4 hover:text-error hover:underline">Excluir do servidor</button>
            </>
          )}
          </div>
        </div>
      </header>

      {auth?.guest_mode && authenticated && (
        <div className="border-b border-attention/20 bg-attention-soft">
          <div className="mx-auto flex max-w-[1400px] flex-wrap items-center justify-between gap-x-4 gap-y-1 px-4 py-2 text-xs text-attention sm:px-6" role="note">
            <p>
              Acesso de convidados em servidor gratuito: o disco é temporário e o documento some se o servidor
              reiniciar ou pausar, além de ser apagado em {auth.retention_hours} h. Baixe o resultado assim que ficar pronto.
            </p>
            <button onClick={logout} className="font-medium underline-offset-4 hover:underline">Sair</button>
          </div>
        </div>
      )}

      {error && authenticated && (
        <div role="alert" className="mx-auto mt-4 w-full max-w-[1400px] px-6">
          <p className="rounded border border-error/30 bg-error-soft px-4 py-3 text-sm text-error">{error}</p>
        </div>
      )}

      {result?.diagnosis.notices?.length ? (
        <div className="border-b border-attention/20 bg-attention-soft">
          <div className="mx-auto max-w-[1400px] space-y-1 px-6 py-2 text-xs text-attention" role="note">
            {result.diagnosis.notices.map((n) => (
              <p key={n.kind}>{n.text}</p>
            ))}
          </div>
        </div>
      ) : null}

      {!authChecked ? (
        <main className="mx-auto w-full max-w-2xl flex-1 px-4 py-10 sm:px-6 sm:py-16" aria-busy="true">
          <p className="text-muted">Conectando ao servidor do NORMALIZA…</p>
        </main>
      ) : !auth ? (
        <main className="mx-auto w-full max-w-2xl flex-1 px-4 py-10 sm:px-6 sm:py-16">
          <p role="alert" className="rounded border border-error/30 bg-error-soft px-4 py-3 text-sm text-error">
            Não foi possível conectar ao servidor do NORMALIZA. Se o servidor gratuito estava pausado, ele pode
            levar cerca de um minuto para acordar. Aguarde e recarregue a página.
          </p>
        </main>
      ) : auth.guest_mode && !authenticated ? (
        <main className="mx-auto w-full max-w-md flex-1 px-4 py-10 sm:px-6 sm:py-16">
          <h2 className="font-serif text-3xl leading-tight">Acesso de convidados</h2>
          <p className="mt-3 text-sm text-muted">
            Esta versão está aberta só para pessoas convidadas. Informe a senha que você recebeu para continuar.
            A sessão dura {auth.session_hours ?? 2} h neste navegador.
          </p>
          <form onSubmit={login} className="mt-8 space-y-4">
            <label className="block">
              <span className="text-sm font-medium">Senha de convidados</span>
              <input
                type="password"
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                aria-invalid={!!loginError}
                aria-describedby={loginError ? "login-error" : undefined}
                className="mt-2 block w-full rounded border border-rule bg-surface px-3 py-2"
              />
            </label>
            {loginError && (
              <p id="login-error" role="alert" className="rounded border border-error/30 bg-error-soft px-3 py-2 text-sm text-error">
                {loginError}
              </p>
            )}
            <button type="submit" disabled={loggingIn || !password} className="w-full rounded bg-accent px-4 py-3 font-medium text-white disabled:opacity-40">
              {loggingIn ? "Conferindo a senha…" : "Entrar"}
            </button>
          </form>
          <p className="mt-6 text-xs leading-snug text-muted">
            Servidor gratuito com disco temporário: o documento enviado some se o servidor reiniciar ou pausar e é
            apagado automaticamente em {auth.retention_hours} h. Baixe o resultado assim que ficar pronto.
          </p>
        </main>
      ) : !result ? (
        <main className="mx-auto w-full max-w-2xl flex-1 px-4 py-10 sm:px-6 sm:py-16">
          <h2 className="font-serif text-3xl leading-tight">Envie o trabalho já escrito.</h2>
          <p className="mt-3 text-muted">
            O NORMALIZA verifica a apresentação, explica cada ocorrência com a regra e a fonte e só aplica as correções que você autorizar.
            O texto e as ideias continuam seus; o arquivo original nunca é alterado.
          </p>
          <VersionNotice detail={profileDetail} retention={retention} />

          <div className="mt-10 space-y-6">
            <label className="block">
              <span className="text-sm font-medium">Perfil de normalização</span>
              <select
                value={profileId}
                onChange={(e) => setProfileId(e.target.value)}
                className="mt-2 block w-full rounded border border-rule bg-surface px-3 py-2"
              >
                {(profiles.length ? profiles : [{ id: "UFMG_TCC_GRADUACAO", name: "UFMG — TCC / Monografia de graduação", version: "", normalization_style: "" }]).map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
              <span className="mt-1 block text-xs text-muted">Diretrizes gerais da UFMG (3. ed., 2025). A correspondência com normas ABNT ainda não foi conferida; exigências do curso, da unidade e do orientador não estão incluídas.</span>
            </label>

            <label className="block cursor-pointer rounded border border-dashed border-muted/40 bg-surface px-4 py-10 text-center hover:border-accent focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-accent sm:px-6">
              <span className="text-sm font-medium">{file ? file.name : "Escolher arquivo .docx"}</span>
              <span className="mt-1 block text-xs text-muted">Até 30 MB. Processado no servidor do NORMALIZA, sem envio a serviços de IA externos nesta versão.</span>
              <input type="file" accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document" className="sr-only" onChange={(e) => chooseFile(e.target.files?.[0] ?? null)} />
            </label>

            <button
              onClick={analyze}
              disabled={!file || !!busy}
              className="w-full rounded bg-accent px-4 py-3 font-medium text-white disabled:opacity-40"
            >
              {busy ?? "Confirmar perfil e analisar"}
            </button>
          </div>
        </main>
      ) : (
        <main className="mx-auto grid w-full max-w-[1400px] flex-1 grid-cols-1 gap-0 lg:grid-cols-[240px_1fr_420px]">
          {/* Esquerda: estrutura */}
          <nav aria-label="Estrutura do documento" className="border-r border-rule px-4 py-6 text-sm sm:px-5">
            <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted">Estrutura</h2>
            <ul className="space-y-1.5">
              {result.structure.outline.map((h) => (
                <li key={h.index} style={{ paddingLeft: (h.level - 1) * 12 }} className={h.region === "pretextual" ? "text-muted" : ""}>
                  {h.text}
                </li>
              ))}
              {result.structure.outline.length === 0 && <li className="text-muted">Nenhum título com estilo encontrado.</li>}
            </ul>
            <dl className="mt-6 grid grid-cols-2 gap-y-1 text-xs text-muted">
              {(["tables", "images", "footnotes", "hyperlinks", "sections"] as const).map((k) => (
                <div key={k} className="contents">
                  <dt>{{ tables: "Tabelas", images: "Imagens", footnotes: "Notas", hyperlinks: "Links", sections: "Seções" }[k]}</dt>
                  <dd className="text-right">{String(result.structure.inventory[k])}</dd>
                </div>
              ))}
            </dl>
          </nav>

          {/* Centro: detalhe */}
          <section className="border-r border-rule px-4 py-6 sm:px-8">
            <Summary result={result} />
            {activeFinding ? (
              <FindingDetail f={activeFinding} choice={choices[activeFinding.id]} onChoose={(o) => choose(activeFinding.id, o)} />
            ) : findings.length === 0 ? (
              <div className="mt-8 rounded border border-rule bg-surface px-5 py-4 text-sm" role="status">
                <p className="font-medium">Nenhuma ocorrência nas verificações aplicadas.</p>
                <p className="mt-1 text-muted">
                  Isso não significa que o trabalho está conforme: {result.diagnosis.summary.rules_disabled} regra(s) do perfil não foram
                  aplicadas. O motivo de cada uma está em “Verificações deste diagnóstico”, abaixo.
                </p>
              </div>
            ) : (
              <p className="mt-10 text-muted">Selecione uma ocorrência.</p>
            )}
            <RuleStatusList results={result.diagnosis.rule_results} />
            {revision && <RevisionPanel docId={result.meta.id} rev={revision} />}
          </section>

          {/* Direita: diagnóstico */}
          <aside className="flex flex-col px-4 py-6 sm:px-5 lg:sticky lg:top-0 lg:max-h-screen">
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <select aria-label="Gravidade" value={filterSev} onChange={(e) => setFilterSev(e.target.value as Severity | "all")} className="rounded border border-rule bg-surface px-2 py-1">
                <option value="all">Todas as gravidades</option>
                <option value="error">Erros</option>
                <option value="attention">Atenções</option>
                <option value="suggestion">Sugestões</option>
              </select>
              <select aria-label="Categoria" value={filterCat} onChange={(e) => setFilterCat(e.target.value)} className="rounded border border-rule bg-surface px-2 py-1">
                <option value="all">Todas as categorias</option>
                {categories.map((c) => <option key={c}>{c}</option>)}
              </select>
              <label className="flex items-center gap-1.5 text-muted">
                <input type="checkbox" checked={onlyFixable} onChange={(e) => setOnlyFixable(e.target.checked)} /> com correção
              </label>
            </div>

            <ul className="mt-4 space-y-2 pr-1 lg:flex-1 lg:overflow-y-auto">
              {visible.map((f) => (
                <li key={f.id}>
                  <div
                    className={`flex gap-3 rounded border px-3 py-2.5 ${active === f.id ? "border-accent bg-accent-soft/50" : "border-rule bg-surface"}`}
                  >
                    <input
                      type="checkbox"
                      aria-label={`Autorizar correção ${f.id}`}
                      disabled={!canSelect(f)}
                      title={f.fix_options && !choices[f.id] ? "Escolha uma das opções no detalhe da ocorrência" : undefined}
                      checked={selected.has(f.id)}
                      onChange={() => toggle(f.id)}
                      className="mt-1 disabled:opacity-20"
                    />
                    <button onClick={() => setActive(f.id)} className="flex-1 text-left">
                      <div className="flex flex-wrap items-center gap-2">
                        <SeverityTag s={f.severity} />
                        <span className="text-[11px] text-muted">{f.rule_id}</span>
                        {f.criterion_kind === "technical" && <span className="rounded border border-rule px-1 text-[10px] text-muted">critério técnico</span>}
                        {f.unverifiable && <span className="rounded border border-rule px-1 text-[10px] text-muted">conferência manual</span>}
                      </div>
                      <div className="mt-1 text-sm font-medium">{f.rule_title}</div>
                      <div className="text-xs text-muted">
                        {f.detected_value} · {locationText(f)}
                      </div>
                    </button>
                  </div>
                </li>
              ))}
              {visible.length === 0 && (
                <li className="text-sm text-muted">
                  {findings.length === 0 ? "Nenhuma ocorrência nas verificações aplicadas." : "Nenhuma ocorrência com esses filtros."}
                </li>
              )}
            </ul>

            <div className="mt-4 space-y-2 border-t border-rule pt-4">
              {!findings.some((f) => f.fix || f.fix_options) && (
                <p className="rounded bg-surface px-3 py-2 text-xs text-muted" role="status">
                  Nenhuma ocorrência desta análise tem correção automática. O que exige avaliação humana está descrito em cada ocorrência
                  e no relatório do diagnóstico.
                </p>
              )}
              <button
                onClick={selectSafe}
                disabled={!findings.some((f) => f.fix && f.automation === "safe")}
                className="w-full rounded border border-accent px-3 py-2 text-sm text-accent disabled:opacity-40"
              >
                Selecionar todas as correções seguras
              </button>
              <button
                onClick={apply}
                disabled={selected.size === 0 || !!busy}
                className="w-full rounded bg-accent px-3 py-2.5 text-sm font-medium text-white disabled:opacity-40"
              >
                {busy ?? `Gerar cópia corrigida (${selected.size} autorizada${selected.size === 1 ? "" : "s"})`}
              </button>
              <p className="text-[11px] leading-snug text-muted">
                Cada cópia parte do original intacto. Para desfazer uma correção, desmarque-a e gere outra cópia.
              </p>
            </div>
          </aside>
        </main>
      )}
    </div>
  );
}

function Summary({ result }: { result: AnalysisResult }) {
  const s = result.diagnosis.summary;
  const items = [
    ["Erros", s.findings_by_severity.error],
    ["Atenções", s.findings_by_severity.attention],
    ["Regras avaliadas", s.rules_evaluated],
    ["Não aplicadas", s.rules_disabled],
  ];
  return (
    <div>
      <div className="grid grid-cols-2 gap-px overflow-hidden rounded border border-rule bg-rule sm:grid-cols-4">
        {items.map(([k, v]) => (
          <div key={k as string} className="bg-surface px-3 py-2">
            <div className="font-serif text-xl">{v}</div>
            <div className="text-[11px] text-muted">{k}</div>
          </div>
        ))}
      </div>
      <p className="mt-2 text-[11px] text-muted">{s.note}</p>
      {result.meta.warnings.map((w) => (
        <p key={w} className="mt-2 rounded bg-attention-soft px-3 py-2 text-xs text-attention">{w}</p>
      ))}
      {result.meta.limitations?.length ? (
        <div className="mt-2 rounded border border-rule px-3 py-2 text-xs text-muted">
          <p className="font-medium text-ink">Não avaliado nesta versão (preservado na cópia):</p>
          <ul className="mt-1 list-disc pl-4">
            {result.meta.limitations.map((l) => <li key={l.kind}>{l.text}</li>)}
          </ul>
        </div>
      ) : null}
    </div>
  );
}

function VersionNotice({ detail, retention }: { detail: ProfileDetail | null; retention: number | null }) {
  const rules = detail?.rules ?? [];
  const normativeActive = rules.filter((r) => r.enabled && r.validation.status !== "auxiliary_check");
  const technical = rules.filter((r) => r.enabled && r.validation.status === "auxiliary_check");
  const pending = rules.filter((r) => !r.enabled);
  return (
    <section aria-label="Sobre esta versão" className="mt-8 rounded border border-rule bg-surface px-5 py-4 text-sm">
      {detail ? (
        <>
          <p className="text-muted">
            <strong className="text-ink">{normativeActive.length} regras das Diretrizes UFMG conferidas e ativas</strong>
            {technical.length ? `, mais ${technical.length} verificação técnica` : ""}.{" "}
            {pending.length} regras não são aplicadas, por conferência, decisão ou implementação pendente, então ausência de ocorrência nelas não significa conformidade.
            O NORMALIZA não garante aprovação acadêmica.
          </p>
          <details className="mt-3">
            <summary className="cursor-pointer font-medium">Detalhes desta versão{detail.version ? ` (${detail.version})` : ""}</summary>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-muted">
              <li>Regras normativas ativas: {normativeActive.map((r) => r.id).join(", ") || "nenhuma ainda"}.</li>
              <li>Verificações técnicas ativas (não normativas): {technical.map((r) => r.title.toLowerCase()).join("; ") || "nenhuma"}.</li>
              <li>{pending.length} regra(s) cadastrada(s) não são aplicadas, por conferência, decisão ou implementação pendente; o diagnóstico lista cada uma com o motivo.</li>
              <li>Ficha catalográfica: obrigatória para teses e dissertações nas Diretrizes UFMG; para monografia e TCC, vale a norma do curso. Confirme com o colegiado ou a biblioteca da unidade, porque o sistema não aponta ausência sem essa informação.</li>
              <li>Exigem conferência manual: a página em que a numeração começa a aparecer e o número de linhas das citações.</li>
              <li>Não avaliados (preservados na cópia): caixas de texto, formatação interna de tabelas, equações, SmartArt, gráficos, objetos incorporados, notas de fim e alterações controladas.</li>
              {retention ? <li>Seu arquivo e as cópias são apagados automaticamente em {retention} h; você pode excluir antes.</li> : null}
            </ul>
          </details>
        </>
      ) : (
        <p className="text-muted">Não foi possível carregar o estado das regras deste perfil.</p>
      )}
    </section>
  );
}

const RULE_STATUS: Record<string, string> = {
  conform: "Conforme",
  nonconform: "Com ocorrências",
  unverifiable: "Conferência manual necessária",
  not_applicable: "Não se aplica a este documento",
  disabled: "Não aplicada",
  not_implemented: "Não implementada",
};

function RuleStatusList({ results }: { results: RuleResult[] }) {
  const applied = results.filter((r) => r.status !== "disabled" && r.status !== "not_implemented");
  const notApplied = results.filter((r) => r.status === "disabled" || r.status === "not_implemented");
  return (
    <details className="mt-10 rounded border border-rule bg-surface px-4 py-3 text-sm">
      <summary className="cursor-pointer font-medium">
        Verificações deste diagnóstico: {applied.length} aplicada(s), {notApplied.length} não aplicada(s)
      </summary>
      <h3 className="mt-4 text-xs font-semibold uppercase tracking-wider text-muted">Aplicadas</h3>
      <ul className="mt-1 space-y-1">
        {applied.map((r) => (
          <li key={r.rule_id}>
            <span className="text-muted">{r.rule_id}</span> {r.title}: {RULE_STATUS[r.status] ?? r.status}
          </li>
        ))}
        {applied.length === 0 && <li className="text-muted">Nenhuma.</li>}
      </ul>
      <h3 className="mt-4 text-xs font-semibold uppercase tracking-wider text-muted">Não aplicadas (não geram ocorrência nem correção)</h3>
      <ul className="mt-1 space-y-2">
        {notApplied.map((r) => (
          <li key={r.rule_id}>
            <span className="text-muted">{r.rule_id}</span> {r.title}
            {r.reason && <span className="block text-xs text-muted">{r.reason}</span>}
          </li>
        ))}
      </ul>
    </details>
  );
}

function FindingDetail({ f, choice, onChoose }: { f: Finding; choice?: string; onChoose: (option: string) => void }) {
  return (
    <article className="mt-8">
      <div className="flex items-center gap-2">
        <SeverityTag s={f.severity} />
        <span className="text-xs text-muted">{f.category_label} · {f.rule_id}</span>
      </div>
      <h2 className="mt-2 font-serif text-2xl">{f.rule_title}</h2>
      <dl className="mt-5 space-y-3 text-sm">
        <div className="rounded border border-rule bg-surface px-4 py-3">
          <dt className="text-xs font-semibold uppercase tracking-wider text-muted">{f.unverifiable ? "Conferência manual" : "O que está errado"}</dt>
          <dd className="mt-1"><strong>{f.detected_value}</strong> <span className="text-muted">em {locationText(f).toLowerCase()}</span></dd>
          <dd className="mt-1 text-muted">{f.explanation}</dd>
        </div>
        <div className="rounded border border-rule bg-surface px-4 py-3">
          <dt className="text-xs font-semibold uppercase tracking-wider text-muted">Como deve ficar</dt>
          <dd className="mt-1">{f.expected_value}</dd>
        </div>
        <div className="rounded border border-accent/40 bg-accent-soft/40 px-4 py-3">
          <dt className="text-xs font-semibold uppercase tracking-wider text-muted">Como arrumar</dt>
          <dd className="mt-1">{f.suggested_action}<span className="block text-xs text-muted">{AUTOMATION[f.automation]}</span></dd>
        </div>
      </dl>
      {f.fix_options && (
        <fieldset className="mt-5 rounded border border-rule bg-surface px-4 py-3">
          <legend className="px-1 text-xs font-semibold uppercase tracking-wider text-muted">Escolha a forma que o seu trabalho adota</legend>
          {f.fix_options.map((o) => (
            <label key={o.id} className="mt-1 flex items-center gap-2 text-sm">
              <input type="radio" name={`opt-${f.id}`} checked={choice === o.id} onChange={() => onChoose(o.id)} />
              {o.label}
            </label>
          ))}
        </fieldset>
      )}
      {f.location.paragraphs && (
        <div className="mt-6">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted">Onde está</h3>
          <ol className="mt-2 space-y-2">
            {f.location.paragraphs.slice(0, 30).map((p) => (
              <li key={p.index} className="rounded border-l-2 border-rule bg-surface px-3 py-2 font-serif text-[15px]">
                {p.excerpt || <em className="text-muted">(sem texto)</em>}
                <span className="ml-2 font-sans text-[11px] text-muted">§{p.index} · seção {p.section}</span>
              </li>
            ))}
          </ol>
          {f.location.paragraphs.length > 30 && <p className="mt-2 text-xs text-muted">+{f.location.paragraphs.length - 30} trechos</p>}
        </div>
      )}
      <details className="mt-6 rounded border border-rule bg-surface px-4 py-3 text-sm">
        <summary className="cursor-pointer font-medium">Ficha técnica e fonte</summary>
        <dl className="mt-3 grid grid-cols-[110px_1fr] gap-x-4 gap-y-2">
          <dt className="text-muted">Confiança</dt><dd>{CONFIDENCE[f.confidence] ?? f.confidence}</dd>
          <dt className="text-muted">Fonte</dt><dd>{f.source_label}<span className="block text-xs text-muted">{VALIDATION[f.validation_status] ?? f.validation_status}</span></dd>
          {f.rule_description && (<><dt className="text-muted">Resumo</dt><dd>{f.rule_description}</dd></>)}
          {f.engine_behavior && (<><dt className="text-muted">Verificação</dt><dd className="text-xs text-muted">{f.engine_behavior}</dd></>)}
          {f.scope_label && (<><dt className="text-muted">Abrangência</dt><dd>{f.scope_label}<span className="block text-xs text-muted">Exigência {f.normative_force_label}</span>{f.abnt_label && <span className="block text-xs text-muted">Norma ABNT: {f.abnt_label}</span>}</dd></>)}
        </dl>
      </details>
    </article>
  );
}

function RevisionPanel({ docId, rev }: { docId: string; rev: Revision }) {
  return (
    <section className="mt-10 rounded border border-accent/40 bg-accent-soft/40 p-5" aria-live="polite">
      <h2 className="font-serif text-xl">Cópia corrigida gerada</h2>
      <p className="mt-1 text-sm text-muted">{rev.changelog.length} correção(ões) aplicada(s). O original continua intacto.</p>
      <ol className="mt-4 space-y-2 text-sm">
        {rev.changelog.map((c) => (
          <li key={c.finding_id} className="rounded border border-rule bg-surface px-3 py-2">
            <span className="text-xs text-muted">{c.rule_id} · {c.finding_id}</span>
            <span className="block font-medium">{c.rule_title}</span>
            <span className="block text-xs">
              {c.before} → {c.after}
              {c.choice ? " (opção escolhida por você)" : ""} · {c.targets.length} alvo(s)
              {c.status && c.status !== "applied" ? ` · ${c.status === "partial" ? "aplicada em parte" : "não aplicada"}` : ""}
            </span>
          </li>
        ))}
      </ol>
      <ul className="mt-4 space-y-1 text-sm">
        {rev.integrity.checks.map((c) => (
          <li key={c.name}>
            <span className={c.ok ? "text-accent" : "text-error"}>{c.ok ? "✔" : "✘"}</span> {c.name}
          </li>
        ))}
        {rev.render?.checks?.map((c) => (
          <li key={c.name}>
            <span className={c.ok ? "text-accent" : "text-error"}>{c.ok ? "✔" : "✘"}</span> {c.name}
            {c.detail ? <span className="text-muted"> — {c.detail}</span> : null}
          </li>
        ))}
      </ul>
      {rev.render?.degraded && rev.render.note && (
        <p className="mt-4 rounded bg-attention-soft px-3 py-2 text-sm text-attention" role="alert">
          {rev.render.note}
        </p>
      )}
      {rev.changelog.some((c) => c.skipped?.length) && (
        <div className="mt-4 rounded bg-attention-soft px-3 py-2 text-xs text-attention">
          <p className="font-medium">Correções não aplicadas em alguns trechos:</p>
          <ul className="mt-1 list-disc pl-4">
            {rev.changelog.flatMap((c) =>
              (c.skipped ?? []).map((sk) => (
                <li key={`${c.finding_id}-${sk.paragraph}`}>
                  {c.rule_title}, §{sk.paragraph}: {sk.reason}
                </li>
              )),
            )}
          </ul>
        </div>
      )}
      <div className="mt-5 flex flex-wrap gap-2 text-sm">
        <a className="rounded bg-accent px-3 py-2 text-white" href={downloadUrl(docId, rev.id, "docx")}>Baixar DOCX</a>
        {rev.files.pdf && <a className="rounded border border-accent px-3 py-2 text-accent" href={downloadUrl(docId, rev.id, "pdf")}>PDF para conferência</a>}
        <a className="rounded border border-accent px-3 py-2 text-accent" href={downloadUrl(docId, rev.id, "report")}>Relatório</a>
        <a className="rounded border border-accent px-3 py-2 text-accent" href={downloadUrl(docId, rev.id, "changelog")}>Histórico</a>
      </div>
    </section>
  );
}
