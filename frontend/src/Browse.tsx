import { useEffect, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  Search,
  ShieldCheck,
  Leaf,
  Droplets,
  Activity,
  Wind,
  Thermometer,
} from "lucide-react";
import {
  api,
  label,
  languages,
  type Library,
  type Lang,
  type Disease,
} from "./api";
const conditions = {
  dengue: "Dengue",
  malaria: "Malaria",
  tb: "Tuberculosis",
  diabetes: "Type 2 diabetes",
  fever: "Acute viral fever",
};
const sections = [
  "overview",
  "symptoms",
  "when_to_seek_help",
  "prevention",
  "transmission",
  "risk_factors",
  "management",
];
const headings = {
  hi: ["परिचय", "लक्षण", "तुरंत मदद", "बचाव", "फैलाव", "जोखिम", "देखभाल"],
  ta: [
    "அறிமுகம்",
    "அறிகுறிகள்",
    "அவசர உதவி",
    "தடுப்பு",
    "பரவல்",
    "ஆபத்து",
    "கவனிப்பு",
  ],
  hinglish: [
    "Jaankari",
    "Lakshan",
    "Turant madad",
    "Bachav",
    "Kaise phailta hai",
    "Khatra",
    "Dekhbhal",
  ],
  en: sections.map(label),
};
export function Browse({
  library,
  ask,
  initial,
}: {
  library: boolean;
  ask: (q: string) => void;
  initial: Lang;
}) {
  const [data, set] = useState<Library>(),
    [failed, fail] = useState(false),
    [cond, change] = useState(""),
    [org, filter] = useState(""),
    [sec, section] = useState(""),
    [q, search] = useState(""),
    [lang, select] = useState(initial);
  useEffect(() => {
    api<Library>("library")
      .then(set)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p role="status">
        {failed
          ? "Evidence unavailable. Check the local corpus and reload."
          : "Reading source manifest…"}
      </p>
    );
  const { sources, passages } = data;
  const diseases = Object.entries(conditions);
  if (!library) {
    const d = (cond || "dengue") as Disease;
    const part = passages
      .filter((p) => p.chunk.disease === d)
      .sort(
        (a, b) =>
          ((sections.indexOf(a.chunk.section) + 10) % 10) -
          ((sections.indexOf(b.chunk.section) + 10) % 10),
      );
    return (
      <>
        <p>Browse health topics and check the evidence behind each summary.</p>
        <div className="tabs">
          {diseases.map(([v, l], i) => {
            const Icon = [Droplets, Leaf, Wind, Activity, Thermometer][i];
            return (
              <button key={v} aria-pressed={v === d} onClick={() => change(v)}>
                <Icon size={17} />
                {l}
              </button>
            );
          })}
        </div>
        <div className="row">
          <h2>{conditions[d]}</h2>
          <select
            aria-label="Summary language"
            value={lang}
            onChange={(e) => select(e.target.value as Lang)}
          >
            {Object.entries(languages)
              .slice(1)
              .map(([v, l]) => (
                <option key={v} value={v}>
                  {l}
                </option>
              ))}
          </select>
        </div>
        {d === "fever" && (
          <p>
            Seasonal flu is one example. A fever alone cannot identify the
            cause.
          </p>
        )}
        {part.map(({ id, chunk: c, summary }) => (
          <section
            className={
              "entry " + (c.section === "when_to_seek_help" ? "warning" : "")
            }
            key={id}
          >
            <h3>
              {headings[lang][sections.indexOf(c.section)] ?? label(c.section)}
            </h3>
            <p>{summary[lang]}</p>
            <a target="_blank" rel="noreferrer" href={c.source_url}>
              {c.organization} · {c.source_title} {c.page && " · p. " + c.page}{" "}
              ↗
            </a>
          </section>
        ))}
        <h2>Ask ArogyaVani</h2>
        {["What are the symptoms of ", "How can I prevent "].map((prompt) => (
          <button
            key={prompt}
            className="prompt"
            onClick={() => ask(prompt + conditions[d] + "?")}
          >
            {prompt}
            {conditions[d]}?<ArrowRight />
          </button>
        ))}
      </>
    );
  }
  const matches = passages.filter(
    ({ chunk: c }) =>
      (!cond || c.disease === cond) &&
      (!org || c.organization === org) &&
      (!sec || c.section === sec) &&
      [c.source_title, c.text, c.organization, c.disease, label(c.section)]
        .join(" ")
        .toLowerCase()
        .includes(q.toLowerCase().trim()),
  );
  const ids = Array.from(new Set(matches.map((x) => x.chunk.source_id)));
  return (
    <>
      <p>
        {Object.keys(sources).length} documents · {passages.length} indexed
        passages. Hashes check source integrity, not clinical accuracy.
      </p>
      <div className="search">
        <Search size={18} />
        <input
          type="search"
          aria-label="Search documents"
          placeholder="Search titles or excerpts"
          value={q}
          onChange={(e) => search(e.target.value)}
        />
      </div>
      <div className="tabs">
        {[
          diseases,
          Array.from(new Set(passages.map((p) => p.chunk.organization))).map(
            (s) => [s, s],
          ),
          Array.from(new Set(passages.map((p) => p.chunk.section))).map((s) => [
            s,
            label(s),
          ]),
        ].map((options, i) => (
          <select
            key={i}
            aria-label={["Condition", "Source", "Section"][i]}
            value={[cond, org, sec][i]}
            onChange={(e) => [change, filter, section][i](e.target.value)}
          >
            <option value="">
              {["All conditions", "All publishers", "All sections"][i]}
            </option>
            {options.map(([v, l]) => (
              <option key={v} value={v}>
                {l}
              </option>
            ))}
          </select>
        ))}
      </div>
      <small aria-live="polite">
        {ids.length} documents · {matches.length} matching passages
      </small>
      {ids.map((id) => {
        const s = sources[id],
          items = matches.filter((p) => p.chunk.source_id === id);
        return (
          <details key={id}>
            <summary>
              <BookOpen />
              {s.title}
              <small>
                {s.organization} · {items.length} of{" "}
                {Object.keys(s.sections).length}
              </small>
            </summary>
            <div className="detail">
              <p>
                Source date {s.revision || "unavailable"} · Retrieved{" "}
                {s.retrieved} · {s.format.toUpperCase()}
              </p>
              <a target="_blank" href={s.url} rel="noreferrer">
                Open official document ↗
              </a>
              {items.map(({ id, chunk: c }) => (
                <div className="entry" key={id}>
                  <strong>
                    {label(c.section)} {c.page && " · p. " + c.page}
                  </strong>
                  <p>{c.text}</p>
                  <small>{id}</small>
                </div>
              ))}
              <small>
                Selected passages hash-checked · Original SHA-256 {s.sha256}
              </small>
            </div>
          </details>
        );
      })}
    </>
  );
}
export function Trust() {
  return (
    <>
      <p>
        Health education in English, Hindi, Hinglish and Tamil. No clinical
        validation or institutional endorsement.
      </p>
      {[
        [
          "In an emergency",
          "In India, call 112 immediately. Don't wait for this app. Pattern matching can miss symptoms and cannot tell you that you are safe.",
        ],
        [
          "What you can ask",
          "Ask about dengue, malaria, tuberculosis, type 2 diabetes or fever. The assistant cannot diagnose, prescribe or advise changes to medication.",
        ],
        [
          "Where answers come from",
          "We match your question with selected English WHO and Indian government passages. Localized summaries are project-authored and await clinical and language review. We withhold answers when evidence is missing.",
        ],
        [
          "What stays private",
          "The last ten turns live in this tab. New conversation clears them. Only the previous answered topic can be sent with your next question. No conversation database. Avoid identifying details. Only adult developer research examples can use Gemini or Groq with consent. They send a public topic, language and selected facts. Providers may retain and review data. Free text stays with this app server.",
        ],
        [
          "What can go wrong",
          "Language detection and rules can misinterpret negation, spelling or context. Cosine scores measure text relevance only. Check the original source and consult a clinician for personal concerns.",
        ],
      ].map(([h, t]) => (
        <section className="entry" key={h}>
          <h3 className="flex gap-2">
            <ShieldCheck />
            {h}
          </h3>
          <p>{t}</p>
        </section>
      ))}
    </>
  );
}
export function About() {
  return (
    <>
      <p>
        ArogyaVani helps people explore official health information across
        languages. BharatHealthAI is the research framework behind it.
      </p>
      <div className="entry">
        <h2>Research team</h2>
        <p>
          Divyansh Kumar Singh and Sushil Kumar Mishra, guided by Dr. S. Delsi
          Robinsha.
        </p>
        <a href="https://github.com/Sushil2k4/BharatHealth-AI">
          Source code and methodology ↗
        </a>
      </div>
    </>
  );
}
