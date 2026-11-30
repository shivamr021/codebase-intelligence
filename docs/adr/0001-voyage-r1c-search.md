# ADR 0001: Voyage R1c search in the app

Date: 2026-11-30. Status: accepted (owner go, 2026-11-30).

## Context
The app searches with bge-small vectors only. The lab prototype R1c scored 99/100 on the dev set in two runs (`REPORT-R1C-TIE.md`). The viva is on 2026-12-02.

## Decision
- The app copies R1c from the lab code: Voyage `voyage-code-4` vectors, BM25 keyword search, RRF merge, Voyage `rerank-3`, line windows and `file :: name` headers.
- The lab code is the source of truth. The app is the copy. A difference between them is a bug in the app.
- The Voyage token limit is an app setting, default 100,000,000. The lab limit (40M) stays unchanged.
- `INDEX_VERSION` goes up, so old indexes are rebuilt.
- The Voyage app replaces the current HF Space `shivamr021/codebase-intelligence`.

## Not chosen
- Keeping bge-small: R1c scored higher in the lab.
- A separate design step: owner ruled the lab code is the design (2026-11-30).

## Consequences
- Every repo must be re-indexed, and the re-index costs Voyage tokens.
- Unit tests mock Voyage, so the test suite costs no tokens.
