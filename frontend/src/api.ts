export type Lang = "en" | "hi" | "hinglish" | "ta";
export type Disease = "dengue" | "malaria" | "tb" | "diabetes" | "fever";
export const languages = {
  auto: "Auto detect",
  en: "English",
  hi: "हिन्दी",
  hinglish: "Hinglish",
  ta: "தமிழ்",
};
export type Chunk = {
  disease: Disease | "general";
  section: string;
  source_id: string;
  source_url: string;
  source_title: string;
  organization: string;
  page: number | null;
  text: string;
  publication_date: string | null;
};
export type Ref = { id: string; chunk: Chunk; score: number | null };
export type Answer = {
  action: string;
  language: Lang;
  mode: string;
  reason: string;
  heading: string;
  text: string;
  warning: string;
  citations: Ref[];
  blocks?: {
    disease: Disease;
    section: string;
    text: string;
    source: number;
  }[];
  trace: {
    detected: string;
    intent?: string;
    depth?: string;
    duration?: boolean;
    introduction?: string;
    eligibility?: string;
    translation?: string;
    translation_ms?: number;
    retrieval_route?: string;
    queries?: number;
    stages?: Record<string, string>;
    action?: string;
    reason?: string;
    provider?: string;
    provider_error?: string;
    threshold?: number;
    context_used?: boolean;
    reformulated?: boolean;
    total_ms?: number;
    embedding_ms?: number;
    search_ms?: number;
    generation_ms?: number;
    top3?: [string, number][];
  };
};
export type Turn = { q: string; r?: Answer; error?: string };
export type Library = {
  sources: Record<
    string,
    {
      url: string;
      title: string;
      organization: string;
      revision: string | null;
      retrieved: string;
      format: string;
      sha256: string;
      sections: Record<string, string>;
    }
  >;
  passages: { id: string; chunk: Chunk; summary: Record<Lang, string> }[];
};
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch("/api/" + path, init);
  if (!r.ok)
    throw Error(
      r.status === 429
        ? "Too many requests. Please wait a minute."
        : "Unable to load this request. Please try again.",
    );
  return r.json();
}
export function memory(turns: Turn[]) {
  const last = turns.slice().reverse().find(({ r }) =>
    !["THANKS", "FEEDBACK", "REFERENCE"].includes(r?.reason ?? ''),
  )?.r;
  if (!last) return undefined;
  if (last.action === "escalate")
    return { urgent: true, language: last.language };
  if (last.action !== "answer") return undefined;
  const current = last.trace.intent === "compare" ? undefined : last.citations[0]?.chunk.disease;
  const older = turns
    .slice(0, -1)
    .reverse()
    .find((t) => topic([t]) && topic([t]) !== current);
  return {
    ids: last.citations.map((c) => c.id),
    language: last.language,
    duration: last.trace.duration,
    depth: last.trace.depth ?? "standard",
    older: older ? topic([older]) : undefined,
  };
}
export function topic(turns: Turn[]) {
  const last = turns.at(-1)?.r;
  return last?.action === "answer" && last.trace?.intent !== "compare"
    ? last.citations[0]?.chunk.disease
    : undefined;
}
export function label(s: string) {
  return s.replaceAll("_", " ").replace(/^./, (v) => v.toUpperCase());
}
export const modes: Record<string, string> = {
  gemini: "Gemini · constrained composition",
  groq: "Groq · constrained composition",
  local: "Local evidence",
  fallback: "Local fallback · provider unavailable or invalid",
  escalate: "Emergency guidance",
  refuse: "Safety boundary",
  clarify: "Clarification",
  abstain: "Insufficient evidence",
  service: "Service unavailable",
  insufficient: "Insufficient evidence",
};

export function followUp(r: Answer) {
  if (r.action !== "answer" || r.trace.intent === "compare") return;
  const disease = r.citations[0]?.chunk.disease;
  if (!disease || disease === "general" || disease === "fever") return;
  const covered = new Set(r.citations.map(({ chunk }) => chunk.section));
  if (!covered.has("prevention"))
    return {
      en: "How can it be prevented?",
      hi: "इससे कैसे बच सकते हैं?",
      hinglish: "Aur isse kaise bach sakte hain?",
      ta: "எப்படி இதைத் தடுப்பது?",
    }[r.language];
  if (!covered.has("symptoms"))
    return {
      en: "What are its common symptoms?",
      hi: "इसके आम लक्षण क्या हैं?",
      hinglish: "Iske aam lakshan kya hain?",
      ta: "அதன் அறிகுறிகள் என்ன?",
    }[r.language];
}
