---
name: mos-explain
description: Explain any technical term, error message, file, command or MOS step in plain language for someone new to development, with an example and what to do next.
argument-hint: "<term, error, file or step>"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# Explain

Read .claude/mos/policy/core-policy.md first and follow its Communication and New developers sections.

Read-only: explaining never changes files or settings.
1. If it is an error message: what happened, the likely cause in this project (read the file or log it points to), and the exact next step. Quote only the relevant line.
2. If it is a term or tool: one plain sentence, a short everyday analogy, and how it appears in this project (a real file or command from the repository when there is one).
3. If it is a file or command: what it is for, what changes if it is run or edited, and whether it is safe to run.
4. Finish with what the user can do next (often "nothing, MOS handles this") and offer to do it.
Keep it short; offer "want more detail?" instead of writing a lecture.

End with the communication footer.
