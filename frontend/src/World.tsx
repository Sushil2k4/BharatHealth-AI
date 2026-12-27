import { useId } from "react";
export const worldKeys = [
  "dengue",
  "malaria",
  "tb",
  "diabetes",
  "fever",
] as const;
const palettes = [
  ["#042440", "#087788", "#8befff", "#ffd693"],
  ["#021d24", "#105746", "#50e29c", "#ffd764"],
  ["#191538", "#433b8a", "#87b3ff", "#ffac94"],
  ["#221337", "#734481", "#ffb561", "#ffe3ac"],
  ["#061d38", "#1c546c", "#68e3ff", "#ff9983"],
];
// Decorative landscapes. These shapes do not depict organisms or clinical data.
export function World({ index: i }: { index: number }) {
  const id = useId().replace(/:/g, "");
  const [night, haze, edge, sun] = palettes[i];
  const count = (n: number) => Array.from({ length: n }, (_, k) => k);
  return (
    <svg
      aria-hidden="true"
      className="world"
      viewBox="0 0 840 230"
      preserveAspectRatio="xMidYMid slice"
    >
      <defs>
        <radialGradient id={id + "sky"} cx="54%" cy="45%" r="66%">
          <stop stopColor={haze} />
          <stop offset="1" stopColor={night} />
        </radialGradient>
        <radialGradient id={id + "orb"} cx=".32" cy=".16" r=".85">
          <stop stopColor={sun} />
          <stop offset=".16" stopColor={edge} />
          <stop offset=".68" stopColor={haze} />
          <stop offset="1" stopColor={night} />
        </radialGradient>
        <radialGradient id={id + "glow"}>
          <stop stopColor={sun} stopOpacity=".8" />
          <stop offset="1" stopColor={sun} stopOpacity="0" />
        </radialGradient>
      </defs>
      <path fill={"url(#" + id + "sky)"} d="M0 0H840V230H0Z" />
      <circle cx="476" cy="97" r="168" fill={"url(#" + id + "glow)"} />
      {i < 2 && <circle cx="476" cy="97" r={i ? 46 : 31} fill={sun} />}
      {count(64).map((k) => (
        <circle
          key={k}
          r={(k % 4) * 0.43 + 0.35}
          fill={sun}
          opacity=".62"
          cx={(k * 173) % 840}
          cy={(k * k * 19) % 219}
        />
      ))}
      {i === 0 &&
        count(18).map((k) => (
          <g key={k}>
            <path
              d={`M${k * 53} -12l-27 ${22 + (k % 6) * 16}`}
              stroke={edge}
              opacity=".45"
            />
            <ellipse
              cx="464"
              cy={139 + 4 * k}
              rx={42 + k * k * 1.8}
              ry={4 + k * 0.65}
              fill="none"
              stroke={k % 4 === 0 ? sun : edge}
              opacity=".55"
            />
          </g>
        ))}
      {i === 1 &&
        count(36).map((k) => (
          <path
            key={k}
            transform={`translate(${k % 2 ? 0 : 840},230) scale(${k % 2 ? 1 : -1} 1) rotate(${k * 2.45})`}
            d={`M0 0 Q126 -${170 + k * 5} 0 -${315 + k * 6} Q56 -186 0 0`}
            fill={night}
            stroke={edge}
            strokeOpacity=".3"
            opacity={0.48 + (k % 4) * 0.12}
          />
        ))}
      {i === 2 &&
        count(65).map((k) => (
          <path
            key={k}
            fill="none"
            stroke={k % 8 === 1 ? sun : edge}
            opacity=".55"
            d={`M-20 ${32 + k * 3} C 280 ${k * 7},310 ${-220 + k * 5},430 118 S650 ${k * 4 - 140},860 ${6 + k * 4}`}
          />
        ))}
      {i === 3 &&
        count(13).map((k) => (
          <g
            key={k}
            transform={`translate(${(k * 79) % 830},${112 + 68 * Math.sin(k * 1.6)}) rotate(${k * 26})`}
          >
            <path
              fill={"url(#" + id + "orb)"}
              stroke={sun}
              d="M0 -42L36 -21V21L0 42L-36 21V-21Z"
            />
            <path stroke={edge} fill="none" d="M-36 -21L0 0L36 -21M0 0V42" />
          </g>
        ))}
      {i === 4 &&
        count(23).map((k) => (
          <circle
            key={k}
            cx={(k * 157) % 840}
            cy={(k * k * 23) % 230}
            r={9 + ((k * k) % 62)}
            fill={"url(#" + id + "orb)"}
            stroke={edge}
            opacity=".86"
          />
        ))}
    </svg>
  );
}
