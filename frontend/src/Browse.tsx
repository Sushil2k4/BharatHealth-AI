import { demo } from "#edition";
const live = import.meta.env.MODE === "hosted";
import { Print, Shelf, keys } from "./Atlas";
import { useEffect, useState } from "react";
import { ArrowRight, Search, ShieldCheck } from "lucide-react";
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
const names = {
  en: Object.values(conditions),
  hinglish: ["Dengue", "Malaria", "TB", "Type 2 diabetes", "Bukhar"],
  hi: ["डेंगू", "मलेरिया", "टीबी", "टाइप 2 मधुमेह", "बुखार"],
  ta: ["டெங்கு", "மலேரியா", "காசநோய்", "வகை 2 நீரிழிவு", "காய்ச்சல்"],
};
const extra = {
  en: [
    "Recovery",
    "Prevention at home",
    "Onset",
    "Mosquito control",
    "TB infection",
    "Testing",
    "Causes",
    "Complications",
    "Ask BharatHealth AI",
  ],
  hi: [
    "ठीक होने के बाद",
    "घर में बचाव",
    "शुरुआत",
    "मच्छर नियंत्रण",
    "टीबी संक्रमण",
    "जाँच",
    "कारण",
    "जटिलताएँ",
    "BharatHealth AI से पूछें",
  ],
  ta: [
    "மீட்பு",
    "வீட்டில் தடுப்பு",
    "ஆரம்பம்",
    "கொசு கட்டுப்பாடு",
    "காசநோய் தொற்று",
    "பரிசோதனை",
    "காரணங்கள்",
    "சிக்கல்கள்",
    "BharatHealth AI இடம் கேளுங்கள்",
  ],
  hinglish: [
    "Recovery",
    "Ghar par bachav",
    "Shuruaat",
    "Machchhar se bachav",
    "TB infection",
    "Jaanch",
    "Wajah",
    "Complications",
    "BharatHealth AI se poochhein",
  ],
};
const more = [
  "recovery",
  "home_prevention",
  "onset",
  "vector_control",
  "tb_infection",
  "testing",
  "causes",
  "complications",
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
  condition,
  changeTopic,
  ask,
  initial,
}: {
  library: boolean;
  condition: string;
  changeTopic: (value: string) => void;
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
      <p className="manifestState" role="status">
        {failed
          ? "Evidence unavailable. Check the local corpus and reload."
          : "Reading source manifest…"}
      </p>
    );
  const { sources, passages } = data;
  const diseases = Object.entries(conditions);
  if (!library) {
    const d = (condition || "dengue") as Disease;
    const part = passages.filter((p) => p.chunk.disease === d);
    const title = names[lang][Object.keys(conditions).indexOf(d)];
    const questions = {
      en: [
        "What are the warning signs of " + title + "?",
        d === "fever"
          ? "What is fever?"
          : "What are the symptoms of " + title + "?",
      ],
      hi: [
        title + " के खतरे के संकेत क्या हैं?",
        title + (d === "fever" ? " क्या है?" : " के लक्षण क्या हैं?"),
      ],
      hinglish: [
        title + " ke warning signs kya hain?",
        title + (d === "fever" ? " kya hai?" : " ke symptoms kya hain?"),
      ],
      ta: [
        title + " எச்சரிக்கை அறிகுறிகள் என்ன?",
        title + (d === "fever" ? " என்றால் என்ன?" : " அறிகுறிகள் என்ன?"),
      ],
    }[lang];
    const priority = [
      "overview",
      "when_to_seek_help",
      ...sections.slice(1),
      ...more,
    ];
    const rank = (value: string) =>
      priority.includes(value) ? priority.indexOf(value) : priority.length;
    const ordered = part.sort(
      (a, b) => rank(a.chunk.section) - rank(b.chunk.section),
    );
    const languageControl = (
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
    );
    if (!condition)
      return (
        <>
          <div className="indexLine">
            <p>
              Select a volume to read the summaries, warning signs and sources.
            </p>
            {languageControl}
          </div>
          <Shelf open={changeTopic} names={names[lang]} />
        </>
      );
    const sectionsHere = Array.from(
      new Set(ordered.map((item) => item.chunk.section)),
    );
    return (
      <>
        <div className="frontispiece" data-volume={d} key={d}>
          <div className="volumeCover">
            <div className="volumeArt">
              <Print index={keys.indexOf(d)} />
            </div>
            <div className="volumeText">
              <button className="rule" onClick={() => changeTopic("")}>
                ← All conditions
              </button>
              <div className="folioNo">
                The health atlas　 /　 Volume 0{keys.indexOf(d) + 1}
              </div>
              <div className="row">
                <h2 lang={lang === "hinglish" ? "hi-Latn" : lang}>{title}</h2>
              </div>
              <div className="volumeTools">
                {languageControl}
                <a href="tel:112">Emergency in India · 112</a>
              </div>
            </div>
            <small>Cover illustration · Artistic interpretation</small>
          </div>
          <div className="volumeReading">
            <aside>
              <div className="folioNo">In this volume</div>{" "}
              <nav aria-label="In this volume">
                {sectionsHere.map((section) => (
                  <button
                    key={section}
                    onClick={() => {
                      const target = document.getElementById(
                        "chapter-" + sectionsHere.indexOf(section),
                      );
                      target?.focus({ preventScroll: true });
                      target?.scrollIntoView({ block: "start" });
                    }}
                  >
                    {headings[lang][sections.indexOf(section)] ??
                      extra[lang][more.indexOf(section)] ??
                      label(section)}{" "}
                    ↘
                  </button>
                ))}
              </nav>
            </aside>
            <div className="chaptersText">
              {d === "fever" && (
                <p>
                  Seasonal flu is one example. A fever alone cannot identify the
                  cause.
                </p>
              )}
              <div
                className="topics"
                data-disease={d}
                lang={lang === "hinglish" ? "hi-Latn" : lang}
              >
                {ordered.map(({ id, chunk: c, summary }, i) => (
                  <section
                    tabIndex={-1}
                    id={
                      ordered.findIndex(
                        (x) => x.chunk.section === c.section,
                      ) === i
                        ? "chapter-" + sectionsHere.indexOf(c.section)
                        : undefined
                    }
                    className={
                      "entry " +
                      c.section +
                      " " +
                      (c.section === "when_to_seek_help" ? "warning" : "")
                    }
                    key={id}
                  >
                    <span className="sectionNo" aria-hidden="true">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <h3>
                      {headings[lang][sections.indexOf(c.section)] ??
                        extra[lang][more.indexOf(c.section)] ??
                        label(c.section)}
                    </h3>
                    {c.source_id === "flu" && (
                      <strong>Seasonal influenza only</strong>
                    )}
                    <p lang={lang === "hinglish" ? "hi-Latn" : lang}>
                      {summary[lang]}
                    </p>
                    <a
                      className="volumeRef"
                      target="_blank"
                      rel="noreferrer"
                      href={c.source_url}
                    >
                      {c.organization} · {c.source_title}{" "}
                      {c.page && " · p. " + c.page} ↗
                    </a>
                  </section>
                ))}
              </div>
            </div>
          </div>
        </div>
        {demo && !live ? (
          <button className="rule" onClick={() => ask(d)}>
            Explore this recorded example ↗
          </button>
        ) : (
          <>
            <h2>{extra[lang][8]}</h2>
            <div className="grid sm:grid-cols-2 gap-3 mt-4">
              {questions.map((prompt) => (
                <button
                  key={prompt}
                  className="prompt"
                  onClick={() => ask(prompt)}
                >
                  {prompt}
                  <ArrowRight />
                </button>
              ))}
            </div>
          </>
        )}
      </>
    );
  }
  const matches = passages.filter(
    ({ chunk: c, summary }) =>
      (!cond || c.disease === cond) &&
      (!org || c.organization === org) &&
      (!sec || c.section === sec) &&
      [
        c.source_title,
        c.text,
        c.organization,
        c.disease,
        label(c.section),
        ...Object.values(summary),
      ]
        .join(" ")
        .toLowerCase()
        .includes(q.toLowerCase().trim()),
  );
  const ids = Array.from(new Set(matches.map((x) => x.chunk.source_id)));
  return (
    <>
      <p>
        {Object.keys(sources).length} documents · {passages.length} indexed
        passages.{" "}
        {demo &&
          "Project summaries are shown here. Follow the publisher links for original wording. "}
        Hashes check source integrity, not clinical accuracy.
      </p>
      <div className="search">
        <Search size={18} />
        <input
          type="search"
          aria-label="Search documents"
          placeholder={
            demo ? "Search titles or summaries" : "Search titles or excerpts"
          }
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
      <button
        className="link ml-3"
        onClick={() => {
          filter("");
          change("");
          section("");
          search("");
        }}
      >
        Clear filters
      </button>
      {!ids.length && (
        <p role="status">
          No passages match these filters. Try a shorter term or clear the
          selection.
        </p>
      )}
      <div className="documents">
        {ids.map((id, i) => {
          const s = sources[id],
            items = matches.filter((p) => p.chunk.source_id === id);
          return (
            <details key={id} className="document">
              <summary>
                <span className="folioNo">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <span>
                  {s.title}
                  <small>
                    {s.revision || "Source date unavailable"} · Retrieved{" "}
                    {s.retrieved}
                  </small>
                  <span className="preview">{items[0].chunk.text}</span>
                  <small>
                    {Array.from(
                      new Set(items.map((x) => label(x.chunk.section))),
                    ).join("  ·  ")}
                  </small>
                </span>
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
      </div>
    </>
  );
}
export function Trust() {
  if (live)
    return (
      <>
        <a className="urgentLink" href="tel:112">
          In India call 112 for emergencies ↗
        </a>
        <p>
          Outside India, use your local emergency number. Do not wait for this
          service.
        </p>
        <section className="entry">
          <h2>General education for adults</h2>
          <p>
            Ask about the five supported topics. Do not enter symptoms about
            yourself or anyone else, names, contact details, medical records or
            identifying information. This prototype cannot assess an individual,
            diagnose or prescribe. Rules can miss emergencies and misunderstand
            language.
          </p>
        </section>
        <section className="entry">
          <h2>What leaves the tab</h2>
          <p>
            When you send a supported question, Vercel receives ordered word
            codes from a limited vocabulary, language and topic references.
            These codes can reveal your wording and interests. They are not
            anonymous. The host may process IP addresses and request metadata.
            No personal accounts, analytics, stored conversations or external
            generation. Reload or start a new conversation to clear the view.
            Exported files and clipboard copies remain yours to protect.
          </p>
        </section>
        <section className="entry">
          <h2>How retrieval works</h2>
          <p>
            The hosted engine resolves topics and ranks public summaries against
            precomputed E5 section vectors. It can decline unfamiliar wording.
            Model experiments and historical results describe the private
            research application. The source index links to original documents.
            Independent clinical and language validation is pending.
          </p>
        </section>
      </>
    );
  if (demo)
    return (
      <>
        <a className="urgentLink" href="tel:112">
          Emergency in India? Call 112 ↗
        </a>
        <section className="entry">
          <h2>Recorded examples only.</h2>
          <p>
            This demonstration cannot assess symptoms or give personal advice.
            Emergency examples illustrate a rule in the local application. Call
            links open the real number only when selected.
          </p>
        </section>
        <section className="entry">
          <h2>What stays in the browser</h2>
          <p>
            The examples are synthetic. No chat input, inference, advertising or
            analytics. Source filtering happens on this device. Vercel serves
            the files and may process network metadata such as IP addresses.
            External publishers have their own privacy practices.
          </p>
        </section>
        <section className="entry">
          <h2>Evidence and limits</h2>
          <p>
            References identify the original publications. Summaries are written
            for BharatHealth AI. Independent clinical and multilingual
            validation is pending. Sources do not endorse this research
            prototype. Gemini is restricted to eligible developer examples in
            the local application.
          </p>
        </section>
      </>
    );

  return (
    <>
      <p>
        <a className="urgentLink" href="tel:112">
          Emergency in India? Call 112 ↗
        </a>{" "}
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
          "We match your question with selected English WHO, CDC and Indian government passages. Localized summaries are project-authored and await clinical and language review. We withhold answers when evidence is missing.",
        ],
        [
          "What stays private",
          "All turns stay in this tab until reload or reset. Export saves a local file containing every message. Keep that file private. New conversation clears them. Only topic labels, language, depth, citation IDs and an emergency flag can accompany your next question. No conversation database. Avoid identifying details. Only eligible adult developer research questions can use Gemini or Groq with consent. They send a public topic, language and selected facts. Providers may retain and review data. Free text stays with this app server.",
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
export function About({ go }: { go: (i: number) => void }) {
  return (
    <>
      <section className="colophon">
        <div className="scriptsArt" aria-hidden="true">
          <Print index={1} />
          <span>Health</span>
          <span lang="hi">स्वास्थ्य</span>
          <span lang="ta">நலம்</span>
        </div>
        <div className="letter">
          <p className="folioNo">01　 /　 Why language matters</p>
          <h2>
            The source may be in English. <em>The question can be in Tamil.</em>
          </h2>
          <p>
            BharatHealth AI helps readers explore five health topics in English,
            Hindi, Hinglish and Tamil. A question in everyday language can lead
            back to an official publication.
          </p>
          <button className="rule" onClick={() => go(0)}>
            {demo && !live ? "Explore recorded examples ↗" : "Ask a question ↗"}
          </button>
        </div>
      </section>
      <section className="aboutNotes">
        <div>
          <p className="folioNo">02　 /　 Evidence</p>
          <h2>{demo ? "Follow the source." : "Read the passage."}</h2>
          <p>
            Open a numbered citation to compare an explanation with its English
            source. The project’s local summaries still need independent
            language and clinical review.
          </p>
          <button className="rule" onClick={() => go(2)}>
            Source index ↗
          </button>
        </div>
        <div>
          <p className="folioNo">03　 /　 Research</p>
          <h2>Study the misses.</h2>
          <p>
            Experiments compare direct search, translation and different ways of
            dividing documents. The public evaluation includes questions the
            system missed.
          </p>
          <button className="rule" onClick={() => go(3)}>
            Explore the studies ↗
          </button>
        </div>
        <div>
          <p className="folioNo">04　 /　 Responsibility</p>
          <h2>Know the limits.</h2>
          <p>
            This is an educational research tool. It cannot diagnose or
            prescribe.{" "}
            {demo
              ? live
                ? "Ask general questions only. No personal health details."
                : "This demonstration uses predefined synthetic scenarios. It cannot evaluate a visitor’s symptoms."
              : "Conversations stay in this tab until reset or reload. Keep personal identifiers out of your questions."}
          </p>
          <button className="rule" onClick={() => go(5)}>
            Privacy and safety ↗
          </button>
        </div>
      </section>
      {demo ? (
        <section className="lastLeaf">
          <div>
            <p className="folioNo">05　 /　 BharatHealth AI</p>
            <h2>
              Built around evidence.
              <br />
              <em>Designed for understanding.</em>
            </h2>
            <p>
              Explore how multilingual retrieval, public health sources and
              deterministic safety rules shape an answer. Every example links
              back to the research behind it.
            </p>
            <nav aria-label="Explore BharatHealth AI">
              <button className="rule" onClick={() => go(0)}>
                {live ? "Assistant ↗" : "Assistant demo ↗"}
              </button>
              <button className="rule" onClick={() => go(3)}>
                Research ↗
              </button>
              <button className="rule" onClick={() => go(4)}>
                Architecture ↗
              </button>
              <a
                className="rule"
                href="https://github.com/Sushil2k4/BharatHealth-AI"
                rel="noreferrer"
                target="_blank"
              >
                GitHub ↗
              </a>
            </nav>
            <small>
              Educational research prototype. Independent clinical and language
              validation is pending. Source publishers do not endorse this work.{" "}
              <a href="/notices.txt">Third-party notices ↗</a>
            </small>
          </div>
          <Print index={4} />
        </section>
      ) : (
        <div className="entry">
          <h2>Research team</h2>
          <p>
            Sources include WHO, Indian public health and CDC materials. Their
            inclusion does not imply endorsement.{" "}
            <a href="https://github.com/Sushil2k4/BharatHealth-AI/blob/main/docs/RESEARCH_CONSOLIDATION.md">
              Research methods and limitations ↗
            </a>
          </p>
          <p>
            Divyansh Kumar Singh and Sushil Kumar Mishra, guided by Dr. S. Delsi
            Robinsha.
          </p>
          <a href="https://github.com/Sushil2k4/BharatHealth-AI">
            Source code ↗
          </a>
        </div>
      )}
    </>
  );
}
