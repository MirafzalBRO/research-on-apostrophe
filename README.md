# Uzbek apostrophe variation and LLM answers

Technical materials for the study **Does the apostrophe matter? Uzbek oʻ/gʻ spelling and the answers of a large language model**.

## Read the study

- [Paper](manuscript/build/manuscript.pdf)
- [Technical supplement](manuscript/build/supplement.pdf)
- [Research-fair edition](manuscript/build/competition.pdf)
- [Protocol](docs/proposal.md), [decision log](docs/decisions.md), [reanalysis plan](docs/reanalysis_plan.md)
- [References](docs/literature/references.md) and [literature review](docs/literature/review.md)

## Inspect the evidence

- [Main experiment](experiments/belebele/README.md) and [results](experiments/belebele/RESULTS.md)
- [Original model outputs and environment logs](experiments/belebele/outputs/run_d034ebb/)
- [Pilot](experiments/pilot/README.md), including the earlier runs
- [Annotation files](experiments/annotation/README.md) and [validation status](experiments/annotation/VALIDATION.md)
- [Analysis scripts and results](analysis/README.md)

The study evaluates Qwen2.5-7B-Instruct on 900 Uzbek Belebele questions. The recorded results concern this model and task. Native-speaker validation of the machine labels remains outstanding.

## Reproduce the recorded analysis

Use Python and a POSIX environment with Make (for example Linux or WSL). Run from the repository root:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-analysis.txt
make inputs
make original
make reanalysis
make test
make verify
```

`make paper` additionally requires pandoc, Node.js, the Playwright npm package and its Chromium browser. The build script must be able to resolve the Playwright package. Third-party datasets and model weights are downloaded separately at their recorded revisions; they are not included in this package.

## Run new model experiments

- [Main Colab notebook](experiments/belebele/belebele_colab.ipynb)
- [Pilot Colab notebook](experiments/pilot/pilot_colab.ipynb)

Before running either notebook, set `REPOSITORY_URL` and `CODE_REVISION` to the new repository and its full commit SHA. New results go to separate Colab folders. Existing recorded outputs are preserved. See [migration notes](MIGRATION.md).

## Provenance and licences

Contribution and tool-use details are provided separately with the submission.

[Licences](LICENSES.md) · [Citation metadata](CITATION.cff) · [Source history and changes](MIGRATION.md)