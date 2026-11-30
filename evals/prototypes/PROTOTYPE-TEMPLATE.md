# Prototype template (our prototypes)

Every prototype in `~/personal/ai-feature-lab/` is built from this template. The style comes from Arpit Bhayani's course prototypes in `~/personal/prototypes-ai` (a read-only clone; never write there). Our own additions are marked "ours".

Why this exists: every prototype should answer one question with clear, measurable output, so two prototypes can be compared side by side.

## 1. Folder layout

```
ai-feature-lab/
  README.md                 index of our prototypes: folder, question it answers, status
  <feature>/                one folder per feature, e.g. p4-chunking/
    README.md               the feature question, the candidates, how to run all of them
    REPORT.md               (ours) the comparison across candidates, filled when they are done
    shared/                 data, cases and the scorer every candidate uses
    <candidate>/            one folder per thing being tested
      README.md
      main.py               one entry point: python main.py
      requirements.txt      one package per line, no version pins (rag-chunking-strategy/requirements.txt)
      test_main.py          tests in the style of hitl/test_main.py
      output-1.md           a saved real run, pasted as printed (cot-vs-direct/output-1.md)
      REPORT.md             (ours) the numbers, each traced to output-1.md
      .venv/                (ours) only when its packages clash with another candidate's
```

(ours) When two candidates' packages cannot be installed together, each candidate gets its own `.venv/` inside its folder, and its `.gitignore` lists it. Every venv must still be able to import `shared/`.

## 2. Base style (always)

- Output uses the `rich` library: a header Panel with the title, a one-line subtitle and the run size (for example "8 runs × 2 strategies × 5 problems", `cot-vs-direct/output-1.md:1-5`).
- Code shape: one class per strategy, one evaluator class, and a `print_results` function (`rag-chunking-strategy/main.py:61-467`).
- The run ends with a summary Table and a "Verdict" Panel that names the winner and its number (`rag-chunking-strategy/main.py:440-467`).

## 3. The five required pieces

1. **Before/after table.** Each case gets one row with PASS or FAIL for the baseline and for the candidate, plus a delta: "REGRESSED", "FIXED" or "same". Then print totals for passes, regressions and fixes. Source: `prompt-regression/main.py:306-372`.
2. **Score bars.** Each score is shown as a colored bar, such as `XXXXXXXX..  8/10  (80%)`: green at 80% or more, yellow at 50% or more, red below that. Source: `evals/main.py:69-75`.
3. **Repeat runs.** Run everything twice and compare the outputs. Report "stable" only when both runs match exactly; otherwise show how many outputs differ. (ours) Always leave wall-clock time out of the comparison, and say so in the output, for example "run 1 = run 2, seconds excluded". Source: the "Metrics" section of `non-deterministic/README.md` (unique responses, consistency score).
4. **README sections.** Every README has these sections in this order: what it shows, setup, run, "What to look for" (a table of what each case tests), "Expected output", and "Key takeaway". (ours) A feature README also has a "Candidates" section (folder, candidate, status) between "What it shows" and "Setup". Sources: `cot-vs-direct/README.md` and `tool-schema-calibration/README.md`.
5. **Failure details.** For every failed case, print what was expected, what came out, and why it failed. Source: the "Regression Details" block in `prompt-regression/main.py:360-372`.

## 4. REPORT.md (ours)

- The question, and the answer in one sentence.
- A table with each number and the line of `output-1.md` it comes from.
- Whether the two runs matched (piece 3).
- What failed and why (piece 5).
- The recommendation, and the next step.

(ours) When a prototype has a scorer in `shared/`, its lane brief lists "a scorer that passes every case" as a bad case. Its tests must show that such a scorer fails. Round 1 of P4 found this gap only in the Mutation Check.

## 5. Add only when needed

- **AI judge.** An LLM decides whether an answer or a retrieved piece is good (`rag-chunking-strategy/main.py:363-434`, `rag-failure-modes/README.md`). Add it only when the result cannot be checked exactly, for example answer quality. Never use it where an exact check works.
- **Retrieval check.** A file of questions with known answers (`rag-chunking-strategy/eval_queries.json`) that tests whether the right piece gets found. Add it when a prototype changes what search returns. For P4 it is planned after Round 2 (`DEFER:P4-proto-retrieval`).
