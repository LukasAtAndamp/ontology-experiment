import argparse
import json
import os
import re
import shlex
import subprocess
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from prompts import HERE, system_prompt, user_prompt
from questions import load_questions
from score import first_rows, result_rows, score

CLAUDE = shlex.split(os.environ.get("CLAUDE_CMD", "claude"))
CLAUDE_FLAGS = ["--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
                "--setting-sources", "", "--output-format", "json"]
PARALLEL_CALLS = 4
STOP = threading.Event()
WRITE_LOCK = threading.Lock()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("conditions")
    ap.add_argument("--set", required=True, choices=["hard", "graph"])
    ap.add_argument("--model", required=True)
    ap.add_argument("--runs", type=int, required=True)
    ap.add_argument("--explore", type=int, default=0)
    ap.add_argument("--explore-nudge", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = HERE / args.out
    done = finished_calls(out)
    jobs = [(condition, question, run) for condition in args.conditions.split(",")
            for question in load_questions(args.set) for run in range(1, args.runs + 1)
            if (condition, args.model, question["id"], run) not in done]
    print(f"{len(jobs)} calls to make ({len(done)} already done) -> {out}")
    with ThreadPoolExecutor(PARALLEL_CALLS) as pool:
        list(pool.map(lambda job: ask(args, out, *job), jobs))


def finished_calls(out):
    if not out.exists():
        return set()
    records = [json.loads(line) for line in out.read_text().splitlines()]
    return {(r["condition"], r["model"], r["qid"], r["run"]) for r in records if "verdict" in r}


def ask(args, out, condition, question, run):
    if STOP.is_set():
        return
    explore = args.explore if condition != "none" else 0
    system = system_prompt(condition, explore, args.explore_nudge and explore > 0)
    prompt = user_prompt(condition, question["question"])
    reply = explore_then_answer(args.model, condition, system, prompt, explore) if explore else call_claude(args.model, system, prompt)
    record = {"condition": condition, "model": args.model, "qid": question["id"], "run": run, **reply}
    if "error" not in reply:
        record["verdict"], record["query"], record["query_error"] = score(question, reply["text"], condition)
    save(out, record, question, system, prompt)


def call_claude(model, system, prompt):
    cmd = [*CLAUDE, "-p", "--model", model, "--system-prompt", system, *CLAUDE_FLAGS]
    started = time.time()
    out = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=HERE, timeout=600)
    secs = round(time.time() - started, 1)
    try:
        reply = json.loads(out.stdout)
    except json.JSONDecodeError:
        return {"error": f"cli: {out.stdout[-300:]} {out.stderr[-300:]}", "secs": secs}
    text = reply.get("result") or ""
    if reply.get("is_error"):
        if "limit" in text.lower():
            stop_all_calls("usage limit hit")
        return {"error": text[:200], "secs": secs}
    usage = reply.get("usage") or {}
    return {
        "text": text,
        "input_tokens": sum(usage.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
        "output_tokens": usage.get("output_tokens"),
        "cost_usd": reply.get("total_cost_usd"),
        "secs": secs,
    }


def stop_all_calls(reason):
    STOP.set()
    print(f"STOP: {reason}", flush=True)


def explore_then_answer(model, condition, system, prompt, max_queries):
    transcript, steps, totals = prompt, [], Counter()
    for step in range(max_queries + 1):
        reply = call_claude(model, system, transcript)
        if "error" in reply:
            return reply
        for key in ("input_tokens", "output_tokens", "cost_usd", "secs"):
            totals[key] += reply[key] or 0
        query = exploratory_query(reply["text"])
        if query is None or step == max_queries:
            break
        result = exploration_result(condition, query)
        steps.append({"query": query, "result": result})
        transcript += f"\n\nYour exploratory query {step + 1}:\n```\n{query}\n```\nResult: {result}"
    return {**reply, **{key: round(value, 6) for key, value in totals.items()}, "explore": steps}


def exploratory_query(text):
    match = re.search(r"```explore\s*(.*?)```", text, re.S | re.I)
    return match.group(1).strip() if match else None


def exploration_result(condition, query):
    try:
        return first_rows(result_rows(condition, query), 20)
    except Exception as e:
        return f"error: {str(e)[:200]}"


def save(out, record, question, system, prompt):
    name = f"{out.stem}-{record['condition']}-{record['qid']}"
    with WRITE_LOCK:
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a") as fh:
            fh.write(json.dumps(record) + "\n")
        write_prompt_file(out.parent / "prompts" / f"{name}.md", name, system, prompt)
        write_call_file(out.parent / "calls" / record["model"] / f"{name}-r{record['run']}.md", name, record, question)
    print(f"{record['condition']:9} {record['qid']:5} run{record['run']} {record.get('verdict', 'CLI-ERROR')}", flush=True)


def write_prompt_file(path, name, system, prompt):
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# Prompt: {name}\n\n## System prompt\n\n```text\n{system}\n```\n\n"
                    f"## User prompt\n\n````text\n{prompt}\n````\n")


def write_call_file(path, name, record, question):
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {k: record.get(k) for k in ("verdict", "query_error", "input_tokens", "output_tokens", "cost_usd", "secs")}
    explorations = "".join(f"## Exploration {k + 1}\n\n```\n{step['query']}\n```\n\nResult: `{step['result']}`\n\n"
                           for k, step in enumerate(record.get("explore", [])))
    path.write_text(
        f"# {record['model']} · {name} · run {record['run']}\n\n"
        f"**Question:** {question['question']}\n\n"
        f"**Prompt:** [{name}.md](../../prompts/{name}.md) (system prompt + user prompt)\n\n"
        f"{explorations}"
        f"## Answer\n\n{record.get('text') or record.get('error', '')}\n\n"
        f"## Scoring\n\n- Verdict: **{record.get('verdict', 'CLI error')}**\n"
        f"- Trap: {question['trap']}\n\n"
        f"Gold query:\n\n```sql\n{question['gold_sql']}\n```\n\n"
        f"```json\n{json.dumps(meta, indent=1)}\n```\n")


if __name__ == "__main__":
    main()
