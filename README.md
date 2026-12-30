# JunkEval

**Predict the next move. Find the moves that change the outcome.**

JunkEval is an AI research project about choices, their links and their effects. It asks three separate questions: what could happen next, what is likely to happen, and which choice works best?

## 275 more exact answers. None lost.

On 1,747 WikiSQL development examples, adding visible table data helped recover 275 more correct SQL queries. Every query that was correct before stayed correct.

| Test | Before | After |
| :--- | ---: | ---: |
| 502 examples | 98 | **173** |
| 1,245 examples | 216 | **416** |
| Total accuracy | 18.0% | **33.7%** |

The key was to use the data to generate new answers, not just rank the old ones.

## Why choices cannot always be scored alone

Consider a schedule with an optimal length of 55. Thirteen choices can each be changed on their own at no extra cost.

- **53 of 312** pairs of changes made the best schedule worse.
- Seven three-way conflicts escaped pairwise tests.
- Some pairs raised the shortest possible schedule from 55 to 61.

A choice can be free on its own and costly in combination. JunkEval studies how to use this structure to find options that a model might miss.

## Two models can be better than one

When models make different mistakes, their agreement and disagreement can carry useful information.

On 4,022 recorded replies, a model that learned when to lean on each of two predictors improved on their strongest fixed blend. It assigned more probability to the actual reply in 72% of cases. The gain was 0.394 bits per reply, or about 1.31 times the geometric mean probability.

A local version also improved prediction on MultiLIGHT by 0.139 bits per reply.

## Research status

These are selected results from 1,135 research rounds as of December 30, 2026. Other tests included human chess and Othello moves, dialogue, planning and resource allocation.

The SQL and dialogue results are historical development tests. The scheduling result is an exact finite calculation that a standard joint solver can also reproduce. None establishes a new general-purpose model or real-time foresight.

The next goal is to transfer this idea to free-form language. Generate missing possibilities, predict which one a person will choose, and test the effects separately.

Work in progress. No model or benchmark package has been released in this repository yet.
