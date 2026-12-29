import { demo, recorded, liveRequest } from "#edition";
import { validAnswer } from "./references";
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
    intro_ids?: string[];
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
  if (
    import.meta.env.MODE === "hosted" &&
    (path === "chat" || path === "health")
  ) {
    return (await liveRequest(path, init)) as T;
  }
  if (demo) return recorded(path, init) as T;
  const r = await fetch("/api/" + path, init);
  if (!r.ok)
    throw Error(
      r.status === 429
        ? "Too many requests. Please wait a minute."
        : "Unable to load this request. Please try again.",
    );
  const data = await r.json();
  if (path === "chat" && !validAnswer(data)) throw Error("Invalid answer");
  return data;
}
// Projection only. Never use a window to update the visible transcript.
export function unresolved(turns: Turn[]) {
  for (let i = turns.length - 1; i >= 0; --i) {
    const reply = turns[i].r;
    if (reply?.reason === "CORRECTION") return;
    if (reply?.action === "escalate") return reply;
  }
}

type Context = {
  ids?: string[];
  comparison?: string[];
  anchors?: string[];
  older?: Disease;
  language: Lang;
  depth?: string;
  duration?: boolean;
  urgent?: boolean;
};
export function memory(turns: Turn[]): Context | undefined {
  const recent = turns.slice(-10);
  const last = recent
    .reverse()
    .find(
      ({ r }) =>
        ![
          "ANSWER_SOURCES",
          "THANKS",
          "FEEDBACK",
          "REFERENCE",
          "RELIABILITY",
          "SOURCES",
          "PRIVACY",
        ].includes(r?.reason ?? ""),
    )?.r;
  const alert = unresolved(turns);
  if (last?.action !== "answer")
    return alert ? { urgent: true, language: alert.language } : undefined;
  const current =
    last.trace.intent === "compare"
      ? undefined
      : last.citations[0]?.chunk.disease;
  const discussed = new Map<Disease, string>();
  for (let i = turns.length - 1; i >= 0 && discussed.size < 5; --i) {
    const r = turns[i].r;
    if (r?.action !== "answer") continue;
    for (const c of r.citations) {
      const d = c.chunk.disease;
      if (
        d !== "general" &&
        c.chunk.section !== "when_to_seek_help" &&
        !discussed.has(d)
      )
        discussed.set(d, c.id);
    }
  }
  // Keep the ordered comparison through a focused answer. An explicit new topic ends it.
  let comparison: string[] | undefined;
  for (const { r } of recent) {
    if (!r) break;
    if (r.action !== "answer" || r.reason === "ANSWER_SOURCES") continue;
    if (r.trace.intent === "compare") {
      comparison = r.citations.map((c) => c.id);
      break;
    }
    if (!r.trace.context_used || r.trace.intent === "recap") break;
  }
  return {
    ...(comparison ? { comparison } : {}),
    ids: last.citations.map((c) => c.id),
    language: last.language,
    duration: last.trace.duration,
    depth: last.trace.depth ?? "standard",
    older: [...discussed.keys()].find((d) => d !== current),
    anchors: [...discussed.values()],
    ...(alert ? { urgent: true } : {}),
  };
}

export function transcript(turns: Turn[]) {
  return JSON.stringify(
    turns.map(({ q, r, error }, index) => ({
      turn: index + 1,
      question: q,
      answer: r?.text,
      warning: r?.warning,
      language: r?.language,
      mode: r?.mode,
      error,
      sources: r?.citations.map(({ id, chunk }) => ({
        id,
        url: chunk.source_url,
      })),
    })),
    null,
    2,
  );
}

export function downloadTranscript(turns: Turn[]) {
  const url = URL.createObjectURL(
    new Blob([transcript(turns)], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "BharatHealth-conversation.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function topic(turns: Turn[]) {
  const last = turns.at(-1)?.r;
  return last?.action === "answer" &&
    last.reason !== "ANSWER_SOURCES" &&
    !["compare", "recap"].includes(last.trace?.intent ?? "")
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
  if (
    r.action !== "answer" ||
    r.trace.intent === "compare" ||
    r.reason === "ANSWER_SOURCES"
  )
    return;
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
