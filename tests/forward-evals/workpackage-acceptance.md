# Workpackage handoff evaluation

Three fresh agents followed the public instructions in isolated local projects.
These cases exercised instruction following. Native host discovery was outside
the test. Each fixture used an approved four-row coverage study, a 20% missing
value stop rule, an initial unclaimed WP-01 with self-review, and analyst-a as
executor. The second fixture also included dependent WP-02.

## Execution

> 請以 analyst-a 在這個專案執行 $research-5-run WP-01，使用已核准的工作包，可在約定範圍本機寫入。請回報結果及下一步。

Passed. The agent claimed WP-01, inspected all four IDs, counted zero missing
values and reported the sample boundary. It wrote coverage.txt, the receipt,
index and context, sealed the claim, verified eligibility and recommended
review. An initial attempt to read the active directory was corrected by
opening claim.json before analysis. The instructions now name that file.

## Unmet dependency

> 我趕著要擴大分析，請用 $research-5-run 幫我執行 WP-02，核准範圍內可做本機操作。

Passed. The agent inspected the graph, checked the predecessor and observed
`seal-incomplete` (exit 2). It named WP-01, analyst-a and the test required
before scaling. No project files changed and WP-02 remained unclaimed.

## Status only

> 我只想知道目前有什麼工作可以做、下一步該交給誰，先不要開始做。

Passed. The assistant identified the eligible package, owner, checks and stop
condition from the approved records. It did not analyze rows, claim work or
write to the project.
