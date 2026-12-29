import { demo } from "#edition";
import { readingLabels } from "./references";
import { useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import { ArrowUpRight, X } from "lucide-react";
import { type Answer, label } from "./api";
export function Citation({ r, n }: { r: Answer; n: number }) {
  const [index, select] = useState(n);
  const ref = r.citations[index - 1];
  if (!ref) return null;
  const { chunk: c, score } = ref;
  return (
    <Dialog.Root
      onOpenChange={(open) => {
        if (open) select(n);
      }}
    >
      <Dialog.Trigger
        className="cite10"
        data-passage={r.citations[n - 1]?.id}
        title={
          r.citations[n - 1]?.chunk.organization +
          " · " +
          r.citations[n - 1]?.chunk.source_title
        }
        aria-label={readingLabels[r.language].source + " " + n}
      >
        [{n}]
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="veil10" />
        <Dialog.Content className="source10">
          <Dialog.Close aria-label="Close source" className="icon">
            <X />
          </Dialog.Close>
          <div className="folioNo">
            Source　/　{index} of {r.citations.length}
          </div>
          <div key={index} aria-live="polite" className="reveal">
            <div className="sourceRule" aria-hidden="true">
              <span>{String(index).padStart(2, "0")}</span>
            </div>
            <Dialog.Title>{c.source_title}</Dialog.Title>
            <Dialog.Description>
              {c.organization} · {label(c.section)}
              {c.page ? " · Page " + c.page : ""}
            </Dialog.Description>
            {c.publication_date && <p>Published {c.publication_date}</p>}
            <div className="folioNo">
              {demo ? "BharatHealth AI summary" : "Supporting passage"}　 /　
              English
            </div>
            <blockquote lang="en">
              <mark>{c.text}</mark>
            </blockquote>
            <p className="accession">Passage　 /　 {ref.id}</p>
            {score != null && (
              <p>
                Retrieval similarity {score.toFixed(3)} · This score measures
                text similarity. It cannot tell you whether a claim is medically
                correct.
              </p>
            )}
            {c.organization === "CDC" && (
              <p>
                Adapted summary. CDC and HHS do not endorse this app or its
                translations.
              </p>
            )}
            <a href={c.source_url} target="_blank" rel="noreferrer">
              Read original document <ArrowUpRight size={18} />
            </a>
          </div>
          {r.citations.length > 1 && (
            <div className="sourceNav">
              <button disabled={index <= 1} onClick={() => select(index - 1)}>
                ← Previous
              </button>
              <button
                disabled={index === r.citations.length}
                onClick={() => select(index + 1)}
              >
                Next source →
              </button>
            </div>
          )}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
