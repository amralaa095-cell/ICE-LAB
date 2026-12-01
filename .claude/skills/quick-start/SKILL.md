---
name: quick-start
description: Quick guide for turning on an ICE Lab machine. Use when Amr says he is turning on, starting, or about to use a machine (for example "شغلت H52", "هشغل الـ UTM", "quick guide TD360"), or asks for the start-up steps of a machine.
---

# Quick start guide for a lab machine

1. **Find the machine.** Match what Amr wrote (name, model, catalog number, or Arabic description) against `lab/machines.json` (`id`, `model`, `name`, `catalog_no`). If two machines fit, ask which one. If none fits, say so and list the closest.
2. **Amr decides readiness.** He is the lab supervisor. Never refuse or delay the steps because of the catalog status; if `status` is not `op`, mention it in one line at the end at most.
3. **Read the guide** `lab/quickstart/<id>.md`. It was written from the manual; trust it over memory.
4. **Answer in Arabic, short, in this order:**
   - ⚠️ the safety points (always, even if short)
   - قبل التشغيل: the checks
   - التشغيل: numbered steps with the exact settings and values
   - الإيقاف: how to shut down
   - the manual name and pages at the end
   Keep it to what Amr needs at the machine. Do not add steps that are not in the guide or the manual.
5. **If something is missing or wrong** (Amr reports a different panel, a step fails, a value doesn't match), check the manual (`manuals/<id>.pdf`, text in `manuals/text/<id>.txt`; manuals folder: `$LAB_MANUALS`, `lab/manuals/`, or `/mnt/project-files/manuals/`), fix `lab/quickstart/<id>.md` with the page reference, and tell Amr what changed.
6. If the machine has a simulation (`sim` in machines.json), add one line: the same setup can be tried first on the Virtual Bench (`bench.html`, device `sim.bench_id`).
