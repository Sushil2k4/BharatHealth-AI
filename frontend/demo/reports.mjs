// Only the fields consumed by public charts. No raw queries or offline review sheets.
import { readFileSync } from "node:fs";
function load(name) {
  return JSON.parse(
    readFileSync(
      new URL("../../reports/" + name + ".json", import.meta.url),
      "utf8",
    ),
  );
}
const pick = (obj, fields) =>
  Object.fromEntries(fields.split(" ").map((k) => [k, obj[k]]));
export function reports() {
  const five = load("study5"),
    seven = load("study7");
  return {
    summary: pick(
      load("summary"),
      "direct fixed translated language disease safety dev_curve selected model revision threshold corpus dataset distribution latency confusion",
    ),
    traces: {
      rows: load("traces").rows.map((r) => ({
        ...pick(r, "language disease split top relevant_chunk_ids"),
        times: { total_ms: r.times.total_ms },
      })),
    },
    phase3: pick(
      load("phase3"),
      "overall language disease latency_ms answers checks",
    ),
    emergency: load("emergency"),
    paired5: pick(load("paired5"), "summary corpus"),
    study5: {
      ...pick(five, "selected split_hash corpus calibration"),
      test: pick(
        five.test,
        "n agreement answers coverage positives checks scores",
      ),
    },
    guards5: pick(load("guards5"), "emergency_n variants"),
    adaptive6: pick(load("adaptive6"), "selection test"),
    usefulness6: pick(load("usefulness6"), "test"),
    study7: {
      ...pick(seven, "actions complete"),
      rows: seven.rows.map((r) => ({ complete: r.complete })),
    },
    provider7: load("provider7").map((r) => ({
      ...pick(r, "provider mode"),
      tokens: r.tokens && pick(r.tokens, "total_token_count"),
    })),
    safety7: load("safety7"),
  };
}
export const study9 = () => pick(load("study9"), "scores direct latency_ms");
