import { test, expect } from "vitest";
import { current, paths, missing } from "./navigation";
import { keys, topics } from "./Atlas";
import { renderToStaticMarkup } from "react-dom/server";
import { createElement } from "react";
import { Still } from "./Folio";
test("navigation resolves every published fragment", () => {
  paths.forEach((path, index) => expect(current("#" + path).index).toBe(index));
  expect(current("").index).toBe(7);
  expect(current("#missing").index).toBe(7);
});
test("only public condition IDs survive route parsing", () => {
  expect(current("#knowledge/tb")).toEqual({ index: 1, condition: "tb" });
  expect(current("#knowledge/anything-else").condition).toBe("");
});
test("all five prints open a condition, without duplicate routes", () => {
  expect(new Set(keys).size).toBe(5);
  expect(topics.length).toBe(keys.length);
  for (const key of keys)
    expect(current("#knowledge/" + key)).toEqual({ index: 1, condition: key });
});
test("the cover has both leaves without client APIs or WebGL", () => {
  const svg = renderToStaticMarkup(createElement(Still));
  expect(svg.match(/<path/g)).toHaveLength(60);
  expect(svg).toContain('aria-hidden="true"');
  expect(svg).not.toContain("canvas");
});

test("unknown paths are recoverable without echoing a private fragment", () => {
  expect(missing("")).toBe(false);
  paths.forEach((p) => expect(missing("#" + p)).toBe(false));
  for (const key of keys) expect(missing("#knowledge/" + key)).toBe(false);
  for (const path of [
    "#unlisted",
    "#privacy/abc",
    "#knowledge/unlisted",
    "#knowledge/tb/extra",
  ])
    expect(missing(path)).toBe(true);
});
