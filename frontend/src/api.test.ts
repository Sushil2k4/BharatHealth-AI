import { expect, test } from "vitest";
import { label, topic, modes, type Answer } from "./api";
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
