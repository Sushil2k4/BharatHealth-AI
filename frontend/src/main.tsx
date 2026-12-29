import { demo as publicEdition, scenarios } from "#edition";
const live = import.meta.env.MODE === "hosted";
const demo = publicEdition && !live;
import React, { useState, useEffect, useRef, lazy, Suspense } from "react";
import { createRoot } from "react-dom/client";
import {
  Download,
  BookOpen,
  ShieldCheck,
  Plus,
  Sun,
  Moon,
  Languages,
  Menu,
  X,
  MessageCircle,
  Compass,
  ChartNoAxesCombined,
  Info,
  ChevronDown,
  LockKeyhole,
  Waypoints,
  ArrowUp,
  MoveUpRight,
  LoaderCircle,
  Square,
  Copy,
  Check,
  RotateCcw,
  ArrowRight,
  Shield,
} from "lucide-react";
import * as Dialog from "@radix-ui/react-dialog";

import {
  api,
  topic,
  memory,
  followUp,
  modes,
  languages,
  label,
  type Answer,
  downloadTranscript,
  unresolved,
  type Turn,
  type Lang,
} from "./api";
import { Browse, Trust, About } from "./Browse";
import Home from "./Home";
import "@fontsource-variable/newsreader/standard.css";
import "@fontsource-variable/newsreader/standard-italic.css";
import Overture from "./Overture";
import "./overture.css";
import "@fontsource-variable/dm-sans";
import "@fontsource/noto-sans-devanagari/devanagari-400.css";
import "@fontsource/noto-sans-tamil/tamil-400.css";
import "./style.css";
import "./edition.css";
import "./reading.css";
import "./publication.css";
import "./desk.css";
import "./library.css";
import "./sequence.css";
import "./volumes.css";
import "./choreography.css";
import "./reading-room.css";
import "./margins.css";
import "./contents.css";
import { readingLabels } from "./references";
import { Citation } from "./Citation";
import { Print } from "./Atlas";
const Lab = lazy(() => import("./Lab"));
const titles: Record<string, string> = {
  compare: "Dengue or malaria?",
  diabetes: "Type 2 diabetes",
  dengue: "Dengue in four languages",
  malaria: "How malaria spreads",
  tb: "Tuberculosis in detail",
  fever: "Acute viral fever",
  scope: "Outside the collection",
  clarify: "When a question is unclear",
  refusal: "A request for medication",
  emergency: "Simulated emergency",
};
const pages = [
  "Health assistant",
  "Explore conditions",
  "Evidence library",
  "Research lab",
  "How it works",
  "Trust & safety",
  "About",
  "Home",
];
const icons = [
  MessageCircle,
  Compass,
  BookOpen,
  ChartNoAxesCombined,
  Waypoints,
  ShieldCheck,
  Info,
  Compass,
];
const examples = [
  ["What are the early symptoms of dengue?", "English"],
  ["Malaria se kaise bach sakte hain?", "Hinglish"],
  ["टीबी के सामान्य लक्षण क्या हैं?", "हिन्दी"],
  ["நீரிழிவு நோயின் அறிகுறிகள் என்ன?", "தமிழ்"],
];

import { AnswerBody } from "./Education";
import { Emergency } from "./Emergency";
function Contents({ turns }: { turns: Turn[] }) {
  const language = turns.at(-1)?.r?.language ?? "en";
  const labels = readingLabels[language];
  const questions = React.useMemo(() => turns.map((t) => t.q), [turns]);
  const [current, mark] = useState(0);
  const destination = useRef<number | null>(null);
  function jump(i: number) {
    const article =
      document.querySelectorAll<HTMLElement>(".thread article")[i];
    article?.focus({ preventScroll: true });
    article?.scrollIntoView({ block: "start" });
    mark(i);
  }
  useEffect(() => {
    const articles = document.querySelectorAll<HTMLElement>(".thread article");
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries)
          if (entry.isIntersecting)
            mark(Number((entry.target as HTMLElement).dataset.turn));
      },
      { rootMargin: "-20% 0px -55% 0px" },
    );
    articles.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, [questions.length]);
  return (
    <nav
      lang={language === "hinglish" ? "hi-Latn" : language}
      className="readingIndex"
      aria-label="Conversation navigation"
    >
      <Dialog.Root>
        <Dialog.Trigger>
          {labels.contents} · {current + 1} / {questions.length}
        </Dialog.Trigger>
        <Dialog.Portal>
          <Dialog.Overlay className="veil10" />
          <Dialog.Content
            className="source10 turnList"
            onCloseAutoFocus={(e) => {
              if (destination.current !== null) {
                e.preventDefault();
                jump(destination.current);
                destination.current = null;
              }
            }}
          >
            <Dialog.Close className="icon" aria-label="Close contents">
              <X />
            </Dialog.Close>
            <Dialog.Title>Conversation</Dialog.Title>
            <Dialog.Description>
              Choose a question to return to it.
            </Dialog.Description>
            {questions.map((q, i) => (
              <Dialog.Close
                key={i}
                aria-current={i === current ? "step" : undefined}
                onClick={() => (destination.current = i)}
              >
                <b>{String(i + 1).padStart(2, "0")}</b>
                <span>{q}</span>
              </Dialog.Close>
            ))}
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
      <button onClick={() => jump(questions.length - 1)}>
        {labels.latest} ↓
      </button>
    </nav>
  );
}
const Reply = React.memo(function Reply({ r }: { r: Answer }) {
  const [copied, set] = useState("");
  if (r.action === "escalate") return <Emergency r={r} />;
  const labels = readingLabels[r.language];
  const locale = r.language === "hinglish" ? "hi-Latn" : r.language;
  const sources = r.citations;
  const hasBody = sources.length > 1 || !r.warning;
  return (
    <div className="reply" data-action={r.action}>
      <div className="flex gap-2 items-center mb-3">
        <img width="25" src="/mark.svg" alt="" />
        <strong>BharatHealth AI{demo ? " · Replay" : ""}</strong>
        <small>
          ·{" "}
          {r.reason === "OUT_OF_SCOPE"
            ? "Outside current coverage"
            : r.reason === "RATE_LIMIT"
              ? "Limit reached · try again in a minute"
              : r.action === "clarify"
                ? "Conversation"
                : r.action === "refuse"
                  ? "Safety boundary"
                  : r.action === "abstain"
                    ? "Limited evidence"
                    : live && r.mode === "local"
                      ? "Live evidence search"
                      : modes[r.mode]}
        </small>
      </div>
      <AnswerBody r={r} />
      {!!sources.length && r.reason !== "ANSWER_SOURCES" && (
        <div
          className="references"
          role="group"
          lang={locale}
          aria-label={labels.evidence}
        >
          <strong>
            {labels.evidence} · {sources.length}
            {r.language === "en" &&
              (sources.length === 1 ? " reference" : " references")}
          </strong>
          {sources.map((c, i) => (
            <Citation key={c.id} r={r} n={i + 1} />
          ))}
        </div>
      )}
      <div className="flex gap-2 items-start mt-3">
        <button
          className="icon"
          aria-label="Copy response"
          title="Copy response"
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(
                [
                  hasBody ? r.text : "",
                  r.heading && r.warning ? r.heading : "",
                  r.warning,
                  ...sources.map(
                    (x, i) =>
                      "[" + (i + 1) + "] " + x.chunk.source_url + " · " + x.id,
                  ),
                ]
                  .filter(Boolean)
                  .join("\n"),
              );
              set("Copied");
            } catch {
              set("Copy unavailable");
            }
            setTimeout(() => set(""), 2200);
          }}
        >
          {copied === "Copied" ? <Check /> : <Copy />}
        </button>
        {copied && <small role="status">{copied}</small>}
        <details className="trace">
          <summary lang={locale}>{labels.trace}</summary>
          <div className="trace10">
            <span>{demo ? "Recorded response" : "Response"}</span>
            <b>{r.mode}</b>
            <span>Sources</span>
            <b>{sources.length}</b>
            <span>Context</span>
            <b>{r.trace.context_used ? "Used" : "None"}</b>
          </div>
          <small>
            {r.trace.queries && r.trace.queries + " section searches · "}
            {r.trace.eligibility &&
              label(r.trace.eligibility) + " · "}Detected {r.trace.detected} ·{" "}
            {label(r.reason.toLowerCase())}{" "}
            {r.trace.retrieval_route && " · " + label(r.trace.retrieval_route)}
            {r.trace.translation &&
              " · IndicTrans2 " +
                r.trace.translation +
                " " +
                (r.trace.translation_ms ?? 0).toFixed(0) +
                " ms"}
            {r.trace.reformulated && " · Wording normalized"}
            {r.trace.context_used && " · Previous topic used"}{" "}
            {r.trace.total_ms !== undefined &&
              " · " + r.trace.total_ms.toFixed(0) + " ms"}
          </small>
          {r.trace.top3 && (
            <>
              <p>
                {live &&
                  "Precomputed E5 section queries · Live cosine ranking. "}
                Relevance threshold {r.trace.threshold} · Scores are unrelated
                to medical certainty.
              </p>
              {r.trace.top3.map(([id, v]) => (
                <p key={id}>
                  {id} · {v.toFixed(3)}
                </p>
              ))}
              <small>
                {live
                  ? "Embedding offline"
                  : "Embedding " +
                    (r.trace.embedding_ms?.toFixed(1) ?? "—") +
                    " ms"}{" "}
                · Search {r.trace.search_ms?.toFixed(1)} ms · Generation{" "}
                {r.trace.generation_ms?.toFixed(1) ?? "—"} ms
              </small>
            </>
          )}
        </details>
      </div>
    </div>
  );
});

import { paths, current, missing } from "./navigation";
const firstVisit =
  current().index === 7 && !missing(location.hash) && !history.state?.visited;
history.replaceState({ visited: true }, "");
function PendingResponse() {
  const [loadingModel, setLoadingModel] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    let timer = window.setTimeout(check, 1500);
    async function check() {
      try {
        const health = await api<{ retrieval?: string }>("health", {
          signal: controller.signal,
        });
        if (controller.signal.aborted) return;
        setLoadingModel(health.retrieval === "loading");
        if (health.retrieval === "ready") return;
      } catch {
        if (controller.signal.aborted) return;
        setLoadingModel(false);
      }
      timer = window.setTimeout(check, 4000);
    }
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, []);
  return (
    <div className="pending10">
      <div role="status" className="flex gap-2">
        <LoaderCircle aria-hidden className="animate-spin" />
        {live
          ? "Connecting to the research engine…"
          : loadingModel
            ? "Loading the local evidence model. The first answer may take longer."
            : "Waiting for a response…"}
      </div>
      <a href="tel:112">Emergency in India? Call 112 now</a>
    </div>
  );
}

function App() {
  const [{ index: page, condition }, go] = useState(() => current()),
    [open, toggle] = useState(false),
    [dark, theme] = useState(false);
  const [intro, allowIntro] = useState(firstVisit);
  useEffect(() => {
    if (page !== 7) allowIntro(false);
  }, [page]);
  const [lang, choose] = useState<keyof typeof languages>("auto");
  const [exported, notifyExport] = useState(false);
  useEffect(() => {
    if (!exported) return;
    const id = setTimeout(() => notifyExport(false), 2400);
    return () => clearTimeout(id);
  }, [exported]);
  const [turns, update] = useState<Turn[]>([]),
    [text, write] = useState(""),
    [loading, busy] = useState(false),
    [provider, enable] = useState<string | null>(null),
    [external, consent] = useState(false);
  const controller = useRef<AbortController | null>(null),
    field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
    if (publicEdition) return;
    api<{ provider: string | null; developer: boolean }>("health")
      .then((d) => {
        enable(d.developer ? d.provider : null);
      })
      .catch(() => {});
  }, []);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);
  useEffect(() => {
    const route = () => {
      history.replaceState({ visited: true }, "");
      go(current());
      toggle(false);
    };
    window.addEventListener("hashchange", route);
    return () => window.removeEventListener("hashchange", route);
  }, []);
  useEffect(() => {
    if (location.hash && document.activeElement?.tagName !== "TEXTAREA")
      document.getElementById("mainContent")?.focus({ preventScroll: true });
    document.title = pages[page] + " · BharatHealth AI";
    window.scrollTo(0, 0);
  }, [page, condition]);
  function navigate(i: number, d = "") {
    toggle(false);
    const hash = "#" + paths[i] + (d ? "/" + d : "");
    if (location.hash !== hash) history.pushState({ visited: true }, "", hash);
    go(current());
    window.scrollTo(0, 0);
  }
  function reset() {
    controller.current?.abort();
    controller.current = null;
    update([]);
    choose("auto");
    write("");
    busy(false);

    navigate(0);
    requestAnimationFrame(() => field.current?.focus());
  }
  function fill(q: string) {
    if (demo) {
      if (Object.hasOwn(scenarios, q)) return replay(q);
      const index = scenarios.dengue.findIndex((t) => t.q === q);
      if (index >= 0) return replay("dengue", index + 1);
      return reset();
    }
    navigate(0);

    write(q);
    requestAnimationFrame(() => {
      field.current?.focus();
      field.current?.scrollIntoView({ block: "center" });
    });
  }
  async function send(q: string, retry = false) {
    if (!q.trim() || loading || controller.current) return;
    const before = retry ? turns.slice(0, -1) : turns;
    const next = (t: Turn) => update([...before, t]);
    const c = new AbortController();
    controller.current = c;
    write("");
    busy(true);

    next({ q });
    const timer = setTimeout(() => c.abort("timeout"), live ? 25000 : 120000);
    const scroll = () =>
      requestAnimationFrame(() =>
        window.scrollTo(0, document.body.scrollHeight),
      );
    if (
      window.scrollY + innerHeight >= document.body.scrollHeight - 120 ||
      !before.length
    )
      scroll();
    try {
      const r = await api<Answer>("chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: q,
          language: lang === "auto" ? null : lang,
          previous: topic(before),
          memory: memory(before),
          external,
        }),
        signal: c.signal,
      });
      if (controller.current !== c) return;
      const near =
        window.innerHeight + window.scrollY >= document.body.scrollHeight - 100;
      next({ q, r });
      if (r.action === "escalate") toggle(false);
      if (near || r.action === "escalate")
        requestAnimationFrame(() =>
          Array.from(
            document.querySelectorAll(
              r.action === "escalate" ? ".emergency" : ".bubble",
            ),
          )
            .at(-1)
            ?.scrollIntoView({ block: "start" }),
        );
    } catch (error) {
      if (controller.current === c)
        next({
          q,
          error:
            live && error instanceof Error && error.message === "RATE_LIMIT"
              ? "Request limit reached. Please wait a minute before retrying."
              : c.signal.aborted && c.signal.reason !== "timeout"
                ? "Request stopped."
                : "Connection failed. Please retry. For emergencies call 112 in India or your local emergency number.",
        });
    } finally {
      clearTimeout(timer);
      if (controller.current === c) {
        busy(false);
        if (document.activeElement === document.body)
          field.current?.focus({ preventScroll: true });
        controller.current = null;
      }
    }
  }
  const [scene, setScene] = useState("compare");
  function replay(key: string, count = 1) {
    const sequence = scenarios[key];
    if (!sequence) return;
    setScene(key);
    update(sequence.slice(0, count));
    navigate(0);
    requestAnimationFrame(() => {
      const article = document.querySelector<HTMLElement>(
        ".thread article:last-of-type",
      );
      article?.focus({ preventScroll: true });
      article?.scrollIntoView({ block: "start" });
    });
  }
  const nextTurn = scenarios[scene]?.[turns.length];
  const nav = (
    <>
      <div className="brand">
        <img src="/mark.svg" width="36" alt="" />
        BharatHealth AI
      </div>
      <button className="primary" onClick={reset}>
        <Plus /> {demo ? "All examples" : "New conversation"}
      </button>
      <nav>
        {pages.map((s, i) => {
          const Icon = icons[i];
          return (
            <React.Fragment key={s}>
              {(i === 0 || i === 3) && (
                <small>{i === 0 ? "Workspace" : "Discover"}</small>
              )}
              <button
                onClick={() => navigate(i)}
                aria-current={page === i ? "page" : undefined}
              >
                <span aria-hidden="true" className="menuIndex">
                  {String(i + 1).padStart(2, "0")}
                </span>{" "}
                {s} <Icon />
              </button>
            </React.Fragment>
          );
        })}
      </nav>
      <div className="foot">
        <LockKeyhole size={17} />
        <div>
          <strong>{demo ? "Synthetic examples" : "Private by default"}</strong>
          <p>{demo ? "No live inference." : "History clears on reload."}</p>
        </div>
      </div>
      <small>
        <b>Health education</b>
      </small>
    </>
  );
  const urgent = demo ? undefined : unresolved(turns);
  const welcome = turns.length === 0;
  React.useLayoutEffect(() => {
    const el = field.current;
    if (el) {
      el.style.height = "auto";
      el.style.height =
        Math.min(el.scrollHeight + 3, Math.min(innerHeight * 0.24, 160)) + "px";
    }
  }, [text, page]);
  const composer = demo ? null : (
    <form
      className="composer"
      onSubmit={(e) => {
        e.preventDefault();
        send(text.trim());
      }}
    >
      <textarea
        ref={field}
        maxLength={600}
        aria-label="Ask BharatHealth AI"
        placeholder={
          live
            ? "Ask a general question · No personal details"
            : "Ask a health question…"
        }
        value={text}
        onChange={(e) => {
          write(e.target.value);
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.nativeEvent.isComposing && !e.shiftKey) {
            e.preventDefault();
            send(text.trim());
          }
        }}
      />
      <div className="flex items-center gap-3">
        <label className="select">
          <Languages />
          <select
            aria-label="Response language"
            value={lang}
            onChange={(e) => choose(e.target.value as typeof lang)}
          >
            {Object.entries(languages).map(([v, l]) => (
              <option value={v} key={v}>
                {l}
              </option>
            ))}
          </select>
          <ChevronDown size={15} />
        </label>
        <span className="grow" />
        <small className="keyboard10">Shift + Enter for a new line</small>
        {text.length > 450 && <small>{text.length}/600</small>}
        {loading ? (
          <button
            className="submit"
            type="button"
            aria-label="Stop waiting"
            onClick={() => controller.current?.abort()}
          >
            <Square size={16} />
          </button>
        ) : (
          <button
            className="submit"
            disabled={!text.trim()}
            aria-label="Send question"
          >
            <ArrowUp size={23} />
          </button>
        )}
      </div>
    </form>
  );
  return (
    <>
      <a
        className="skip10"
        href="#mainContent"
        onClick={(e) => {
          e.preventDefault();
          document.getElementById("mainContent")?.focus();
        }}
      >
        Skip to content
      </a>
      {intro && page === 7 && !urgent && <Overture />}
      <main data-page={page}>
        <header>
          <Dialog.Root open={open} onOpenChange={toggle}>
            <Dialog.Trigger aria-label="Navigation" className="hamburger icon">
              <Menu />
            </Dialog.Trigger>
            <Dialog.Portal>
              <Dialog.Overlay className="veil" />
              <Dialog.Content
                aria-describedby={undefined}
                className="rail drawer"
              >
                <Dialog.Title className="sr-only">Navigation</Dialog.Title>
                <Dialog.Close
                  className="close icon"
                  aria-label="Close navigation"
                >
                  <X />
                </Dialog.Close>
                {nav}
              </Dialog.Content>
            </Dialog.Portal>
          </Dialog.Root>
          <button
            aria-label="BharatHealth AI home"
            className="brand10"
            onClick={() => navigate(7)}
          >
            <img src="/mark.svg" alt="" width="38" />
            BharatHealth <b>AI</b>
          </button>
          <div className="bar10" role="navigation" aria-label="Primary">
            {[7, 1, 2, 3, 4, 6].map((i, j) => (
              <button
                key={i}
                aria-label={
                  i === 1 ? "Knowledge — Explore conditions" : pages[i]
                }
                aria-current={page === i ? "page" : undefined}
                onClick={() => navigate(i)}
              >
                {
                  [
                    "Home",
                    "Knowledge",
                    "Evidence",
                    "Research",
                    "How it works",
                    "About",
                  ][j]
                }
              </button>
            ))}
          </div>
          <div className="grow" />
          {!demo && !welcome && (
            <button
              className="icon"
              title="Export conversation locally. The file includes all messages."
              aria-label="Export conversation"
              disabled={loading}
              onClick={() => {
                downloadTranscript(turns);
                notifyExport(true);
              }}
            >
              {exported ? <Check /> : <Download />}
              <span
                className={exported ? "exportNote" : "sr-only"}
                role="status"
              >
                {exported ? "Download requested · Keep your file private" : ""}
              </span>
            </button>
          )}
          {!welcome && (
            <button
              className="icon"
              title="New conversation"
              aria-label="New conversation"
              onClick={reset}
            >
              <Plus />
            </button>
          )}
          <button
            title="Trust & safety"
            className="trust"
            onClick={() => navigate(5)}
          >
            <ShieldCheck size={17} />
            Trust & safety
          </button>
          <button
            className="icon"
            onClick={() => theme(!dark)}
            aria-label={dark ? "Light mode" : "Dark mode"}
          >
            {dark ? <Sun /> : <Moon />}
          </button>
          {page !== 0 && (
            <button
              className="start small10"
              aria-label="Health assistant"
              onClick={() => navigate(0)}
            >
              {live ? "Assistant" : demo ? "Demo" : "Ask AI"}{" "}
              <ArrowUp size={16} />
            </button>
          )}
        </header>
        {urgent && page !== 0 && (
          <a className="urgent10" role="alert" href="tel:112">
            {urgent.text}
          </a>
        )}
        <div
          key={page}
          id="mainContent"
          tabIndex={-1}
          className={
            !urgent && page !== 0 && page !== 7 ? "pageTurn" : undefined
          }
        >
          {missing(location.hash) ? (
            <section className="lostEdition">
              <div>
                <p className="folioNo">404　/　 Page unavailable</p>
                <h1>
                  This page is <em>missing.</em>
                </h1>
                <p>
                  Open a volume in the health atlas or return to your
                  conversation.
                </p>
                <button className="press" onClick={() => navigate(1)}>
                  Browse the atlas <ArrowRight />
                </button>
                <button className="rule" onClick={() => navigate(0)}>
                  Health assistant ↗
                </button>
                <a href="tel:112" className="urgentLink">
                  Emergency in India · Call 112
                </a>
              </div>
              <Print index={1} />
            </section>
          ) : page === 7 ? (
            <Home go={navigate} ask={fill} />
          ) : page === 0 ? (
            <>
              {demo && welcome ? (
                <section className="desk exampleDesk">
                  <div className="invitation">
                    <p className="folioNo">01　/　 Interactive research demo</p>
                    <h1>
                      Follow a <em>question.</em>
                    </h1>
                    <p>
                      Choose a synthetic conversation recorded with BharatHealth
                      AI. Explore each answer, source and research trace. No
                      live inference or personal health input.
                    </p>
                  </div>
                  <div className="prompts">
                    <p className="folioNo">Guided readings　/　01–03</p>
                    {["compare", "diabetes", "dengue"].map((key, i) => (
                      <button
                        className="prompt"
                        key={key}
                        data-scene={key}
                        onClick={() => replay(key)}
                      >
                        <Print index={[1, 3, 0][i]} />
                        <span>
                          {titles[key]}
                          <small>
                            {
                              [
                                "Comparison · Prevention table · Sources",
                                "Hindi · Simplification · Tamil · English",
                                "English · Hindi · Hinglish · Tamil",
                              ][i]
                            }
                          </small>
                        </span>
                        <MoveUpRight size={17} />
                      </button>
                    ))}
                  </div>
                  <div className="shortReadings">
                    <p className="folioNo">
                      Short examples　/　Conditions and safety
                    </p>
                    <div>
                      {Object.keys(titles)
                        .slice(3)
                        .map((key) => (
                          <button
                            className="prompt"
                            data-scene={key}
                            key={key}
                            onClick={() => replay(key)}
                          >
                            {titles[key]} <MoveUpRight size={17} />
                          </button>
                        ))}
                    </div>
                  </div>
                </section>
              ) : welcome ? (
                <>
                  <div className="desk">
                    <div className="invitation">
                      <p className="folioNo">01　 /　 Health assistant</p>
                      <h1>
                        What would you
                        <br />
                        like to <em>know?</em>
                      </h1>
                      <p>
                        {live
                          ? "Ask a general question in English, Hindi, Hinglish or Tamil. This research prototype searches source summaries. No personal symptoms, names or records. Adults only."
                          : "Ask in English, Hindi, Hinglish or Tamil. Follow a numbered citation to the original passage."}
                      </p>
                    </div>
                    {composer}
                    <div className="prompts">
                      <p className="folioNo">Try a question　/　 01–04</p>
                      {examples.map(([q, l], i) => (
                        <button
                          className="prompt"
                          key={q}
                          onClick={() => fill(q)}
                        >
                          <Print index={i} />
                          <span lang={["en", "hi-Latn", "hi", "ta"][i]}>
                            {q}
                            <small>{l}</small>
                          </span>
                          <MoveUpRight size={17} />
                        </button>
                      ))}
                      <button className="rule" onClick={() => navigate(1)}>
                        Explore conditions <ArrowRight size={16} />
                      </button>
                    </div>
                  </div>
                </>
              ) : (
                <div className="thread">
                  {!urgent && (
                    <div className="transcriptHead">
                      <span className="folioNo">
                        {demo ? "Synthetic replay" : "Conversation"}　 /　{" "}
                        {turns.length}
                      </span>
                      <span>
                        {demo ? "No live inference" : "In this tab only"}
                      </span>
                    </div>
                  )}
                  {turns.length > 1 && !urgent && <Contents turns={turns} />}
                  {turns.map(({ q, r, error }, i) => (
                    <article
                      key={i}
                      tabIndex={-1}
                      data-turn={i}
                      data-size={
                        r?.reason === "THANKS" || q.length < 12
                          ? "small"
                          : r?.trace.context_used || q.length < 38
                            ? "regular"
                            : "major"
                      }
                    >
                      <div className="folioNo">
                        Question　 /　 {String(i + 1).padStart(2, "0")}
                      </div>
                      <div
                        className="bubble"
                        lang={
                          /[\u0b80-\u0bff]/.test(q)
                            ? "ta"
                            : /[\u0900-\u097f]/.test(q)
                              ? "hi"
                              : "en"
                        }
                      >
                        {q}
                      </div>
                      {i === turns.length - 1 && urgent && r !== urgent && (
                        <a
                          className="block font-semibold text-red-700 dark:text-red-300"
                          href="tel:112"
                        >
                          {urgent.text}
                        </a>
                      )}
                      {r ? (
                        <>
                          {i === turns.length - 1 &&
                            r.action !== "escalate" && (
                              <span role="status" className="sr-only">
                                Reply ready for question {i + 1}
                              </span>
                            )}
                          <Reply r={r} />
                          {i === turns.length - 1 && !demo && followUp(r) && (
                            <button
                              className="mt-3 text-sm underline"
                              onClick={() => fill(followUp(r)!)}
                            >
                              {followUp(r)}
                            </button>
                          )}
                        </>
                      ) : error ? (
                        <p className="failedTurn" role="alert">
                          {error}
                        </p>
                      ) : (
                        !demo && <PendingResponse />
                      )}
                      {!demo &&
                        i === turns.length - 1 &&
                        (error ||
                          r?.mode === "service" ||
                          r?.mode === "fallback") && (
                          <button
                            className="link"
                            onClick={() => send(q, true)}
                          >
                            <RotateCcw size={16} /> Retry
                          </button>
                        )}
                    </article>
                  ))}
                  {demo ? (
                    <div className="continueDemo">
                      <p className="folioNo">
                        Recorded example　 /　 {turns.length} of{" "}
                        {scenarios[scene].length}
                      </p>
                      {nextTurn && (
                        <button
                          className="prompt"
                          data-next
                          onClick={() => replay(scene, turns.length + 1)}
                        >
                          <span>{nextTurn.q}</span>
                          <ArrowRight />
                        </button>
                      )}
                      <button className="rule" onClick={reset}>
                        Choose another example ↗
                      </button>
                    </div>
                  ) : (
                    <div className="pinned">{composer}</div>
                  )}
                </div>
              )}
              <div className="notice">
                <Shield size={16} />
                {live && (
                  <>
                    Educational terms and topic references go to the server.{" "}
                    <a href="#privacy">Privacy</a> ·{" "}
                  </>
                )}
                Educational use only · No clinical validation ·{" "}
                <a href="tel:112">Emergency in India? Call 112</a>
              </div>
            </>
          ) : (
            <div
              className={
                page === 3 || page === 4 ? "content research" : "content"
              }
            >
              <div className="folioNo">
                0{page}　 /　 {pages[page]}
              </div>
              <h1 className={page === 1 && condition ? "sr-only" : ""}>
                {
                  [
                    null,
                    <>
                      The health <em>atlas.</em>
                    </>,
                    <>
                      Source <em>index.</em>
                    </>,
                    <>
                      Can evidence cross <em>languages?</em>
                    </>,
                    <>
                      Inside an <em>answer.</em>
                    </>,
                    <>
                      Privacy &amp; <em>limits.</em>
                    </>,
                    <>
                      A question in <em>your words.</em>
                    </>,
                  ][page]
                }
              </h1>
              {page <= 2 ? (
                <Browse
                  key={page}
                  condition={condition}
                  changeTopic={(v) => navigate(1, v)}
                  library={page === 2}
                  ask={fill}
                  initial={lang === "auto" ? "en" : (lang as Lang)}
                />
              ) : page === 5 ? (
                <>
                  <Trust />
                  {!publicEdition && provider && (
                    <section className="panel">
                      <h2>Private developer research</h2>
                      <p>
                        Only for professional developers aged 18 or older on an
                        unbilled free project. Eligible educational examples
                        send a public topic, language and published evidence to{" "}
                        {provider}. Unpaid services may retain and review these
                        data. No personal details, clinical use or medical
                        advice. This choice applies to this tab until you turn
                        it off or reload.
                      </p>
                      <button
                        className="underline"
                        aria-pressed={external}
                        onClick={() => consent(!external)}
                      >
                        {external
                          ? "Disable research mode"
                          : "I meet these conditions and enable research mode"}
                      </button>
                    </section>
                  )}
                </>
              ) : page === 6 ? (
                <About go={navigate} />
              ) : (
                <Suspense fallback={<p>Loading research…</p>}>
                  <Lab graph={page === 4} trace={turns.at(-1)?.r?.trace} />
                </Suspense>
              )}
            </div>
          )}
        </div>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
