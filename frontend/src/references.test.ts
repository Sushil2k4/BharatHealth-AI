import { test, expect } from "vitest";
import { introduction, validAnswer } from "./references";
import type { Answer } from "./api";
const r = {
  action: "answer",
  language: "en",
  text: "Example",
  trace: { introduction: "Example [1][2] [1]", intro_ids: ["a", "b", "a"] },
  citations: ["a", "b"].map((id) => ({
    id,
    chunk: {
      source_title: "Title",
      text: "Passage",
      source_url: "https://example.org",
      disease: "tb",
      section: "overview",
    },
  })),
  blocks: [1, 2].map((source) => ({
    source,
    text: "Example",
    disease: "tb",
    section: "overview",
  })),
} as Answer;
test("only declared, mapped introduction references become controls", () => {
  expect(introduction(r)).toEqual(["Example ", 1, "", 2, " ", 1, ""]);
  for (const intro_ids of [undefined, ["a"], ["a", "a", "a"]])
    expect(introduction({ ...r, trace: { ...r.trace, intro_ids } })).toEqual([
      r.trace.introduction,
    ]);
});
test("reject invalid source and block mapping", () => {
  expect(validAnswer(r)).toBe(true);
  expect(validAnswer({ ...r, blocks: [{ ...r.blocks![0], source: 3 }] })).toBe(
    false,
  );
  expect(validAnswer({ ...r, citations: [] })).toBe(false);
  const unsafe = structuredClone(r);
  unsafe.citations[0].chunk.source_url = "data:text/plain,untrusted";
  expect(validAnswer(unsafe)).toBe(false);
});
