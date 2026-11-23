"""System prompts and the three tasks. The rubric and guide are read from the published files."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


GENERATOR_SYSTEM = ("You write in-game radio lines and briefings for a war game set in a fictional town. "
                    "Output only the requested text, no commentary.")

EVALUATOR_SYSTEM = """You are a strict style evaluator for a game's narrative text. You are given a STYLE GUIDE (15 rules), a RUBRIC (how each rule is scored 0-10), a TASK and a DRAFT. Score the DRAFT on every rule R1..R15 using the rubric bands and examples. Be critical and specific; quote the offending words in the reason. Do not rewrite the draft.
If a rule truly cannot apply to the task (for example Vasyl rules when only Sparrow speaks), set "score" to "n/a" and give the reason.
Return ONLY strict JSON, no prose, no code fence, in this shape:
{"rules":[{"rule":"R1","score":7,"reason":"..."}, ... all 15 rules ...]}
"score" is an integer 0-10 or the string "n/a". Do not output an overall score and do not say pass or fail."""

REFINER_SYSTEM = """You revise a draft of game radio text so it satisfies a style guide. You get the STYLE GUIDE, the TASK, the current DRAFT and the evaluator's REASONS for every rule that scored under 9. Fix exactly those problems, keep what already works, stay within the task's facts and length. Output only the full revised draft in the same format as the original, no commentary."""

SETTING = "Setting note: a Ukrainian battalion is defending a river town against a Russian assault."
FORMAT = "Output format: each spoken line in Ukrainian with an English subtitle under it, then one line 'Delivery:' with the urgency level and how it is spoken."

TASKS = {
    "vasyl_ambush_line": {
        "title": "A Vasyl ambush line",
        "text": "Day 5 (tense). Enemy armour has just driven past the forward trench onto the road bridges and our anti-tank teams are about to open fire from ambush. Write ONE short radio line spoken by Vasyl, the battalion's deputy commander, to the player, the battalion commander, at the moment the ambush springs. " + FORMAT,
    },
    "sparrow_intel_report": {
        "title": "A Sparrow intel report",
        "text": "Day 4 (tense), 07:30. Write a short spoken intelligence report (about 10 to 15 seconds, at most 40 English words) from the battalion's intelligence officer Sparrow to the battalion. Facts: enemy jamming is up and our drones have lost most of their range; the enemy column on the east road has seven infantry squads, two BMP-3M, two T-72B3, one Tunguska and one EW truck; a barrage is expected before the advance. Give only these facts. " + FORMAT,
    },
    "day3_briefing": {
        "title": "A Day 3 briefing",
        "text": "Day 3, called 'Guns from nine' (tense). Write the spoken morning briefing, 20 to 30 seconds, by the battalion's intelligence officer Sparrow. Facts: the enemy barrage starts at nine; afterwards a column comes from the east along the main road: six infantry squads, two BMP-3M and their first tank, a T-72B3; our line is the forward trench on the east bank; the night convoy brought us a tank of our own. Weather overcast and dry. " + FORMAT,
    },
}
