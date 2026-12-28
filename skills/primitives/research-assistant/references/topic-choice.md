# Choosing a topic boundary

When a user mentions a new or different topic, explicitly ask what should
happen. Use selectable responses if supported and accept plain language.
For example, ask “這次是只改標題、調整這篇的研究問題、另開一篇、切回舊專案，還是先把想法記下來？”
Do not ask for decisions already explicit. If unsure, explain consequences
with a short example and let the student defer. Never infer a choice from silence.

Use [dispatch](../scripts/dispatch.py) preview before inspecting unpinned projects.
In an authorized journal, open the original words. For action ask, present
question and options, then stop. Use reply with --task set to the seq of that
question. Each new question has its own seq. Recover it via status and
topic_questions. Confirm the plan in plain language. Support restart and
cancel, keeping earlier work and any pending questions intact. Unclear
answers repeat the question. For an unjournaled conversation ask directly.

- review-title-only: preserve the question, evidence and scope. Check the title
  against the constructs. Version the draft, never silently change the question.
- reassess-scope: preserve the original brief and decisions. Record a superseding
  decision, reassess feasibility and the literature, and explicitly retire
  affected receipts before new estimation. Preserve prior limitations.
- pin-new-root: ask for the new paper or proposal destination if unknown, then
  resolve a distinct project folder and private journal. Use research-setup
  with authority. Do not overwrite the earlier project or duplicate its state.
- pin-existing-root: ask for an unambiguous target before inspecting projects.
  Read its config, then decisions, unresolved items and evidence. Never attach
  another project's ledger. If the named project is missing, clarify.
- park-only: preserve as a candidate idea. Do not switch the active research.

For a different question or paper ask which sources to reconsider: none,
literature leads, data sources or both. Carry only selected pointers after
checking access. Revalidate the version, population and relevance. Never
inherit conclusions, grades, completed gates or consent. A confirmed choice
is an intent record. It does not create folders, transfer files or execute a skill.
