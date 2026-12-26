import sys

from prompts import system_prompt, user_prompt
from questions import load_questions


def main(condition, qid):
    question = next(q for q in load_questions() if q["id"] == qid)
    print(f"=== system prompt ===\n{system_prompt(condition)}\n\n=== user prompt ===\n{user_prompt(condition, question['question'])}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
