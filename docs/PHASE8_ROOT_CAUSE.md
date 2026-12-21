# Transcript loss at c3de71d

On the original production build, `python scripts/phase8.py --before` submitted an initial greeting and ten thanks turns to the same Edge tab. Only ten articles remained and the first bubble read “Thanks”. No navigation, reload or emergency was needed.

In `frontend/src/main.tsx` the shared next function applied `[...before, t].slice(-10)` on pending, successful and failed submissions. The UI iterated that same state directly. It had no hidden archive. Retry excluded the failed tail. The prior topic and metadata were also derived from that already truncated array. Navigation kept the component mounted. Emergency replies went through the same append operation as ordinary replies.

FastAPI has no session transcript. It receives the current turn, language, switch and bounded topic and citation metadata. E5 receives a retrieval query. Gemini can receive only approved educational evidence. Neither service had a window of ten chat messages or a mechanism to remove DOM nodes. The fault was a UI state boundary. The correction keeps full in-memory turn state and projects bounded working metadata separately.

The [100-case synthetic challenge](../eval/challenge8.tsv) was frozen with this audit. The [30 owner prompts](../eval/owner8.txt) are development-only. Groups of related follow-ups stay together. Common entities and emergency patterns overlap. Same-author provisional labels cannot establish independent generalization.
