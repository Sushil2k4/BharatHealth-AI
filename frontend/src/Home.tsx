import "./chapters.css";
import { World, worldKeys } from "./World";
import SourcePaths from "./SourcePaths";
import { useState } from "react";
import {
  ArrowDown,
  ArrowUpRight,
  ArrowRight,
  BookOpen,
  ShieldCheck,
} from "lucide-react";
import Portrait from "./Portrait";
const questions = [
  ["English", "How does dengue spread?", "en"],
  ["हिन्दी", "डेंगू कैसे फैलता है?", "hi"],
  ["Hinglish", "Dengue kaise phailta hai?", "hi-Latn"],
  ["தமிழ்", "டெங்கு எப்படிப் பரவுகிறது?", "ta"],
];
export const topics = [
  "Dengue",
  "Malaria",
  "Tuberculosis",
  "Type 2 diabetes",
  "Acute viral fever",
];
export default function Home({
  go,
  ask,
}: {
  go: (i: number, topic?: string) => void;
  ask: (q: string) => void;
}) {
  const [language, select] = useState(0);
  const [stage, setStage] = useState(0);
  const steps = [
    [
      "Check safety",
      "The original question is checked for urgent language before retrieval or external composition. Emergency guidance works even while the model loads.",
    ],
    [
      "Find evidence",
      "The assistant identifies the topic and checks English passages from public health sources against the requested section. If support is missing, it can ask for clarification or decline.",
    ],
    [
      "Read the source",
      "Follow each numbered citation to inspect the passage behind a statement. A source match alone cannot establish clinical accuracy.",
    ],
  ];
  return (
    <div className="landing">
      <section className="opening">
        <Portrait />
        <div className="copy10">
          <div className="kicker">
            <i />
            Multilingual health education
          </div>
          <h1>
            Health knowledge,
            <br />
            <em>in your language.</em>
          </h1>
          <p>
            Ask about health in English, Hindi, Hinglish or Tamil. Explore clear
            explanations and the public health sources behind them.
          </p>
          <div className="actions">
            <button className="start" onClick={() => go(0)}>
              Start a conversation <ArrowUpRight size={19} />
            </button>
            <button onClick={() => go(3)}>
              Explore research <ArrowRight size={17} />
            </button>
          </div>
        </div>
        <div className="bottom10">
          <a
            href="#languages"
            onClick={(e) => {
              e.preventDefault();
              document.querySelector("#languages")?.scrollIntoView({
                behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
                  ? "instant"
                  : "smooth",
              });
            }}
          >
            <ArrowDown size={16} /> Scroll to explore
          </a>
          <span>01 — 07</span>
        </div>
      </section>
      <section id="languages" className="chapter voices">
        <div className="echo" aria-hidden="true">
          {questions.map(([l, q, lang], i) => (
            <div key={l} className={language === i ? "heard" : ""} lang={lang}>
              {q}
            </div>
          ))}
        </div>
        <div className="kicker">02　/　Language</div>
        <h2>
          One question.
          <br />
          Four ways to ask.
        </h2>
        <p>
          A health leaflet can be hard to use when it’s written in an unfamiliar
          language. Choose the words you use at home and explore the original
          English source alongside the answer.
        </p>
        <div className="tabs">
          {questions.map(([l], i) => (
            <button
              key={l}
              aria-pressed={language === i}
              onClick={() => select(i)}
            >
              {l}
            </button>
          ))}
        </div>
        <button
          className="question10"
          onClick={() => ask(questions[language][1])}
        >
          <span key={language} lang={questions[language][2]}>
            {questions[language][1]}
          </span>
          <ArrowUpRight />
        </button>
      </section>
      <section className="chapter atlas">
        <div className="kicker">03　/　Evidence</div>
        <h2>
          Follow a question <em>to its sources.</em>
        </h2>
        <p>
          Choose a condition to see which documents cover it. Each link opens
          the original publication.
        </p>
        <SourcePaths names={topics} />
      </section>
      <section className="chapter split10 boundary">
        <div>
          <div className="kicker">04　/　Safety</div>
          <h2>
            What the assistant
            <br /> <em>can and can’t do.</em>
          </h2>
          <p>
            It can explain a topic. It can’t diagnose a condition or prescribe
            medicine.
          </p>
          <button className="link" onClick={() => go(2)}>
            <BookOpen size={17} /> Open evidence library
          </button>
        </div>
        <div>
          {steps.map(([name, description], i) => (
            <div key={name} className="entry">
              <button
                aria-expanded={i === stage}
                onClick={() => setStage(stage === i ? -1 : i)}
              >
                0{i + 1}　{name}
                <span>{i === stage ? "−" : "+"}</span>
              </button>
              {i === stage && <p>{description}</p>}
            </div>
          ))}
          <button className="link" onClick={() => go(5)}>
            <ShieldCheck size={17} /> Trust & safety
          </button>
        </div>
      </section>
      <section className="chapter">
        <div className="kicker">05　/　Knowledge</div>
        <h2>Explore by condition.</h2>
        {topics.map((name, i) => (
          <button
            className="condition10"
            key={name}
            onClick={() => go(1, worldKeys[i])}
          >
            <World index={i} />
            <small>0{i + 1}</small>
            {name}
            <ArrowUpRight />
          </button>
        ))}
      </section>
      <section className="chapter split10 studyIntro">
        <div>
          <div className="kicker">06　/　Research</div>
          <h2>Behind the answers.</h2>
          <button className="link" onClick={() => go(3)}>
            Visit the research lab <ArrowRight />
          </button>
        </div>
        <p>
          In the Phase 9 synthetic challenge, answers cited all required
          evidence sections on 22 of 22 supported turns. Independent clinical
          and language review is pending.
        </p>
      </section>
      <footer className="chapter closing">
        <div className="kicker">07　/　Assistant</div>
        <h2>
          Ask in <em>your own words.</em>
        </h2>
        <button className="start" onClick={() => go(0)}>
          Start a conversation <ArrowUpRight />
        </button>
        <div className="actions">
          <strong>BharatHealth AI</strong>
          {["About", "Privacy & limitations", "Sources", "Research"].map(
            (l, i) => (
              <button key={l} onClick={() => go([6, 5, 2, 3][i])}>
                {l}
              </button>
            ),
          )}
          <a href="https://github.com/Sushil2k4/BharatHealth-AI">GitHub ↗</a>
          <a href="tel:112">Emergency in India · 112</a>
        </div>
      </footer>
    </div>
  );
}
