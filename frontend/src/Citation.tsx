import * as Dialog from "@radix-ui/react-dialog";
import { ArrowUpRight, X } from "lucide-react";
import { type Answer, label } from "./api";
export function Citation({ r, n }: { r: Answer; n: number }) {
  const ref = r.citations[n - 1];
  if (!ref) return null;
  const { chunk: c, score } = ref;
  return (
    <Dialog.Root>
      <Dialog.Trigger className="cite10" aria-label={"Source " + n}>
        [{n}]
      </Dialog.Trigger>
      <Dialog.Portal>
        <Dialog.Overlay className="veil10" />
        <Dialog.Content className="source10">
          <Dialog.Close aria-label="Close source" className="icon">
            <X />
          </Dialog.Close>
          <div className="kicker">Evidence　/　{n}</div>
          <Dialog.Title>{c.source_title}</Dialog.Title>
          <Dialog.Description>
            {c.organization} · {label(c.section)}
            {c.page ? " · Page " + c.page : ""}
          </Dialog.Description>
          {c.publication_date && <p>Published {c.publication_date}</p>}
          <blockquote lang="en">{c.text}</blockquote>
          {score != null && (
            <p>
              Retrieval similarity {score.toFixed(3)} · This score measures text
              similarity. It cannot tell you whether a claim is medically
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
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
