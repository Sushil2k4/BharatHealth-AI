// Original, illustrative cross sections. Axes run from crown to shoulder, anterior to posterior.
const profile = [
  [0, 0, 0, 0],
  [2, -11, 12, 10],
  [6, -18, 20, 17],
  [12, -22, 24, 20],
  [19, -23, 26, 21],
  [24, -22, 26, 20],
  [26, -20, 25, 19],
  [30, -23, 24, 18],
  [34, -28, 22, 17],
  [35, -27, 21, 16],
  [36, -23, 20, 16],
  [38, -22, 19, 15],
  [39, -24, 18, 15],
  [40, -22, 17, 14],
  [41, -23, 16, 14],
  [42, -22, 15, 14],
  [44, -21, 14, 13],
  [47, -22, 14, 12],
  [49, -20, 14, 12],
  [50, -16, 14, 12],
  [52, -9, 14, 12],
  [56, -7, 15, 13],
  [60, -7, 17, 14],
  [64, -8, 20, 17],
  [68, -12, 24, 25],
  [72, -16, 28, 35],
  [78, -21, 31, 46],
  [88, -25, 34, 54],
  [100, -26, 34, 56],
];
const { sin, cos, PI, pow } = Math;
export function field(small: boolean) {
  let seed = 117;
  function rand() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }
  const xyz: number[] = [],
    rgb: number[] = [],
    sizes: number[] = [];
  function point(
    x: number,
    y: number,
    z: number,
    a: number,
    warm = false,
    size = 1,
  ) {
    xyz.push(x, 41 - y, z);
    rgb.push(...(warm ? [a, a * 0.81, a * 0.43] : [a * 0.48, a, a * 0.87]));
    sizes.push(size);
  }
  const n = small ? 124 : 220;
  for (let row = 0; row < n; row++) {
    const y = (91 * (row + 0.15)) / n;
    const i = profile.findIndex((r) => r[0] >= y),
      lo = profile[i - 1],
      hi = profile[i];
    const [, l, r, w] = lo.map(
      (v, j) => v + ((hi[j] - v) * (y - lo[0])) / (hi[0] - lo[0]),
    );
    for (let j = 0; j < n; j++) {
      const t = (2 * PI * j) / n,
        c = cos(t),
        s = sin(t);
      const front = c < 0 ? pow(-c, y > 25 && y < 38 ? 6 : 1.7) : 0;
      const bridge = Math.exp(-((s * 6) ** 2));
      let x = c < 0 ? l * front : r * c;
      if (y > 25 && y < 37) x += Math.max(0, -l - 20) * front * (1 - bridge);
      if (c < 0)
        x +=
          2.8 *
          Math.exp(-(((y - 26) / 2.3) ** 2 + ((Math.abs(s) - 0.38) * 6) ** 2));
      const z = w * s + sin(t * 7 + y * 0.14) * 0.32;
      const a =
        (0.09 +
          0.45 * pow(Math.abs(c), 8) +
          0.12 * pow(sin(y * 0.45 + t * 2), 6)) *
        (0.35 + rand()) *
        Math.min(1, (91 - y) / 24);
      point(x, y, z, a, false, rand() * 1.2 + 0.95);
    }
  }
  // Long, interwoven neural strands and two lobed hemispheres.
  for (let k = 0; k < (small ? 95 : 210); k++) {
    const u = rand() * 6.28,
      side = k % 2 ? 1 : -1,
      depth = 0.3 + 0.7 * rand();
    for (let j = 0; j < 135; j++) {
      const t = (j / 134) * PI,
        phi = u + 0.31 * sin(6 * t + u * 2);
      const f =
        depth *
        (1 + 0.064 * sin(21 * t + u * 2) + 0.06 * sin(phi * 12 + t * 8));
      const x = 2 + 19 * cos(t) * f,
        y = 18 + 13 * sin(t) * cos(phi) * f + 1.5 * cos(t);
      point(
        x,
        y,
        side * (0.8 + 12 * Math.abs(sin(phi)) * sin(t) * f),
        0.25 + rand() * 0.61,
        k % 5 === 0,
        1 + rand() * 1.35,
      );
    }
  }
  for (let k = 0; k < (small ? 65 : 125); k++) {
    const phase = rand() * PI * 2,
      end = rand() * 55 - 19;
    for (let j = 0; j < 180; j++) {
      const f = j / 180,
        t = phase + f * 5;
      const radius = 3 + 7 * (1 - f) ** 4 + 30 * f ** 5;
      point(
        9 - 6 * f + end * f ** 4 + radius * cos(t) * 0.6,
        19 + f * 72,
        radius * sin(t),
        (0.18 + 0.33 * rand()) * (1 - f ** 3),
        k % 9 === 0,
        1.2,
      );
    }
  }
  for (let i = 0; i < 1600; i++)
    point(
      rand() * 116 - 58,
      rand() * 95,
      rand() * 80 - 40,
      rand() ** 3 * 0.6,
      false,
      0.7 + rand() * 2,
    );
  return { xyz, rgb, sizes };
}
