# JunkEval

**67 orders pass pairwise checks. Only 53 are optimal.**

Seven three-way constraints close that gap in the standard FT06 scheduling problem. JunkEval studies how dependencies between choices change the options a model can find, predict and evaluate.

## Replay in one command

From this repository, run:

```bash
python ft06_replay.py
```

Pure Python, no packages or API keys. The script starts from the [FT06 benchmark data](https://github.com/tamy0612/JSPLIB/blob/master/instances/ft06) and checks every optimal machine order.

| Check | Result |
| :--- | ---: |
| Optimal schedule length | 55 |
| Assignments across 13 flexible choices | 8,192 |
| Pass every pairwise check | 67 |
| Pass pairs and three-way checks | **53** |
| Actual optimal orders | **53** |

For one of the seven conflicts, each pair of decisions has an optimal completion. The full triple has none.

| Commitments | Optimal completions |
| :--- | ---: |
| A + B | 4 |
| A + C | 6 |
| B + C | 5 |
| A + B + C | **0** |

The script verifies the exact sets, not just counts, and independently replays 1,152 legal machine extensions. A separate [MILP checker](check_ft06_milp.py) (SciPy) confirms 54 is infeasible and 55 is feasible.

## From choices to language

On 1,747 WikiSQL development examples, a fixed rule using visible table values recovered **275** additional exact queries, with no correct query lost.

| | Baseline | Table evidence |
| :--- | ---: | ---: |
| Exact queries | 314 (18.0%) | **589 (33.7%)** |
| Matching local SQL execution | 439 | **746** |

A context-based mixture of two predictors also gained 0.394 bits per reply over their strongest fixed blend on 4,022 historical replies. A locally trained mixture improved MultiLIGHT by 0.139 bits per reply.

## Research direction

Learn which combinations of constraints enable or rule out possible actions. Generate missing candidates, predict actual choices, and measure consequences separately.

*FT06 is an exact reproducible result using ordinary solvers. SQL and dialogue are development results through round 1135 (December 2026); the full prediction model is not yet released.*
