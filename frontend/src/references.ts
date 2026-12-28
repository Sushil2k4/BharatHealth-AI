import type { Answer, Lang } from "./api";
export const readingLabels: Record<
  Lang,
  {
    evidence: string;
    trace: string;
    contents: string;
    latest: string;
    source: string;
  }
> = {
  en: {
    evidence: "Supporting evidence",
    trace: "Research trace",
    contents: "Contents",
    latest: "Jump to latest",
    source: "Source",
  },
  hi: {
    evidence: "सहायक स्रोत",
    trace: "उत्तर कैसे बना",
    contents: "विषय सूची",
    latest: "आखिरी सवाल",
    source: "स्रोत",
  },
  hinglish: {
    evidence: "Jaankari ke srot",
    trace: "Jawab kaise bana",
    contents: "Sawal",
    latest: "Aakhri sawal",
    source: "Srot",
  },
  ta: {
    evidence: "ஆதாரங்கள்",
    trace: "பதில் உருவான விதம்",
    contents: "கேள்விகள்",
    latest: "கடைசி கேள்வி",
    source: "ஆதாரம்",
  },
};

// Numeric tokens have meaning only inside a structured introduction with a matching ID sequence.
export function introduction(r: Answer): (string | number)[] {
  const text = r.trace.introduction ?? "",
    ids = r.trace.intro_ids;
  if (!ids?.length) return [text];
  const parts = text.split(/(\[[1-9]\d*\])/g);
  if (parts.length !== 2 * ids.length + 1) return [text];
  const result: (string | number)[] = [];
  for (const [i, s] of parts.entries()) {
    if (i % 2 === 0) {
      result.push(s);
      continue;
    }
    const n = Number(s.slice(1, -1));
    if (
      !r.blocks?.some((b) => b.source === n) ||
      r.citations[n - 1]?.id !== ids[(i - 1) / 2]
    )
      return [text];
    result.push(n);
  }
  return result;
}
export function validAnswer(r: Answer) {
  if (
    !r ||
    typeof r.text !== "string" ||
    !r.text.trim() ||
    !Object.hasOwn(readingLabels, r.language) ||
    !r.trace ||
    !Array.isArray(r.citations) ||
    !["answer", "escalate", "refuse", "abstain", "clarify"].includes(r.action)
  )
    return false;
  if (r.action === "answer" && !r.citations.length) return false;
  if (
    !r.citations.every(
      ({ id, chunk: c }) =>
        typeof id === "string" &&
        !!id &&
        c &&
        typeof c.text === "string" &&
        c.text.length &&
        typeof c.source_title === "string" &&
        typeof c.source_url === "string" &&
        /^https:\/\//i.test(c.source_url),
    )
  )
    return false;
  if (new Set(r.citations.map((c) => c.id)).size !== r.citations.length)
    return false;
  return (
    Array.isArray(r.blocks) &&
    r.blocks.every((b) => {
      const c = r.citations[b.source - 1]?.chunk;
      return (
        Number.isInteger(b.source) &&
        typeof b.text === "string" &&
        c &&
        c.disease === b.disease &&
        c.section === b.section
      );
    })
  );
}
