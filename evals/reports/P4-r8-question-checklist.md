# P4 round 8: checklist for adding new unseen questions (step 0)

Status: draft written 2026-11-24. The owner ruled that this checklist is part of step 0 (growing the unseen set). The blind question lane applies it to every new question before any question is frozen.

Why it exists: when the 175-question set was built, 35 questions were thrown out (`questions-removed-r9.json`). A new question of the same kind would make a miss look like a search fault. So any new question that matches a rejected kind is dropped, not fixed later.

## Who applies it, and what they never see

- Two blind readers check every new question. A tie goes to a third reader, then to the owner (`P4-fixplan.md:16`).
- The readers never see any hit or miss result, and never see the first reader's verdict (`PROOF-P4-fixplan.md:20-21`).
- The lane that writes questions never sees any search result.

## The checks (a question must pass all of them)

1. **One answer, not several.** A reader who has only the question and the repo finds one place that answers it. If several places answer it equally well, drop it as vague. (24 of the 35 removals were this kind.)
2. **No version guessing (zod rule A9).** If the question names no version, a place counts only if its own code produces the asked behaviour. If v3 and v4 both produce it, drop it as vague. If only one does, the answer points there (`PROOF-P4-fixplan.md:51`).
3. **Answer lives in library code, not tests.** The answer lines must sit in a file the index keeps (`is_library_file`, rule N1). If the only answer is in a test file, drop it. (10 removals.)
4. **The premise is true.** Read the code to check that what the question assumes can really happen. If it cannot, drop it as bogus. Example: R4-typescript-14 asked about a value that is always null (`focus.ts:500`). (1 removal.)
5. **The answer span is small and exact.** The answer is at most 30 lines (`questions.py:31`, `CAP = 30`; checked at `questions.py:90-97`). New, owner to confirm: the expected answer text must sit inside those lines, because R5-tsx-10 shows a weak gold where it does not (`REPORT-DEV-MISS.md:62`).
6. **A real user could ask it.** New, owner to confirm: the question uses the words a person asking about the app would use, not words copied from the code.

## Record kept for each question

- The two readers' category: `one`, `several` or `none` (`questions.py:32`, the `EXPECT` map). Only `one` is kept.
- Which check, if any, caused a drop.
- Dropped questions go to the removal file with their reason, the same way as the 35.

## Not allowed

- Never write, pick or reword a question after seeing how search does on it. That would be tuning to the question set.
- Never re-point a new question to make it pass. A failed check means the question is dropped.
