---
name: daily-report
description: Gather what every ICE Lab engineer did on a day into one short daily report for Amr. Use when Amr asks for the daily report, end-of-day summary, "عملوا إيه النهارده", "تقرير اليوم", or a report for a specific date or week.
---

# Daily lab report

Input: a date (default today, the lab's local date, YYYY-MM-DD) or a date range.

## 1. Collect
- The plan: `lab/tasks/<date>.md` (every task and its checkbox).
- The engineers' reports: every file in `lab/reports/<date>/` (`<id>.md`, `<id>-sim-check.md`, `<id>-results.md`).
- Machine state: `lab/status.md`.
- Changes made that day: `git log --since="<date> 00:00" --until="<date> 23:59" --stat` (simulation files, quick start guides).
If there is no task file and no report for the date, say so and stop.

## 2. Check before summarising
- Each task in the plan has a report, or is marked not done with a reason. List any task with neither as **بدون تقرير**.
- Each number in a report has a manual page or a results file behind it. Flag anything that does not.

## 3. Write the report
Write `lab/reports/<date>/daily-report.md` in Arabic, in this order and short:

```
# تقرير المعمل · <date>

## الخلاصة
<2-3 lines: how many tasks done / not done, the most important finding>

## حسب الجهاز
| الجهاز | المهندس | المهام | الحالة | أهم نتيجة |
|---|---|---|---|---|

## مشاكل تحتاج قرار من Amr
- <machine>: <problem> · <what is needed> · <link to report>

## تعديلات تمت
- <file>: <what changed and why>

## مهام مقترحة لبكرة
- <engineer>: <task>
```

Use ✓ done, ✗ not done, ⚠ done with problems. Link each machine to its report file.

## 4. Reply to Amr
Send the خلاصة and the decisions section in the chat (under 15 lines) and link the full file. Do not repeat the whole table in the chat.
