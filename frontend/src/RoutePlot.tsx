import { useState, useEffect } from "react";
import type { Answer } from "./api";
const names = [
  "Input",
  "Language",
  "Emergency",
  "Intent",
  "Scope",
  "Index",
  "E5",
  "Retrieval",
  "Support",
  "Warnings",
  "Provider",
  "Local",
  "Validation",
  "Withhold",
  "Output",
];
// Coordinates in percent. The narrow drawing reads from top to bottom.
const wide = [
  [5, 44],
  [15, 44],
  [25, 44],
  [35, 44],
  [45, 44],
  [46, 15],
  [56, 15],
  [66, 15],
  [66, 44],
  [77, 44],
  [77, 15],
  [88, 15],
  [88, 44],
  [56, 75],
  [94, 84],
];
const narrow = [
  [15, 5],
  [45, 5],
  [17, 19],
  [17, 32],
  [46, 32],
  [46, 45],
  [80, 45],
  [80, 56],
  [46, 56],
  [46, 67],
  [80, 67],
  [80, 79],
  [46, 79],
  [17, 67],
  [46, 94],
];
const links = [
  [0, 1],
  [1, 2],
  [2, 3],
  [2, 14],
  [3, 4],
  [3, 14],
  [4, 5],
  [4, 13],
  [5, 6],
  [6, 7],
  [7, 8],
  [8, 9],
  [8, 13],
  [9, 10],
  [9, 11],
  [10, 12],
  [11, 12],
  [12, 14],
  [13, 14],
];
export function RoutePlot({
  steps,
  trace,
  active,
  pick,
}: {
  steps: string[][];
  trace?: Answer["trace"];
  active: number;
  pick: (i: number) => void;
}) {
  const [phone, resize] = useState(
    () => matchMedia("(max-width:850px)").matches,
  );
  useEffect(() => {
    const mq = matchMedia("(max-width:850px)");
    const check = () => resize(mq.matches);
    mq.addEventListener("change", check);
    return () => mq.removeEventListener("change", check);
  }, []);
  const points = phone ? narrow : wide;
  const state = (i: number) =>
    trace?.stages ? (trace.stages[steps[i][0]] ?? "skipped") : "";
  const visited = steps
    .map((_, i) => i)
    .filter((i) => state(i) && state(i) !== "skipped");
  const path = (i: number, j: number) => {
    const [x, y] = points[i],
      [a, b] = points[j];
    if (j === 14 && i <= 3)
      return phone
        ? "M" +
            x +
            " " +
            y +
            " Q1 " +
            y +
            " 2 " +
            (y + 8) +
            " V88 Q2 94 " +
            a +
            " " +
            b
        : "M" +
            x +
            " " +
            y +
            "V88 Q" +
            x +
            " 94 " +
            (x + 5) +
            " 94H88 Q94 94 " +
            a +
            " " +
            b;
    return (
      "M" +
      x +
      " " +
      y +
      " C" +
      (x + a) / 2 +
      " " +
      y +
      " " +
      (x + a) / 2 +
      " " +
      b +
      " " +
      a +
      " " +
      b
    );
  };
  return (
    <div className="routeLine track">
      <svg aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">
        {links.map(([i, j]) => (
          <path key={i + "." + j} d={path(i, j)} />
        ))}
        {visited.slice(1).map((j, k) => (
          <path key={"actual" + k} className="actual" d={path(visited[k], j)} />
        ))}
      </svg>
      {steps.map(([id, title], i) => (
        <button
          key={id}
          type="button"
          aria-pressed={i === active}
          style={{ left: points[i][0] + "%", top: points[i][1] + "%" }}
          title={title + " " + state(i)}
          aria-label={"Inspect " + title + " " + state(i)}
          data-status={state(i)}
          onClick={() => pick(i)}
        >
          <span>{String(i + 1).padStart(2, "0")}</span>
          {names[i]}
        </button>
      ))}
    </div>
  );
}
