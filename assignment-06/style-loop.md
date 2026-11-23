# The Generator -> Evaluator -> Refiner loop

```
 task + one-line setting note
          |
          v
    [Generator] --draft--> [Evaluator] --per-rule scores + reasons--> Python: overall = mean
          ^                      ^                                         |
          |                      | style-guide.md + style-rubric.md        | overall >= 8.5 or round 4?
          |                                                                |
     [Refiner] <---- draft + reasons for every rule scored under 9 --------+ no
                                                                           | yes: stop, write summary
```

## The three roles (three separate model calls, three separate system prompts, `src/prompts.py`)

| Role | Sees | Never sees | Output |
|---|---|---|---|
| Generator (round 1 only) | the task and a one-line setting note | the style guide, the rubric, any score | the draft (Ukrainian lines with English subtitles, plus a delivery note) |
| Evaluator | `style-guide.md`, `style-rubric.md`, the task, the draft | the generator's prompt or reasoning, earlier rounds | strict JSON: for each of R1 to R15 `{rule, score 0-10 or "n/a", reason}`; no overall, no pass/fail |
| Refiner (rounds 2 to 4) | `style-guide.md`, the task, the current draft, the evaluator's reasons for every rule scored under 9 | the rubric bands, scores of other rules | the full revised draft |

Design choice: the Generator deliberately does not get the style guide, so the Evaluator and Refiner have real work to do and the score curve measures the loop, not a lucky first draft. The task statement does name the output format (Ukrainian line plus English subtitle plus delivery note) and the day's facts.

## How the overall score is computed

The Evaluator's rule scores are validated in Python (all 15 rules present, integers 0 to 10 or "n/a"). Overall = the mean of the numeric rule scores, computed by `src/run.py`, rounded to two decimals. Rules marked n/a (with a reason) are left out of the mean. The model's own opinion of an overall score is never requested or used. There is no pass/fail field.

## Stop rule, no human input

After each evaluation: if overall >= 8.5, stop; otherwise, if fewer than 4 rounds have been drawn, run the Refiner and evaluate again; after round 4 stop whatever the score. Every round is saved under `runs/<task>/round_<n>/` (`draft.md`, `scores.json`, and for rounds 2 to 4 `refiner_input.md`). Nobody edits a draft or a score by hand; a model call that fails is retried once, and an invalid Evaluator JSON is asked for up to three times.
