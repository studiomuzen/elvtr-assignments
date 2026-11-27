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
                                                                           | yes: stop, return the BEST round (ties: earlier), write summary
```

## The three roles (three separate model calls, three separate system prompts, `src/prompts.py`)

| Role | Sees | Never sees | Output |
|---|---|---|---|
| Generator (round 1 only) | the task and a one-line setting note | the style guide, the rubric, any score | the draft (Ukrainian lines with English subtitles, plus a delivery note) |
| Evaluator | `style-guide.md`, `style-rubric.md`, the task, the draft | the generator's prompt or reasoning, earlier rounds | strict JSON: for each rule that applies to the task `{rule, score 0-10, reason}`; it never decides n/a; no overall, no pass/fail |
| Refiner (rounds 2 to 4) | `style-guide.md`, the task, the current draft, the evaluator's reasons for every rule scored under 9 | the rubric bands, scores of other rules | the full revised draft |

Design choice: the Generator deliberately does not get the style guide, so the Evaluator and Refiner have real work to do and the score curve measures the loop, not a lucky first draft. The task statement does name the output format (Ukrainian line plus English subtitle plus delivery note) and the day's facts.

## How the overall score is computed

**Which rules are n/a is fixed per task, not judged per draft.** Each rule lists the subject it needs in the Applicability table of `style-rubric.md`; each task declares its `subjects` in `src/prompts.py`. `src/run.py` reads both: a rule whose subject is absent from the task is n/a in every round (the row is written by Python with the reason), and every other rule must get an integer 0 to 10 in every round (an "n/a" from the model on such a rule is rejected and the call repeated). So the set of counted rules is identical in every round of a task. Overall = the mean of the numeric rule scores, computed by `src/run.py`, rounded to two decimals. The model's own opinion of an overall score is never requested or used. There is no pass/fail field.

## Stop rule, no human input

After each evaluation: if overall >= 8.5, stop; otherwise, if fewer than 4 rounds have been drawn, run the Refiner and evaluate again; after round 4 stop whatever the score. Every round is saved under `runs/<task>/round_<n>/` (`draft.md`, `scores.json`, and for rounds 2 to 4 `refiner_input.md`). Nobody edits a draft or a score by hand; a model call that fails is retried once, and an invalid Evaluator JSON is asked for up to three times.

## Which round is returned: best round wins

The loop is not monotonic (a Refiner round can lose points), so the result is **the highest-scoring round, not the last one**; a tie goes to the earlier round. `choose()` in `src/run.py` does this after the loop stops. The choice and its reason are logged in `runs/<task>/chosen.json` (`chosen_round`, `chosen_overall`, `chosen_why`, all round scores), printed to the console, shown in `runs/summary.md`, and the chosen draft is copied to `runs/<task>/final.md`. The Refiner still works from the latest draft.
