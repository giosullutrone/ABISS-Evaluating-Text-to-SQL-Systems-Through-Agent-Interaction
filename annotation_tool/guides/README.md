# The annotation guides

These are the written guides of the tool's four tasks. The tool asks the annotators their rubric: [`../rubrics.py`](../rubrics.py) holds each judgment's key, values and description, and [`../tests/test_rubrics.py`](../tests/test_rubrics.py) checks them against these files.

| File | Task |
|---|---|
| `guide_quality.md` | Question quality |
| `guide_turns.md` | Simulated-user turns |
| `guide_reference.md` | Reference check |
| `guide_feedback.md` | Feedback on unanswerable questions |

The tool takes its rubric sentences from the guides ([rubrics.py](../rubrics.py) names the few that differ), and each guide's last section lists what the tool records.
