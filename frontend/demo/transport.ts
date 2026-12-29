import { project } from "./guard";
import { validAnswer } from "../src/references";
import captures from "./examples.json";

const catalog = new Map(captures.library.passages.map((p) => [p.id, p.chunk]));
export async function liveRequest(path: string, init?: RequestInit) {
  const options: RequestInit = {
    signal: init?.signal,
    credentials: "omit",
    cache: "no-store",
    redirect: "error",
    referrerPolicy: "no-referrer",
  };
  if (path === "chat") {
    const { text, language, previous, memory } = JSON.parse(String(init?.body));
    const terms = project(text, language);
    if (!Array.isArray(terms)) return terms;
    options.method = "POST";
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify({ terms, language, previous, memory });
  }
  const response = await fetch("/api/chat", options);
  if (!response.ok)
    throw Error(response.status === 429 ? "RATE_LIMIT" : "UNAVAILABLE");
  const value = await response.json();
  if (path === "health") return value;
  if (!validAnswer(value)) throw Error("Invalid response");
  for (const c of value.citations) {
    const known = catalog.get(c.id);
    if (!known || Object.entries(known).some(([key, v]) => v !== c.chunk[key]))
      throw Error("Unverified evidence");
  }
  return value;
}
