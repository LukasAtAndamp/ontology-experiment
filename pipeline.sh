#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
DATABASE_ZIP="https://www.himalayandatabase.com/downloads/Himalayan%20Database.zip"
CONDITIONS=none,schema,ontology,kg_plain,kg
MIN_RUNS=${MIN_RUNS:-0}  # optional: at least this many runs per model; existing runs are kept, only missing ones are added
[[ $MIN_RUNS =~ ^[0-9]+$ ]] || { echo "MIN_RUNS must be a number" >&2; exit 1; }

runs() {  # the default run count, or MIN_RUNS if that is higher
  echo $(( $1 > MIN_RUNS ? $1 : MIN_RUNS ))
}

setup() {
  python3 -m venv .venv
  $PY -m pip install -q --disable-pip-version-check -r requirements.txt
  mkdir -p data
  curl -fsSL -o data/himdb.zip "$DATABASE_ZIP"
  unzip -q -o data/himdb.zip -d data/himdb
  $PY load_himalaya.py "data/himdb/Himalayan Database/HIMDATA" data/himalaya.db
  $PY build_kg.py kg
  $PY build_kg.py kg_plain
  $PY questions.py
}

full() {
  run_haiku
  run_sonnet
  run_opus_without_data
  run_haiku_exploring
}

run_haiku() {
  $PY run.py $CONDITIONS,docs --set hard --model haiku --runs $(runs 2) --out results/hard.jsonl
  $PY run.py $CONDITIONS --set graph --model haiku --runs $(runs 2) --explore 5 --out results/graph.jsonl
}

run_sonnet() {
  $PY run.py $CONDITIONS --set hard --model sonnet --runs $(runs 1) --out results/hard.jsonl
  $PY run.py $CONDITIONS --set graph --model sonnet --runs $(runs 1) --explore 5 --out results/graph.jsonl
}

run_opus_without_data() {
  $PY run.py none --set hard --model opus --runs $(runs 1) --out results/hard.jsonl
  $PY run.py none --set graph --model opus --runs $(runs 1) --out results/graph.jsonl
}

run_haiku_exploring() {
  $PY run.py schema,kg_plain --set hard --model haiku --runs $(runs 2) --explore 10 --explore-nudge --out results/explore.jsonl
}

fixed_ontology() {  # follow-up: the drafted ontology plus the meaning it missed (expid repeats every 100 years)
  export ONTOLOGY=ontology_fixed.ttl
  $PY build_kg.py kg
  $PY run.py ontology,kg --set hard --model haiku --runs 1 --out results/fixed.jsonl
  $PY run.py ontology,kg --set hard --model sonnet --runs 1 --out results/fixed.jsonl
}

scores() {
  $PY scores.py results/*.jsonl
}

"${1:?usage: ./pipeline.sh setup|full|fixed_ontology|scores}"
