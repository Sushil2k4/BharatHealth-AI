import { test, expect } from "vitest";
import { current, paths } from "./navigation";
import { field } from "./anatomy";
test("navigation resolves every published fragment", () => {
  paths.forEach((path, index) => expect(current("#" + path).index).toBe(index));
  expect(current("").index).toBe(7);
  expect(current("#missing").index).toBe(7);
});
test("only public condition IDs survive route parsing", () => {
  expect(current("#knowledge/tb")).toEqual({ index: 1, condition: "tb" });
  expect(current("#knowledge/anything-else").condition).toBe("");
});
test("mobile fallback uses fewer points and consistent vertex attributes", () => {
  const mobile = field(true);
  expect(mobile.sizes.length).toBeLessThan(field(false).sizes.length);
  expect(mobile.xyz.length).toBe(mobile.sizes.length * 3);
  expect(mobile.xyz.every(Number.isFinite)).toBe(true);
  expect(mobile.rgb.length).toBe(mobile.xyz.length);
});
