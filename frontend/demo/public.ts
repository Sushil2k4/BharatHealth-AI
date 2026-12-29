import type { Answer, Turn } from "../src/api";
import { validAnswer } from "../src/references";
import captures from "./examples.json";
import reports from "virtual:research";

export const demo = true;
const { library, groups } = captures;
const sources = new Map<string, unknown>(
  library.passages.map((p) => [p.id, p.chunk]),
);
export const scenarios: Record<string, Required<Pick<Turn, "q" | "r">>[]> =
  Object.fromEntries(
    Object.entries(groups).map(([key, items]) => [
      key,
      items.map(({ q, r }) => {
        const answer = {
          ...r,
          citations: r.citations.map((c) => ({
            ...c,
            chunk: sources.get(c.id),
          })),
        } as Answer;
        if (!validAnswer(answer)) throw Error("Invalid recording " + key);
        return { q, r: answer };
      }),
    ]),
  );

export function recorded(path: string, init?: RequestInit): unknown {
  if (path === "library") return library;
  if (path === "chat") {
    const text = JSON.parse(String(init?.body)).text;
    const item = Object.values(scenarios)
      .flat()
      .find((t) => t.q === text);
    if (item) return item.r;
  }
  const name = /^report\/(\w+)\.json$/.exec(path)?.[1];
  if (name && Object.hasOwn(reports, name)) return reports[name];
  throw Error("Only the listed examples are available in the research demo.");
}

export { liveRequest } from "./transport";
