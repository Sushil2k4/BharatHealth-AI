# Reading and conversation

Baseline 31f4af0. Run python scripts/reading.py before or after on a fresh rate window. The exact synthetic sequence is development data. The 40-turn challenge in eval/context10r3.txt is frozen separately before changes. Each blank line resets the conversation. Fields specify action, expected topics, required section or source inspection, and message. Keep traces and passage screenshots private under .local/r3.

The baseline sent ten IDs for turn 7. The local plural matcher missed “these” and the unsupported answer stopped the next memory projection. Turn 8 arrived without context. General source routing ran before memory inspection. Short transformations sliced sections to one and the UI fell back to English labels for missing keys. Implementation and verification in progress.
