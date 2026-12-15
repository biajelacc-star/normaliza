// Sem NEXT_PUBLIC_API_URL, a API acompanha o host da página: abrir em
// 127.0.0.1:3000 chama 127.0.0.1:8000, e localhost chama localhost.
export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ??
  (typeof window !== "undefined" ? `http://${window.location.hostname}:8000` : "http://localhost:8000");

export type Severity = "critical" | "error" | "attention" | "suggestion";

export interface ParagraphLoc {
  index: number;
  excerpt: string;
  section: number;
  region: string;
}

export interface Finding {
  id: string;
  rule_id: string;
  rule_title: string;
  category: string;
  category_label: string;
  severity: Severity;
  confidence: string;
  location: {
    paragraphs?: ParagraphLoc[];
    sections?: number[];
    footnotes?: { id: string; excerpt: string }[];
    headers?: string[];
    document?: boolean;
  };
  affected_count: number;
  detected_value: string;
  expected_value: string;
  explanation: string;
  source_label: string;
  validation_status: string;
  suggested_action: string;
  automation: "safe" | "assisted" | "none";
  fix: { action: string; params: Record<string, unknown> } | null;
  fix_options?: { id: string; label: string }[] | null;
  normative_force?: string;
  normative_force_label?: string;
  scope_label?: string;
  normative_layer?: string;
  abnt_label?: string;
  criterion?: string | null;
  criterion_kind?: "normative" | "technical" | null;
  rule_description?: string | null;
  engine_behavior?: string | null;
  unverifiable: boolean;
}

export interface RuleResult {
  rule_id: string;
  title: string;
  category_label: string;
  status: string;
  validation_status: string;
  reason?: string;
  implemented?: boolean;
  occurrences?: number;
}

export interface Summary {
  rules_total: number;
  rules_evaluated: number;
  rules_conform: number;
  rules_nonconform: number;
  rules_unverifiable: number;
  rules_not_applicable: number;
  rules_disabled: number;
  findings_by_severity: Record<Severity, number>;
  auto_fixable: number;
  note: string;
}

export interface AnalysisResult {
  meta: {
    id: string;
    filename: string;
    sha256: string;
    warnings: string[];
    limitations?: { kind: string; count: number; text: string }[];
    profile_id: string;
  };
  structure: {
    inventory: Record<string, number | boolean>;
    landmarks: { introducao: number | null; referencias: number | null; textual_region_confident: boolean };
    outline: { index: number; level: number; text: string; region: string }[];
  };
  diagnosis: {
    summary: Summary;
    findings: Finding[];
    rule_results: RuleResult[];
    profile_id: string;
    profile_version: string;
    notices?: { kind: string; text: string }[];
  };
}

export interface Revision {
  id: string;
  finding_ids: string[];
  changelog: {
    finding_id: string;
    rule_id: string;
    rule_title: string;
    before: string;
    after: string;
    choice?: string | null;
    targets: unknown[];
    status?: "applied" | "partial" | "blocked";
    skipped?: { paragraph: number; reason: string }[];
  }[];
  integrity: { ok: boolean; checks: { name: string; ok: boolean; detail: string }[] };
  render: { ok: boolean | null; pages?: number; text_coverage?: number | null; checks?: { name: string; ok: boolean; detail: string }[]; network_isolated?: boolean } | null;
  files: { docx: string; pdf: string | null; report: string };
}

export interface ProfileSummary {
  id: string;
  name: string;
  version: string;
  normalization_style: string;
}

async function parseError(res: Response): Promise<never> {
  let message = `Erro ${res.status}`;
  try {
    const body = await res.json();
    message = body?.detail?.message ?? body?.detail ?? message;
  } catch {
    /* resposta sem JSON */
  }
  throw new Error(typeof message === "string" ? message : JSON.stringify(message));
}

export async function getProfiles(): Promise<ProfileSummary[]> {
  const res = await fetch(`${API_URL}/api/profiles`);
  if (!res.ok) return parseError(res);
  return res.json();
}

export interface ProfileRule {
  id: string;
  title: string;
  enabled: boolean;
  validation: { status: string };
}

export interface ProfileDetail extends ProfileSummary {
  rules: ProfileRule[];
}

export async function getProfileDetail(profileId: string): Promise<ProfileDetail> {
  const res = await fetch(`${API_URL}/api/profiles/${encodeURIComponent(profileId)}/rules`);
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function getHealth(): Promise<{ status: string; retention_hours?: number }> {
  const res = await fetch(`${API_URL}/api/health`);
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function uploadDocument(file: File, profileId: string): Promise<AnalysisResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("profile_id", profileId);
  const res = await fetch(`${API_URL}/api/documents`, { method: "POST", body: form });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function createRevision(docId: string, findingIds: string[], choices: Record<string, string> = {}): Promise<Revision> {
  const res = await fetch(`${API_URL}/api/documents/${docId}/revisions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ finding_ids: findingIds, choices }),
  });
  if (!res.ok) return parseError(res);
  return res.json();
}

export async function deleteDocument(docId: string): Promise<void> {
  const res = await fetch(`${API_URL}/api/documents/${docId}`, { method: "DELETE" });
  if (!res.ok) return parseError(res);
}

export function diagnosisReportUrl(docId: string) {
  return `${API_URL}/api/documents/${docId}/report?download=1`;
}

export function downloadUrl(docId: string, revId: string, kind: "docx" | "pdf" | "report" | "changelog") {
  return `${API_URL}/api/documents/${docId}/revisions/${revId}/${kind}`;
}
