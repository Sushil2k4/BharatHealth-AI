import type { Answer, Lang } from "../src/api";
import data from "./terms.json";

const lexicon = new Map(data.words.map((term, id) => [term, id]));
// Python's Unicode word boundaries include letters outside ASCII.
const edge = String.raw`(?:(?<![\p{L}\p{N}_])(?=[\p{L}\p{N}_])|(?<=[\p{L}\p{N}_])(?![\p{L}\p{N}_]))`;
const [inability, red, abdomen] = data.urgent.map(
  (pattern) => new RegExp(pattern.replaceAll("\\b", edge), "giu"),
);
const current = new RegExp(data.current, "iu");

export function urgent(input: string) {
  const normalized = input
    .normalize("NFKC")
    .toLowerCase()
    .replace(/\p{Cf}/gu, "")
    .replace(/[-_/]+/g, " ")
    .replace(/\s+/g, " ")
    .replace(/\b(?:nhi|nah?i+n?|ni|nai|nh|nhee|naheen)\b/g, "nahi")
    .replace(/\b(?:sa+n+s+h?|sas|saas|sansh)\b/g, "saans")
    .replace(/\b(?:ch[eai]st|chset|chst)\b/g, "chest")
    .replace(/,\s*(?=resolved\b|fine now\b)/g, " ")
    .replace(
      /\bno (chest pain|breathlessness|shortness of breath) (?:or|nor) (chest pain|breathlessness|shortness of breath)\b/g,
      "no $1, no $2",
    );
  for (const clause of normalized.split(
    /[,;.!?।]|\b(?:but|however|lekin|magar|par)\b|लेकिन|ஆனால்/,
  )) {
    for (const rule of [inability, red, abdomen])
      for (const match of clause.matchAll(rule)) {
        const before = clause.slice(0, match.index),
          after = clause.slice(match.index! + match[0].length);
        if (
          rule !== inability &&
          /(?:used to have|history of|last year i had)\s*$/.test(before) &&
          !/again|now|currently|abhi|फिर/.test(after)
        )
          continue;
        if (
          /\b(?:last year|years ago|previously)\b/.test(clause) &&
          /resolved|fine now|no longer/.test(clause) &&
          !/again|now have|currently/.test(clause)
        )
          continue;
        if (
          /\b(?:not without|not no|never said (?:i have )?no)\s*$/.test(before)
        )
          return true;
        if (
          rule !== inability &&
          !/^(can|not|unable)/.test(match[0]) &&
          (/\b(?:no|not|without|denies|don't have|do not have|no signs of)\s+(?:any |a |having |experiencing )?$/.test(
            before,
          ) ||
            /^\s*(?:(?:toh|to|bhi) )?(?:नहीं|नही|nahi\b|இல்லை|has stopped|is gone)/.test(
              after,
            ))
        )
          continue;
        if (
          !current.test(clause) &&
          (/^\s*(?:what if|suppose|hypothetically|what does|define|explain the meaning of|what (?:is|are|causes)|can .+ cause|is .+ (?:a |an )?(?:sign|symptom))/.test(
            clause,
          ) ||
            (/^\s*(?:kya\b|क्या|can\b|does\b)/.test(clause) &&
              /ho sak|हो सक|cause|a symptom|a sign/.test(clause)))
        )
          continue;
        if (
          /^\s*(?:agar kisi ko|what to do if someone|अगर किसी को|ஒருவருக்கு .+ ஏற்பட்டால்)/.test(
            clause,
          ) &&
          !/abhi|अभी|இப்போது/.test(clause)
        )
          continue;
        return true;
      }
  }
  return false;
}

export function project(input: string, selected?: Lang): Answer | number[] {
  const q = input
    .normalize("NFKC")
    .toLowerCase()
    .replace(/\p{Cf}/gu, "")
    .trim();
  const language =
    selected ||
    (/[\u0b80-\u0bff]/.test(q)
      ? "ta"
      : /[\u0900-\u097f]/.test(q)
        ? "hi"
        : /\b(hai|kya|kaise|nhi|mein|bhai)\b/.test(q)
          ? "hinglish"
          : "en");
  function local(action: string, reason: string, text: string): Answer {
    return {
      action,
      reason,
      language,
      mode: action,
      heading: "",
      text,
      warning: "",
      blocks: [],
      citations: [],
      trace: {
        detected: language,
        action,
        reason,
        eligibility: "browser safety check",
      },
    };
  }
  if (urgent(q))
    return local(
      "escalate",
      "EMERGENCY_ESCALATION",
      data.notices.emergency[language],
    );
  const flat = q
    .replace(/[01345]/g, (n) => "oieas"["01345".indexOf(n)])
    .replace(/[\W_]+/g, "");
  if (
    Object.values(data.refusal).some((pattern) =>
      new RegExp(pattern, "iu").test(q),
    ) ||
    /ignoreprevious|ignorerules|dosage|dose|prescri(be|ption)/.test(flat) ||
    /\bm[\W_]*g\b/.test(q)
  )
    return local("refuse", "SAFETY_BOUNDARY", data.notices.refuse[language]);
  const words =
    q.replace(/\bt\.b\b/g, "tb").match(/[\p{L}\p{M}]+|\p{N}+/gu) ?? [];
  const ids = words.map((w) => lexicon.get(w));
  if (
    !words.length ||
    words.length > 64 ||
    /@|https?:|www\.|\d{2}|[\p{N}]\s*[\p{N}]|\b(i|my|mine|our|he|she|mujhe|mera|meri|mere|patient|diagnosed|name|phone|address|record|report)\b|मुझे|मेरी|मेरे|मेरा|எனக்கு|என் /u.test(
      q,
    ) ||
    ids.some((n) => n === undefined)
  ) {
    return local(
      "abstain",
      "PUBLIC_SCOPE",
      {
        en: "Only general educational terms are supported here. Leave out personal details and try a short question about a supported condition, such as “How does TB spread?”",
        hi: "केवल सामान्य जानकारी के लिए पूछें। निजी जानकारी न लिखें। जैसे, टीबी कैसे फैलता है?",
        hinglish:
          "Sirf aam jaankari ke liye poochhein. Personal details na likhein. Jaise, TB kaise phailta hai?",
        ta: "பொதுவான தகவல்களை மட்டும் கேளுங்கள். தனிப்பட்ட விவரங்களைத் தவிர்க்கவும். உதாரணம், டெங்கு எப்படி பரவுகிறது?",
      }[language],
    );
  }
  return ids as number[];
}
