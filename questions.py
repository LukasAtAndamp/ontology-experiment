import json

from prompts import DOMAIN
from score import first_rows, run_sql


def load_questions(question_set=None):
    questions = json.loads((DOMAIN / "questions.json").read_text())
    return [q for q in questions if question_set in (None, q["set"])]


def write_questions_md():
    lines = ["# Questions: himalaya\n", "Generated from [questions.json](questions.json) by `questions.py`.\n"]
    for q in load_questions():
        lines.append(f"## {q['id']} · {q['set']} · {q['category']}\n")
        lines.append(f"**Question:** {q['question']}\n")
        lines.append(f"**Trap:** {q['trap']}\n")
        lines.append(f"```sql\n{q['gold_sql']}\n```\n")
        lines.append(f"Result: `{gold_result(q['gold_sql'])}`\n")
    (DOMAIN / "questions.md").write_text("\n".join(lines))


def gold_result(query):
    try:
        return first_rows(run_sql(query), 5)
    except Exception as e:
        return f"error: {e}"


if __name__ == "__main__":
    write_questions_md()
