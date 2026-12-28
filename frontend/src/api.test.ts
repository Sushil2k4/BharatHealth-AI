import { expect, test } from "vitest";
import {
  transcript,
  unresolved,
  memory,
  followUp,
  label,
  topic,
  modes,
  type Answer,
} from "./api";
test("send only a last answered topic", () => {
  const r = {
    action: "answer",
    citations: [{ chunk: { disease: "dengue" } }],
  } as Answer;
  expect(topic([{ q: "first", r }])).toBe("dengue");
  expect(topic([{ q: "first", r }, { q: "new" }])).toBeUndefined();
  expect(topic([{ q: "new", r: { ...r, action: "refuse" } }])).toBeUndefined();
});
test("empty session", () => expect(topic([])).toBeUndefined());
test("human-readable section", () =>
  expect(label("when_to_seek_help")).toBe("When to seek help"));

test("provider failures never look like external generation", () => {
  expect(modes.fallback).toContain("Local fallback");
  expect(modes.gemini).toContain("Gemini");
  expect(modes.local).not.toContain("Gemini");
});
test("emergency clears inherited condition", () => {
  expect(
    topic([
      {
        q: "first",
        r: {
          action: "answer",
          citations: [{ chunk: { disease: "tb" } }],
        } as Answer,
      },
      { q: "urgent", r: { action: "escalate" } as Answer },
    ]),
  ).toBeUndefined();
});

test("suggest only an uncovered section after a single topic", () => {
  const r = {
    action: "answer",
    language: "hinglish",
    trace: {},
    citations: [{ chunk: { disease: "tb", section: "prevention" } }],
  } as Answer;
  expect(followUp(r)).toContain("lakshan");
  expect(
    followUp({ ...r, trace: { detected: "hinglish", intent: "compare" } }),
  ).toBeUndefined();
  expect(followUp({ ...r, action: "escalate" })).toBeUndefined();
});

test("transform metadata excludes text and discards refused turns", () => {
  const r = {
    action: "answer",
    language: "en",
    text: "old body",
    trace: { depth: "detailed" },
    citations: [{ id: "tb_123", chunk: { disease: "tb", text: "old source" } }],
  } as Answer;
  const prev = { q: "private question", r };
  const m = memory([prev]);
  expect(m?.ids).toEqual(["tb_123"]);
  expect(JSON.stringify(m)).not.toMatch(/old|private/);
  expect(
    memory([prev, { q: "x", r: { ...r, action: "refuse" } }]),
  ).toBeUndefined();
  expect(memory([prev, { q: "x", r: { ...r, action: "escalate" } }])).toEqual({
    urgent: true,
    language: "en",
  });
});
test("cross-topic comparison uses a distinct older disease", () => {
  const r = {
    action: "answer",
    language: "en",
    trace: {},
    citations: [{ id: "a", chunk: { disease: "tb" } }],
  } as Answer;
  const now = {
    ...r,
    citations: [{ id: "b", chunk: { disease: "dengue" } }],
  } as Answer;
  expect(
    memory([
      { q: "a", r },
      { q: "b", r: now },
      { q: "c", r: now },
    ])?.older,
  ).toBe("tb");
  expect(memory([])).toBeUndefined();
});

test("full export and bounded metadata remain independent", () => {
  const r = {
    action: "answer",
    text: "answer",
    warning: "warning",
    trace: {},
    citations: [
      {
        id: "dengue_test",
        chunk: { disease: "dengue", text: "private excerpt" },
      },
    ],
  } as Answer;
  const turns = Array.from({ length: 115 }, (_, i) => ({
    q: "private " + i,
    r,
  }));
  const exported = JSON.parse(transcript(turns));
  expect(exported).toHaveLength(115);
  expect(exported[0].question).toBe("private 0");
  expect(exported[114].warning).toBe("warning");
  expect(JSON.stringify(memory(turns))).not.toMatch(/private|answer|warning/);
  expect(memory(turns)?.anchors).toHaveLength(1);
  const alert = { ...r, action: "escalate" };
  const later = [{ q: "help", r: alert }, ...turns];
  expect(unresolved(later)).toBe(alert);
  expect(memory(later)?.urgent).toBe(true);
  expect(
    unresolved([...later, { q: "test", r: { ...r, reason: "CORRECTION" } }]),
  ).toBeUndefined();
});

test("comparison projection retains evidence order across a focus and stops at topic change", () => {
  const answer = (intent: string, topics: string[], context_used = false) => ({
    q: "private",
    r: {
      action: "answer",
      trace: { intent, context_used },
      language: "en",
      citations: topics.map((d) => ({
        id: d + "_id",
        chunk: { disease: d, section: "overview" },
      })),
    } as Answer,
  });
  const turns = [
    answer("compare", ["malaria", "dengue"]),
    answer("viral", ["dengue"], true),
  ];
  expect(memory(turns)?.comparison).toEqual(["malaria_id", "dengue_id"]);
  expect(JSON.stringify(memory(turns))).not.toContain("private");
  expect(
    memory([...turns, answer("education", ["tb"])])?.comparison,
  ).toBeUndefined();
});
