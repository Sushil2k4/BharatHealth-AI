export const paths = [
  "assistant",
  "knowledge",
  "evidence",
  "research",
  "architecture",
  "privacy",
  "about",
  "home",
];
export function current(hash = location.hash) {
  const [route, condition] = hash.slice(1).split("/");
  const index = paths.indexOf(route);
  return {
    index: index < 0 ? 7 : index,
    condition: ["dengue", "malaria", "tb", "diabetes", "fever"].includes(
      condition,
    )
      ? condition
      : "",
  };
}
