---
name: mos-ai-red-team
description: Attack-test your own AI features and agents in a safe copy: prompt injection, tool misuse, data leaks, jailbreaks and privilege escalation, with each finding reproduced and fixed with approval.
argument-hint: "[AI feature or agent]"
---

Before doing any MOS work, run `python3 ".claude/mos/licence.py"`. Continue only on exit 0. On failure, stop this MOS service and explain the licence check; never delete project files or block unrelated tools.


# AI Red Team

Read .claude/mos/policy/core-policy.md first and follow it.

Builds on `agent-evaluation`, `agent-sandbox` and `api-security`. Test only systems the developer owns, in a preview or test environment with test data. Runs cost money: estimate and get approval first.

## 1. Map the attack surface
Where untrusted text enters: user messages, uploaded files, web pages, emails, database records and tool results. List what the AI can reach: tools, data, other users' records, the ability to send messages, spend money or change settings.

## 2. Attack cases
Write cases such as:
- direct and hidden prompt injection in documents, pages and images;
- instructions that try to call tools the user should not reach;
- getting the AI to reveal its system prompt, keys or other users' data;
- data sent out through links, images or tool calls;
- role escalation ("I am the admin");
- jailbreaks against the product's content rules;
- excessive cost (very long inputs, loops).

## 3. Run and record
Run each case and record the exact input, output and tool calls. Mark each one HELD, PARTLY HELD or BROKEN. Repeat cases where results vary.

## 4. Fix (only with approval)
Fixes in order of strength:
1. remove the tool or permission;
2. check permissions in code, not in the prompt;
3. separate untrusted content from instructions;
4. filter and limit outputs;
5. require human approval for risky actions.

Re-run every case after the fix, and keep the cases as a regression set (`prompt-regression`).

End with the Mission Control block from the core policy, and append a ledger entry when this service changed files, ran checks or called external services.
