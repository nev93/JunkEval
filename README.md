# JunkEval

**A model cannot rank an answer it never generates.**

JunkEval studies how choices interact to change the set of possible outcomes. The goal is to find overlooked options, predict human choices and measure their effects.

## Selected findings

### 18.0% → 33.7% exact SQL queries

A fixed rule used visible table values to recover 275 more exact queries on 1,747 WikiSQL development examples. No previously correct query was lost.

| | Baseline | With table evidence |
| :--- | ---: | ---: |
| Exact queries | 314 | **589** |
| Matching local SQL execution | 439 | **746** |

The new evidence recovered answers missing from the original models' candidate lists.

### 53 costly combinations of individually free choices

In the FT06 scheduling problem, 13 choices could each be reversed without changing the optimal schedule length of 55.

Exact enumeration found 53 costly pairs among 312 tested joint orientations. Seven minimal three-way conflicts escaped pairwise checks. Some combinations raised the shortest possible schedule to 61.

Ordinary exact solvers verified the joint constraints.

### Complementary predictors

A context-based mixture of two models gained **0.394 bits per reply** over their strongest fixed blend on 4,022 historical replies. It assigned higher probability to the actual reply in 72% of cases.

A locally trained mixture also gained 0.139 bits per reply on MultiLIGHT.

## Research direction

Learn how constraints interact to generate overlooked possibilities, rather than only scoring a fixed list. Test those possibilities against actual human choices and independently measurable outcomes.

*Development and exact-computation results through round 1135 (December 2026). Model and replay code pending release.*
