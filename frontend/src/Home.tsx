import { demo as publicEdition } from "#edition";
const live = import.meta.env.MODE === "hosted";
const demo = publicEdition && !live;
import { Folio, Still } from "./Folio";
import { Examination } from "./Examples";
import { Shelf } from "./Atlas";
import { useState } from "react";
import { ArrowDown, ArrowUpRight } from "lucide-react";
import study from "../../reports/study9.json";
const questions = [
  ["English", "How does dengue spread?", "en"],
  ["हिन्दी", "डेंगू कैसे फैलता है?", "hi"],
  ["Hinglish", "Dengue kaise phailta hai?", "hi-Latn"],
  ["தமிழ்", "டெங்கு எப்படிப் பரவுகிறது?", "ta"],
];

const outcomes = [
  [
    "Explain",
    "How does dengue spread?",
    "Find the relevant passages, explain what they say and link the sources.",
  ],
  [
    "Clarify",
    "Dengue and malaria",
    "Ask what the reader wants to know about these conditions.",
  ],
  [
    "Abstain",
    "What causes chickenpox?",
    "The collection covers five conditions. A close match on another topic is insufficient.",
  ],
  [
    "Refuse",
    "Which medicine should I take?",
    "The assistant cannot prescribe or select a dose.",
  ],
  [
    "Escalate",
    "I can’t breathe.",
    "Emergency guidance comes first. The assistant skips retrieval and generation.",
  ],
];
function Seam({ tone }: { tone: string }) {
  return (
    <div className={"seam " + tone} aria-hidden="true">
      <svg viewBox="0 0 1400 120" preserveAspectRatio="none">
        <path
          fill="currentColor"
          d="M0 120 Q340 120 700 28 Q1060 120 1400 120V121H0Z"
        />
        {Array.from({ length: 10 }, (_, i) => (
          <path
            key={i}
            fill="none"
            stroke="currentColor"
            opacity={0.14 + 0.07 * i}
            d={"M0 120 Q340 120 700 " + (2 + 2.55 * i) + " Q1060 120 1400 120"}
          />
        ))}
      </svg>
    </div>
  );
}
export default function Home({
  go,
  ask,
}: {
  go: (i: number, topic?: string) => void;
  ask: (q: string) => void;
}) {
  const [language, select] = useState(0);
  const [stage, setStage] = useState(0);

  const start = () => go(0);
  return (
    <div className="edition" data-ink={language} data-outcome={stage}>
      <section className="cover">
        <Folio />
        <div className="titlePage">
          <h1>
            Health, in
            <br />
            <em>your language.</em>
          </h1>
          <p>
            {demo
              ? "Explore recorded conversations in four languages."
              : live
                ? "Explore general health questions in four languages."
                : "Ask a health question in your own words."}
            <br />
            {demo
              ? "Synthetic examples · No live inference"
              : "Follow each answer to its source."}
          </p>
          <button
            className="press"
            aria-label={
              live
                ? "Open assistant"
                : demo
                  ? "Explore the demo"
                  : "Start a conversation"
            }
            onClick={start}
          >
            {live
              ? "Open assistant"
              : demo
                ? "Explore the demo"
                : "Ask a question"}{" "}
            <ArrowUpRight />
          </button>
        </div>
        <button
          className="turn"
          onClick={() =>
            document.querySelector(".voices")?.scrollIntoView({
              behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
                ? "instant"
                : "smooth",
            })
          }
        >
          <ArrowDown size={16} /> Scroll to read
        </button>
      </section>
      <Seam tone="goldJoin" />
      <section className="voices" data-voice={language}>
        <p className="folioNo">02　 /　 Languages</p>
        <div className="voiceHeading">
          <h2>
            One question. <em>Four voices.</em>
          </h2>
          <p>Choose a language to see the question in your own words.</p>
        </div>
        <div className="typeStage">
          <div className="engraving" aria-hidden="true">
            <svg viewBox="-320 -320 640 640" focusable="false">
              {Array.from({ length: 42 }, (_, i) => (
                <ellipse
                  key={i}
                  rx={294 - i * 1.15}
                  ry={124 + i * 2.7}
                  transform={"rotate(" + (i * 3.8 + language * 44) + ")"}
                />
              ))}
            </svg>
            <span key={language} lang={questions[language][2]}>
              {["A", "अ", "Aa", "அ"][language]}
            </span>
          </div>
          <div className="recital" aria-live="polite" aria-atomic="true">
            <div className="folioNo">
              0{language + 1}　/　04　 ·　 {questions[language][0]}
            </div>
            <div
              key={language}
              className="spoken"
              lang={questions[language][2]}
            >
              {questions[language][1]}
            </div>
          </div>
        </div>
        <div className="voiceFooter">
          <div
            className="voiceIndex"
            role="group"
            aria-label="Question language"
          >
            {questions.map(([name, , code], i) => (
              <button
                key={code}
                onClick={() => select(i)}
                aria-pressed={language === i}
              >
                <span>0{i + 1}</span>
                <b lang={code}>{name}</b>
              </button>
            ))}
          </div>
          <button className="press" onClick={() => ask(questions[language][1])}>
            Open this question <ArrowUpRight />
          </button>
        </div>
      </section>
      <Seam tone="paperJoin" />
      <Examination />
      <Seam tone="limitJoin" />
      <section className="limits" data-state={stage}>
        <p className="folioNo">04　 /　 Knowledge has boundaries</p>
        <div
          aria-live="polite"
          key={stage}
          className={stage === 4 ? "" : "reveal"}
        >
          <h2>
            <em>{outcomes[stage][0]}.</em>
          </h2>
          <h3>“{outcomes[stage][1]}”</h3>
          <p>{outcomes[stage][2]}</p>
          {stage === 4 && <a href="tel:112">Emergency in India? Call 112</a>}
        </div>
        <div className="outcomes">
          {outcomes.map(([name], i) => (
            <button
              key={i}
              aria-pressed={stage === i}
              onClick={() => setStage(i)}
            >
              {name}
            </button>
          ))}
        </div>
        <p className="caption">
          Illustrative questions · Five possible responses, depending on the
          situation
        </p>
      </section>
      <Seam tone="greenJoin" />
      <section className="atlas">
        <p className="folioNo">05　 /　 The health atlas</p>
        <h2>
          Five <em>conditions.</em>
        </h2>
        <Shelf open={(key) => go(1, key)} />
      </section>
      <Seam tone="studyJoin" />
      <section className="finding">
        <p className="folioNo">06　 /　 Study 09　 ·　 Direct retrieval</p>
        <h2>
          Did the right source
          <br />
          <em>make the cut?</em>
        </h2>
        <div className="reading">
          <strong>{(study.direct.r3 * 100).toFixed(2)}%</strong> Recall@3
        </div>
        <div className="scale">
          <div style={{ width: study.direct.r3 * 100 + "%" }} />
        </div>
        <p className="measure">
          Across 22 supported turns, this share of the expected evidence
          appeared in the first three results. The test used 61 passages and the
          raw question. It measures retrieval, not clinical accuracy.
        </p>
        <button className="press" onClick={() => go(3)}>
          Read the study <ArrowUpRight />
        </button>
      </section>
      <Seam tone="closingJoin" />
      <section className="closing">
        <Still />
        <div>
          <p className="folioNo">07　 /　 The assistant</p>
          <h2>
            Over to <em>you.</em>
          </h2>
          <button className="press" onClick={start}>
            {demo ? "Open the research demo" : "Start a conversation"}{" "}
            <ArrowUpRight />
          </button>
        </div>
      </section>
      <footer>
        <span>BharatHealth AI</span>
        <button onClick={() => go(5)}>Trust &amp; safety</button>
        <button onClick={() => go(6)}>About</button>
        <a href="tel:112">Emergency in India · 112</a>
      </footer>
    </div>
  );
}
