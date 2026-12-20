import { expect, test } from "vitest";
import { label, topic, type Answer } from "./api";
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
