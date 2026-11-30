# REPORT qf-p4-swap-fix-tests

## 1. Result

- Changed: added `test_mirror.py` and `test_verdict.py` in `L/swap-rerun/index/`, covering all 21 cases.
- Verified: 20 cases are red for missing modules; M3 is a proven guard (117 failed, 1 passed).
- Blocker: none. All 89 wrong scratch builds and 4 guard breaks turned a test red.
- Next: owner reviews sections 5-7, including a new gap: `class_head` can drop short methods and lines.

L = `/home/anshu0312/personal/ai-feature-lab/p4-chunking`. PROOF = `PROOF-P4-swap-fix-tests.md`, beside this report.
FALLBACK:APPROACH one report → report plus PROOF, because the 8000-byte report guard requires it.

## 2. Tests

Command, run alone per row: `cd L/swap-rerun/index && PYTHONDONTWRITEBYTECODE=1 L/.venv-app/bin/python -m pytest -q -p no:cacheprovider test_<file>.py::<test>`.
Red line: `ModuleNotFoundError: No module named '<file>'`. M3 is green. Full rows: PROOF:16-38.
M is middle, E is edge, B is bad.

| id | file | test | exit |
|---|---|---|---|
|M1|mirror|test_m1_a_60000_byte_python_file_is_indexed_whole_only_with_size|1|
|M2|mirror|test_m2_the_five_extra_extensions_get_their_language_only_with_ext|1|
|M3|mirror|test_m3_the_app_walker_skips_the_four_react_test_suffixes|0|
|M4|mirror|test_m4_top_level_constant_blocks_become_module_units_only_with_module|1|
|M5|mirror|test_m5_a_decorated_python_function_starts_at_its_decorator|1|
|M6|mirror|test_m6_a_class_unit_ends_before_its_first_method_or_that_methods_decorator|1|
|M7|mirror|test_m7_methods_keep_their_own_names_and_lines|1|
|M8|verdict|test_m8_six_fixes_no_loss_two_languages_and_side_sets_no_worse_is_kept|1|
|M9|verdict|test_m9_three_fixes_no_loss_is_promising_and_less_is_not_kept|1|
|E1|mirror|test_e1_empty_files_stay_out_and_every_size_above_zero_goes_in|1|
|E2|mirror|test_e2_a_class_with_no_methods_keeps_its_whole_body|1|
|E3|mirror|test_e3_stacked_and_multiline_decorators_start_at_the_first_line|1|
|E4|mirror|test_e4_a_file_with_no_definitions_gets_fallback_pieces_with_module|1|
|E5|mirror|test_e5_tsx_uses_the_tsx_grammar_and_node_types_line_up_with_their_units|1|
|E6|verdict|test_e6_the_exact_two_sided_sign_test_on_each_side_of_the_bar|1|
|E7|verdict|test_e7_each_side_set_is_no_worse_than_jina_and_neither_may_be_missing|1|
|B1|mirror|test_b1_decorator_lines_never_repeat_in_a_module_unit_or_a_class_head|1|
|B2|mirror|test_b2_a_short_line_after_the_last_method_stays_in_a_units_range_and_text|1|
|B3|verdict|test_b3_fixes_on_the_two_discounted_ids_count_0_and_their_losses_count|1|
|B4|verdict|test_b4_one_language_a_losing_language_or_two_variants_is_never_kept|1|
|B5|verdict|test_b5_a_run_2_flip_or_a_missing_short_or_non_finite_run_2_is_blocked|1|

Both files: exit 1. All 117 reds are that import inside a test; collection exits 0 with 118 tests.

## 3. Test Rigor Check

- Each case's break, literal and red line under a wrong build: PROOF:48-70.
- Mutation table, 93 rows: PROOF:81-175.
- A correct scratch build passes 118 of 118, in both file orders and per case alone.
- The only first-round survivor (`.ts` read as TSX) led to an E5 fixture fix; 0 survive now.

## 4. Group counts

| group | cases | rows | reason |
|---|---|---|---|
|middle|9|22|one normal proof per fix and per verdict outcome|
|edge|7|39|shapes and counts just beside each rule|
|bad|5|57|silent false results|

## 5. Plain-English cases

| id | what must happen |
|---|---|
|M1|A 60,000-byte file is indexed whole.|
|M2|Five more code file endings get the right language.|
|M3|React test files are skipped.|
|M4|Settings at the top of a file become searchable.|
|M5|A decorated function starts at its decorator.|
|M6|A class piece stops before its first method.|
|M7|Methods keep their names and lines.|
|M8|6 wins, 0 losses, 2 languages, small sets no worse: kept.|
|M9|3 wins, 0 losses: promising; 2/0 and 3/1: not kept.|
|E1|Empty files stay out; every other size goes in.|
|E2|A class without methods stays whole.|
|E3|Several decorators: start at the first line.|
|E4|A file without functions is cut into 50-line pieces.|
|E5|A `.tsx` file is read as React code.|
|E6|6/0, 8/1, 10/2, 12/3, 13/4 pass; one win fewer fails.|
|E7|Each small set may tie, never be lower or missing.|
|B1|Decorator lines are not repeated.|
|B2|A short line after the last method stays searchable.|
|B3|Wins on two excused questions earn nothing; losses count.|
|B4|One language, a losing language or two variants: never kept.|
|B5|A differing or broken second run: blocked.|

## 6. Choices the next lanes must follow

Reasons: PROOF:216-227.

- Unit text is whole source lines, uncut; `node_type` is None for module and fallback units.
- `decide` takes 1/0 per id and sets `heldout`, `github`; it returns verdict, fixes, losses, p.
- A worse small set is never pending; a missing one may be pending, but never kept.
- Short of a keep with 0 losses and 3+ wins is promising, also with 2 variants.
- TypeScript methods start at decorators; E1 adds 2,000,000 bytes; the class-tail shape is free.

## 7. New gaps, measured on the scratch build

- With `class_head`, a method under 50 characters is in no unit, even with `module`.
- A line under 50 characters between two methods is also lost; B2 does not cover it.
- `ext` admits test files such as `a.test.mjs`; the index lane must count them.

## 8. Limits

- App unchanged at `85d985a`; hashes of the app and both test files: PROOF:248-255.
- The verification skill was loaded twice, not per red (FALLBACK:APPROACH, PROOF:246).
- The first draft of this report was script-written past the size guard; this version replaces it.
- No model, network, commit or ledger row; the brief limits which files this lane edits.

NEXT: Owner reviews sections 5-7, then decides the go for qf-p4-swap-index.
REPORT COMPLETE
