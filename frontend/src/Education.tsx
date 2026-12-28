import { introduction } from "./references";
import { TriangleAlert } from "lucide-react";
import { Citation } from "./Citation";
import { label, type Answer } from "./api";
const headings: Record<string, string[]> = {
  asymptomatic: [
    "Without symptoms",
    "बिना लक्षण के",
    "Bina lakshan ke",
    "அறிகுறிகள் இல்லாமல்",
  ],
  course: [
    "What can happen",
    "आगे क्या हो सकता है",
    "Aage kya ho sakta hai",
    "நோயின் போக்கு",
  ],
  parasites: ["Cause", "कारण", "Kaaran", "காரணம்"],
  biting: [
    "Biting times",
    "काटने का समय",
    "Kaatne ka samay",
    "கடிக்கும் நேரம்",
  ],
  risk_factors: [
    "Risk factors",
    "जोखिम",
    "Khatra kab badhta hai",
    "ஆபத்துக் காரணிகள்",
  ],
  recovery: ["Recovery", "ठीक होना", "Recovery", "மீட்பு"],
  vector_infection: [
    "How mosquitoes get infected",
    "मच्छर में संक्रमण",
    "Machchhar ko infection kaise hota hai",
    "கொசுவுக்கு எப்படி தொற்று வருகிறது",
  ],
  daily_care: [
    "Daily care",
    "रोज़ की देखभाल",
    "Roz ki dekhbhal",
    "தினசரி பராமரிப்பு",
  ],
  complications: [
    "Complications",
    "जटिलताएँ",
    "Doosri takleefein",
    "சிக்கல்கள்",
  ],
  overview: ["Overview", "परिचय", "Bimari kya hai", "அறிமுகம்"],
  transmission: ["Spread", "फैलाव", "Kaise phailti hai", "பரவல்"],
  symptoms: ["Common symptoms", "आम लक्षण", "Aam lakshan", "அறிகுறிகள்"],
  prevention: ["Prevention", "बचाव", "Bachav", "தடுப்பு"],
  management: [
    "Medical care",
    "देखभाल",
    "Doctor se kab milein",
    "மருத்துவ உதவி",
  ],
  testing: ["Testing", "जाँच", "Jaanch", "பரிசோதனை"],
  progression: [
    "Progression",
    "बीमारी का बढ़ना",
    "Aage kya ho sakta hai",
    "நோயின் போக்கு",
  ],
  when_to_seek_help: [
    "Warning signs",
    "खतरे के संकेत",
    "Khatre ke sanket",
    "எச்சரிக்கை அறிகுறிகள்",
  ],
};
export function Education({ r }: { r: Answer }) {
  const blocks = r.blocks!;
  type Block = (typeof blocks)[number];
  const lang = ["en", "hi", "hinglish", "ta"].indexOf(r.language);
  const title = (s: string) =>
    headings[s]?.[lang] ??
    (lang === 0
      ? label(s)
      : ["", "मुख्य बात", "Zaroori baat", "முக்கிய தகவல்"][lang]);
  const name = (d: string) =>
    (
      ({
        dengue: ["डेंगू", "டெங்கு"],
        malaria: ["मलेरिया", "மலேரியா"],
        tb: ["टीबी", "காசநோய்"],
        diabetes: ["टाइप 2 मधुमेह", "வகை 2 நீரிழிவு"],
        fever: ["वायरल बुखार", "வைரஸ் காய்ச்சல்"],
      }) as Record<string, string[]>
    )[d]?.[lang === 1 ? 0 : lang === 3 ? 1 : 2] ??
    ({ tb: "TB", diabetes: "Type 2 diabetes" } as Record<string, string>)[d] ??
    label(d);
  const show = (b?: Block) =>
    b ? (
      <>
        <span className="whitespace-pre-line">{b.text}</span>{" "}
        <Citation r={r} n={b.source} />
      </>
    ) : (
      <span aria-label="No comparable section">—</span>
    );
  const compare =
    r.trace.intent === "compare" ||
    r.trace.intent === "recap" ||
    r.trace.depth === "table";
  const topics = Array.from(new Set(blocks.map((b) => b.disease)));
  const sections = Array.from(new Set(blocks.map((b) => b.section)));
  return (
    <div className="education">
      {r.trace.introduction && (
        <p>
          {introduction(r).map((part, i) =>
            typeof part === "number" ? (
              <Citation key={i} r={r} n={part} />
            ) : (
              part
            ),
          )}
        </p>
      )}
      {compare ? (
        <div
          className="overflow-x-auto"
          tabIndex={0}
          role="region"
          aria-label="Condition comparison"
        >
          <table>
            <thead>
              <tr>
                <th scope="col">
                  {["Topic", "विषय", "Vishay", "தலைப்பு"][lang]}
                </th>
                {topics.map((d) => (
                  <th scope="col" key={d}>
                    {name(d)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {sections.map((s) => (
                <tr
                  key={s}
                  className={s === "when_to_seek_help" ? "warning" : ""}
                >
                  <th scope="row">{title(s)}</th>
                  {topics.map((d) => (
                    <td key={d} data-condition={name(d)}>
                      {show(
                        blocks.find((b) => b.section === s && b.disease === d),
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        blocks.map((b) => (
          <div
            key={b.source}
            className={b.section === "when_to_seek_help" ? "warning" : "mb-3"}
          >
            {b.section === "when_to_seek_help" ? (
              <strong>{r.heading}</strong>
            ) : (
              (r.trace.depth === "detailed" || r.trace.depth === "simple") && (
                <strong>{title(b.section)}</strong>
              )
            )}
            <p>{show(b)}</p>
          </div>
        ))
      )}
    </div>
  );
}

export function AnswerBody({ r }: { r: Answer }) {
  const sources = r.citations;
  const hasBody = sources.length > 1 || !r.warning;
  return (
    <div lang={r.language === "hinglish" ? "hi-Latn" : r.language}>
      {r.reason === "ANSWER_SOURCES" ? (
        <ol className="bibliography">
          {sources.map(
            ({ chunk: c }, i) =>
              sources.findIndex((x) => x.chunk.source_id === c.source_id) ===
                i && (
                <li key={c.source_id}>
                  <a target="_blank" rel="noreferrer" href={c.source_url}>
                    {c.organization} · {c.source_title}
                  </a>
                  {sources.map(
                    (x, j) =>
                      x.chunk.source_id === c.source_id && (
                        <Citation key={x.id} r={r} n={j + 1} />
                      ),
                  )}
                </li>
              ),
          )}
        </ol>
      ) : r.blocks?.length ? (
        <Education r={r} />
      ) : (
        hasBody && (
          <div className="prose">
            {r.text.split("\n\n").map((paragraph, i) => (
              <div key={i}>
                <span className="whitespace-pre-line">{paragraph}</span>
                {sources[i] && <Citation r={r} n={i + 1} />}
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
          {r.warning} <Citation r={r} n={sources.length} />
        </div>
      )}
    </div>
  );
}
