# Ontology experiment

This experiment asks Claude questions about a database it doesn't know, with different context, and checks the
answers against hand-written gold queries. The question is whether the model does better when it gets the meaning
of the data (docs or an ontology), and whether SQL or a knowledge graph makes a difference.

| File | Does |
| --- | --- |
| [pipeline.sh](pipeline.sh) | entry points: `setup`, `full`, `fixed_ontology`, `scores` |
| [load_himalaya.py](load_himalaya.py) | loads the database files into SQLite |
| [build_kg.py](build_kg.py) | builds the knowledge graph, with or without the ontology |
| [prompts.py](prompts.py) | system prompts and the context per condition |
| [run.py](run.py) | asks the questions and saves the answers |
| [score.py](score.py) | runs the model's query and compares it with the gold result |
| [kg_query.py](kg_query.py) | runs a SPARQL query in its own process, so it can time out |
| [questions.py](questions.py) | loads the questions, writes questions.md |
| [scores.py](scores.py) | the score table |
| [show_prompt.py](show_prompt.py) | prints one prompt |
| [draft_ontology.py](draft_ontology.py) | how the ontology was drafted |

## Data

The [Himalayan Database](https://www.himalayandatabase.com) (peaks, expeditions, members), loaded into SQLite as
is. `./pipeline.sh setup` downloads it; it is not part of this repo.

## Questions

26 questions in [questions.json](domains/himalaya/questions.json), readable with the expected results in
[questions.md](domains/himalaya/questions.md):

- 20 `hard` questions: coded values, data quirks, definitions, a few plain SQL questions. The model writes one
  query.
- 6 `graph` questions that follow relations over several steps. The model may run up to 5 exploratory queries
  first.

## Conditions

| Condition | Context besides the question | Model answers with |
| --- | --- | --- |
| `none` | nothing | the answer |
| `schema` | table definitions and 3 sample rows per table | SQL |
| `docs` | `schema` and [docs.md](domains/himalaya/docs.md) | SQL |
| `ontology` | `schema` and [ontology_drafted.ttl](domains/himalaya/ontology_drafted.ttl) | SQL |
| `kg_plain` | the data as an RDF graph, codes as plain numbers, no ontology | SPARQL |
| `kg` | the graph with codes linked to the ontology, and the ontology | SPARQL |

The ontology was drafted once by Sonnet from the schema and docs.md (`draft_ontology.py`) and used unchanged in the main runs.
A follow-up run (`fixed_ontology`) uses [ontology_fixed.ttl](domains/himalaya/ontology_fixed.ttl): the same ontology plus one meaning
it missed (`expid` repeats every 100 years, so it is unique only together with the year).
`python show_prompt.py CONDITION QID` prints a prompt.

## Scoring

The model's query runs on the database or graph and its result is compared with the gold result: same number of
rows, every gold column present, order and extra columns ignored, numbers rounded to 2 decimals. A wrong result
counts as a silent failure, an error or "can't answer" as a loud one.

## Running

Needs Python 3, `curl`, `unzip` and a logged-in [Claude Code](https://docs.claude.com/en/docs/claude-code).

```sh
./pipeline.sh setup    # venv, download, SQLite and both graphs
./pipeline.sh full     # all runs, see pipeline.sh
./pipeline.sh scores   # results per question set, model and condition
MIN_RUNS=3 ./pipeline.sh full   # top up to at least 3 runs per model
./pipeline.sh fixed_ontology   # follow-up: ontology and kg with ontology_fixed.ttl, results/fixed.jsonl
```

Every answer is one `claude -p` call with a custom system prompt and no tools. Runs can be resumed and stop when
the usage limit is hit. By default Haiku runs twice, Sonnet and Opus once; with `MIN_RUNS` every model gets at
least that many runs: existing answers are kept and only the missing runs are added. Set `CLAUDE_CMD` to call Claude Code some other way.
Results go to `results/`: one JSON line per answer, plus each prompt and conversation as markdown.

## Licence

MIT. The Himalayan Database is free to download from its site and not included here; our runs used
version 2.75 (December 2026). docs.md comes from the [TidyTuesday](https://github.com/rfordatascience/tidytuesday)
readmes of 2025-01-21 and 2020-09-22 (CC0).
