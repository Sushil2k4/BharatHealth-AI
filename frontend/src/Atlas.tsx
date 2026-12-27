export const keys = ["dengue", "malaria", "tb", "diabetes", "fever"] as const;
export const topics = [
  "Dengue",
  "Malaria",
  "Tuberculosis",
  "Type 2 diabetes",
  "Acute viral fever",
];
export function Print({ index }: { index: number }) {
  return (
    <span
      className="print"
      aria-hidden="true"
      style={{ backgroundPosition: index * 25 + "% center" }}
    />
  );
}
export function Shelf({
  open,
  names = topics,
}: {
  open: (v: (typeof keys)[number]) => void;
  names?: readonly string[];
}) {
  return (
    <div className="shelf">
      {keys.map((v, i) => (
        <button key={v} onClick={() => open(v)} aria-label={names[i]}>
          <Print index={i} />
          <span>0{i + 1}　 ↗</span>
          {names[i]}
        </button>
      ))}
    </div>
  );
}
