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
  TriangleAlert,
  MoveUpRight,
  Leaf,
  Droplets,
  Wind,
  Activity,
  LoaderCircle,
  Square,
  Copy,
  Check,
  RotateCcw,
  ArrowRight,
  Shield,
} from "lucide-react";
import * as Dialog from "@radix-ui/react-dialog";
import { motion, MotionConfig } from "motion/react";
import Markdown from "react-markdown";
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
import Landscape from "./Landscape";
import "@fontsource-variable/dm-sans";
import "@fontsource/noto-sans-devanagari/devanagari-400.css";
import "@fontsource/noto-sans-tamil/tamil-400.css";
import "./style.css";
const Lab = lazy(() => import("./Lab"));
const pages = [
  "Health assistant",
  "Explore conditions",
  "Evidence library",
  "Research lab",
  "How it works",
  "Trust & safety",
  "About",
];
const icons = [
  MessageCircle,
  Compass,
  BookOpen,
  ChartNoAxesCombined,
  Waypoints,
  ShieldCheck,
  Info,
];
const examples = [
  ["What are the early symptoms of dengue?", "English"],
  ["Malaria se kaise bach sakte hain?", "Hinglish"],
  ["टीबी के सामान्य लक्षण क्या हैं?", "हिन्दी"],
  ["நீரிழிவு நோயின் அறிகுறிகள் என்ன?", "தமிழ்"],
];
const promptIcons = [Droplets, Leaf, Wind, Activity];

import { Education } from "./Education";
import { Emergency } from "./Emergency";
function Reply({ r }: { r: Answer }) {
  const [copied, set] = useState("");
  if (r.action === "escalate") return <Emergency r={r} />;
  const sources = r.citations;
  const hasBody = sources.length > 1 || !r.warning;
  return (
    <div className="reply">
      <div className="flex gap-2 items-center mb-3">
        <img width="25" src="/mark.svg" alt="" />
        <strong>BharatHealth AI</strong>
        <small>
          ·{" "}
          {r.reason === "OUT_OF_SCOPE"
            ? "Outside current coverage"
            : r.reason === "RATE_LIMIT"
              ? "Limit reached · try again in a minute"
              : modes[r.mode]}
        </small>
      </div>
      <div lang={r.language === "hinglish" ? "hi-Latn" : r.language}>
        {r.blocks?.length ? (
          <Education r={r} />
        ) : (
          hasBody && (
            <div className="prose">
              {r.text.split("\n\n").map((paragraph, i) => (
                <div key={i}>
                  <Markdown>{paragraph}</Markdown>
                  {sources[i] && (
                    <a
                      aria-label={"Source " + (i + 1)}
                      href={sources[i].chunk.source_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {" "}
                      [{i + 1}]
                    </a>
                  )}
                </div>
              ))}
            </div>
          )
        )}
        {r.warning && !r.blocks?.length && (
          <div className="warning whitespace-pre-line">
            <strong>
              <TriangleAlert size={16} />
              {r.heading}
            </strong>
            {r.warning}{" "}
            <a
              href={sources.at(-1)!.chunk.source_url}
              target="_blank"
              rel="noreferrer"
            >
              [{sources.length}]
            </a>
          </div>
        )}
      </div>
      {sources.map(({ chunk: c, id, score }, i) => (
        <details key={id}>
          <summary>
            <BookOpen size={16} /> [{i + 1}] {c.source_title} ·{" "}
            {label(c.section)}
          </summary>
          <div className="detail">
            <p>{c.text}</p>
            {c.organization === "CDC" && (
              <small>
                Source · CDC. Adapted educational summary. CDC and HHS do not
                endorse this application or its translations.
              </small>
            )}
            <small>
              {c.organization} {c.page && "· PDF page " + c.page}{" "}
              {score !== null && "· Retrieval relevance " + score.toFixed(3)}
            </small>
            <a target="_blank" rel="noreferrer" href={c.source_url}>
              Original document ↗
            </a>
          </div>
        </details>
      ))}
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
                  ...sources.map((x) => x.chunk.source_url),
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
          <summary>Research trace</summary>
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
                Relevance threshold {r.trace.threshold} · Scores are unrelated
                to medical certainty.
              </p>
              {r.trace.top3.map(([id, v]) => (
                <p key={id}>
                  {id} · {v.toFixed(3)}
                </p>
              ))}
              <small>
                Embedding {r.trace.embedding_ms?.toFixed(1)} ms · Search{" "}
                {r.trace.search_ms?.toFixed(1)} ms · Generation{" "}
                {r.trace.generation_ms?.toFixed(1) ?? "—"} ms
              </small>
            </>
          )}
        </details>
      </div>
    </div>
  );
}

function App() {
  const [page, go] = useState(0),
    [open, toggle] = useState(false),
    [dark, theme] = useState(false);
  const [lang, choose] = useState<keyof typeof languages>("auto");
  const [turns, update] = useState<Turn[]>([]),
    [text, write] = useState(""),
    [loading, busy] = useState(false),
    [provider, enable] = useState<string | null>(null),
    [external, consent] = useState(false);
  const controller = useRef<AbortController | null>(null),
    field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
    api<{ provider: string | null; developer: boolean }>("health")
      .then((d) => {
        enable(d.developer ? d.provider : null);
      })
      .catch(() => {});
  }, []);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);
  function navigate(i: number) {
    toggle(false);
    go(i);
    window.scrollTo(0, 0);
    document.title = pages[i] + " · BharatHealth AI";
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
    const timer = setTimeout(() => c.abort("timeout"), 120000);
    const scroll = () =>
      requestAnimationFrame(() =>
        window.scrollTo(0, document.body.scrollHeight),
      );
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
    } catch {
      if (controller.current === c)
        next({
          q,
          error:
            c.signal.aborted && c.signal.reason !== "timeout"
              ? "Request stopped."
              : "Connection failed. Please retry. For emergencies in India call 112.",
        });
    } finally {
      clearTimeout(timer);
      if (controller.current === c) {
        busy(false);
        controller.current = null;
      }
    }
  }
  const nav = (
    <>
      <div className="brand">
        <img src="/mark.svg" width="36" alt="" />
        BharatHealth AI
      </div>
      <button className="primary" onClick={reset}>
        <Plus /> New conversation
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
                <Icon />
                {s}
              </button>
            </React.Fragment>
          );
        })}
      </nav>
      <div className="foot">
        <LockKeyhole size={17} />
        <div>
          <strong>Private by default</strong>
          <p>History clears on reload.</p>
        </div>
      </div>
      <small>
        <b>Health education</b>
      </small>
    </>
  );
  const urgent = unresolved(turns);
  const welcome = turns.length === 0;
  const composer = (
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
        placeholder="Ask a health question…"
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
    <MotionConfig reducedMotion="user">
      <aside className="rail">{nav}</aside>
      <main>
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
          <span className="desktop">{pages[page]}</span>
          <span className="mobile">BharatHealth AI</span>
          <div className="grow" />
          {!welcome && (
            <button className="icon" title="Export conversation locally. The file includes all messages." aria-label="Export conversation" disabled={loading} onClick={() => downloadTranscript(turns)}>
              <Download />
            </button>
          )}
          {!welcome && (
            <button
              className="icon"
              title="New conversation"
              aria-label="Start over"
              onClick={reset}
            >
              <Plus />
            </button>
          )}
          <button
            aria-label="Open safety guide"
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
        </header>
        <motion.div
          key={page}
          initial={{ opacity: 0, y: 4 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.22 }}
        >
          {page === 0 ? (
            <>
              {welcome ? (
                <>
                  <div className="hero">
                    <Landscape />
                    <div className="intro">
                      <h1>
                        Understand your health,
                        <br />
                        <em>in your language.</em>
                      </h1>
                      <p>
                        Explore dengue, malaria, TB, type 2 diabetes and fever
                        with information from official health sources.
                      </p>
                    </div>
                  </div>
                  <div className="home">
                    {composer}
                    <div className="support">
                      English <span>·</span> हिन्दी <span>·</span> Hinglish{" "}
                      <span>·</span> தமிழ்
                    </div>
                    <div className="row">
                      <h2>Try a question</h2>
                      <button className="link" onClick={() => navigate(1)}>
                        Explore conditions <ArrowRight size={15} />
                      </button>
                    </div>
                    <div className="grid sm:grid-cols-2 gap-3">
                      {examples.map(([q, l], i) => {
                        const Icon = promptIcons[i];
                        return (
                          <button
                            key={q}
                            className="prompt"
                            onClick={() => fill(q)}
                          >
                            <span className={"tile t" + i}>
                              <Icon />
                            </span>
                            <span>
                              {q}
                              <small>{l}</small>
                            </span>
                            <MoveUpRight size={16} />
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </>
              ) : (
                <div className="thread">
                  {turns.map(({ q, r, error }, i) => (
                    <article key={i}>
                      <div className="bubble">{q}</div>
                      {i === turns.length - 1 && urgent && r !== urgent && (
                        <a className="block font-semibold text-red-700 dark:text-red-300" href="tel:112">
                          {urgent.text}
                        </a>
                      )}
                      {r ? (
                        <>
                          <Reply r={r} />
                          {i === turns.length - 1 && followUp(r) && (
                            <button
                              className="mt-3 text-sm underline"
                              onClick={() => fill(followUp(r)!)}
                            >
                              {followUp(r)}
                            </button>
                          )}
                        </>
                      ) : error ? (
                        <p role="alert">{error}</p>
                      ) : (
                        <div role="status" className="flex gap-2">
                          <LoaderCircle className="animate-spin" />
                          Checking safety and available evidence…
                        </div>
                      )}
                      {i === turns.length - 1 &&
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
                  <div className="pinned">{composer}</div>
                </div>
              )}
              <div className="notice">
                <Shield size={16} />
                Educational use only · No clinical validation · For emergencies
                in India, call 112
              </div>
            </>
          ) : (
            <div
              className={
                page === 3 || page === 4 ? "content research" : "content"
              }
            >
              <h1>{pages[page]}</h1>
              {page <= 2 ? (
                <Browse
                  key={page}
                  library={page === 2}
                  ask={fill}
                  initial={lang === "auto" ? "en" : (lang as Lang)}
                />
              ) : page === 5 ? (
                <>
                  <Trust />
                  {provider && (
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
                <About />
              ) : (
                <Suspense fallback={<p>Loading research…</p>}>
                  <Lab graph={page === 4} trace={turns.at(-1)?.r?.trace} />
                </Suspense>
              )}
            </div>
          )}
        </motion.div>
      </main>
    </MotionConfig>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
