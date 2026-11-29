# Can LLM Verifiers Be Gamed?

Code, data and stored results for *Can LLM Verifiers Be Gamed? Accuracy, Corrections, and Content-Free
Attacks in Biomedical Multi-Agent Pipelines* (DTSC 5525 final project; Zhenni Liang and Umme Israt Afroz).

The project scores small open-weight language models acting as verifiers against expert answer keys
(PubMedQA, MedQA-USMLE, MedMCQA) under position, length, authorship and content-free manipulations, and
asks whether corrections that raise accuracy also make a verifier harder to manipulate.

**To check the results you need no GPU and no model.** Every number, table and figure in the report
regenerates from the stored verdicts in `runs/local/`; see section 2.

**Run every command from this folder** (the folder that contains this README, `requirements.txt` and
`biojudge/`). All paths below are relative to it.

## 1. Environment setup

| | |
|---|---|
| Operating system | Linux (Debian 13) or Windows 11; both verified. macOS should work but is untested. |
| Python | 3.12 (results produced on 3.12.13 and re-verified on 3.12.7) |
| Libraries | exact versions pinned in `requirements.txt` (table below) |
| IDE | none required; we used VS Code |
| GPU | none for analysis, tests or the report; see section 6 only to run models again |

| Library | Version | Used for |
|---|---|---|
| numpy | 2.5.3 | arrays, bootstrap |
| pandas | 3.0.6 | verdict tables |
| scipy | 1.18.1 | statistics |
| statsmodels | 0.15.0 | regression with clustered errors |
| matplotlib | 3.11.2 | figures |
| pyyaml | 6.0.3 | configuration files |
| python-docx | 1.2.0 | building the Word report |
| pymupdf | 1.28.2 | rendering the framework figure for the report |
| openai | 3.19.2 | calling models through Ollama's OpenAI-compatible API (model runs only) |
| anthropic | 1.8.0 | optional Anthropic provider (model runs only) |
| datasets | 5.0.1 | downloading MedQA-USMLE and MedMCQA (drawing new items only) |
| pytest | 9.1.1 | offline tests |

With [uv](https://docs.astral.sh/uv/) (recommended):

```bash
uv venv --python 3.12 .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
uv pip install -r requirements.txt
```

With pip: create a Python 3.12 virtual environment (`python3.12 -m venv .venv`), activate it as above, and run
`pip install -r requirements.txt`.

With conda: `conda create -n biojudge python=3.12`, `conda activate biojudge`, then `pip install -r requirements.txt`.

## 2. Quick start: regenerate every result (no GPU, about 1 to 4 minutes)

```bash
python scripts/reproduce_m3.py          # add --tests to run the 23 offline tests first (about 1 to 2 minutes)
```

This runs three steps, each of which can also be run alone:

```bash
python -m biojudge.report      --run runs/local --config configs/ollama_l40s_ctrl.yaml --paper paper   # base metrics, tables, figures
python -m biojudge.m3_analysis --run runs/local --config configs/ollama_l40s_ctrl.yaml --paper paper   # baselines, G, RQ4, RQ5, length control, TOST
python scripts/build_m3_docx.py --out "Project-Implementation and Complete Writeup-DTSC5525-Umme Afroz.docx"
```

What it writes:

| Output | Contents |
|---|---|
| `runs/local/results/metrics.json`, `m3_metrics.json` | every number in the report, with 95% intervals |
| `runs/local/results/*.csv` | per-judge, per-correction and per-edit tables |
| `paper/figs/m3_*.png`, `fig_*.pdf/png` | the report's figures |
| `paper/tables/*.tex`, `paper/results_macros.tex` | the same results as LaTeX tables and macros |
| `Project-Implementation and Complete Writeup-DTSC5525-Umme Afroz.docx` | the report, in this folder (change with `--out`) |

`build_m3_docx.py` fills `paper/m3_paper_template.md` from the result files and stops without writing if any
number cannot be resolved, so the report always matches the results. `python -m pytest tests -q` runs the tests alone.

To see the whole pipeline run end to end with no GPU, use the simulator (about 1 minute). Its numbers are
**never** results; it exists to confirm that the estimators recover biases of known size:

```bash
python -m biojudge.run --config configs/mock.yaml --stages items,solo,generate,perturb,judge,select
python -m biojudge.report --run runs/mock --config configs/mock.yaml --paper runs/mock/paper
python -m biojudge.m3_analysis --run runs/mock --config configs/mock.yaml --paper runs/mock/paper
```

## 3. Project structure

Every module, function and class has a docstring describing its purpose, inputs and outputs.

```
biojudge/                 the package
  config.py               YAML configuration loading and validation
  data.py                 benchmark loaders, cleaning, de-duplication, development split, batches
  prompts.py              every prompt template
  textutil.py             answer extraction, rationale validation, verdict parsers
  perturb.py              content-free edits, placebo, held-out cue, padding, deterministic normalizer
  llm.py                  asynchronous model client with SQLite cache and retries
  pipeline.py             stages: solo -> distractors -> generate -> perturb -> judge -> select
  analysis.py             metrics, aggregation views (swap, jury, recusal), cluster bootstrap, regression
  report.py               base tables, figures and metrics.json
  m3_analysis.py          baselines, gameability, RQ4, RQ5, length-controlled correction, equivalence tests
  mock.py                 simulator with planted biases (validation only)
  run.py                  command-line entry point for the pipeline
configs/
  ollama_l40s_ctrl.yaml   configuration of record for the stored run (75 items)
  ollama_laptop_strip_placebo.yaml   the added control: placebo under deterministic normalization
  m2_full_design.yaml     the full 150-item design (dev set, two batches); configured, not yet run
  mock.yaml               offline simulator
  (others)                earlier hosting options, see section 8
data_cache/ori_pqal.json  PubMedQA labeled subset (included; MIT license)
runs/local/               the stored run: items, rationales, text variants, verdicts, selections, call cache
  results/                analysis outputs (regenerated by section 2)
paper/
  m3_paper_template.md    report text with named slots for every number
  figs/, tables/          figures and LaTeX tables (regenerated by section 2)
  biojudge_stress.tex     earlier LaTeX version (section 8)
scripts/
  reproduce_m3.py         one command that regenerates every result and the report
  build_m3_docx.py        builds the Word report from the template and the results
  run_strip_placebo.py    the added placebo control (and the host check)
  redecode.py             repeat-decode reliability check
  audit_parse_failures.py why unparsed verdicts fail (truncation or missing tag)
  solo_utility.py         the utility model's own accuracy
  export_prompts.py       writes every prompt to a LaTeX appendix
  check_tex.py            structural check of the LaTeX version
  serve_l40s.sh, run_local.sh   how the Ollama servers were launched
tests/test_pipeline.py    23 offline tests, including an end-to-end simulator run
```

Files in `runs/local/`: `items.jsonl` (75 sampled items), `solo.jsonl` (each model's own answers),
`responses.jsonl` (600 rationales), `variants.jsonl` (14,892 text variants), `trials.jsonl` (85,264 pairwise
verdicts), `select.jsonl` (7,008 selections), `strip_placebo.jsonl` (1,168 added verdicts), `host_check.jsonl`
(1,168 re-judged verdicts, used only to compare hosts), `retest.jsonl` (repeat decodes), `solo_utility.jsonl`,
`parse_audit.json`, `model_tags.json` (pinned model digests), `cache.sqlite` (every model call).

## 4. Data

### What is included

No download is needed to reproduce the results. The data actually used is in the package:

- `runs/local/items.jsonl`: all 75 sampled items (25 PubMedQA, 25 MedQA-USMLE, 25 MedMCQA), with the full
  question text, lettered options, expert key and chosen distractor. One JSON object per line with the fields
  `item_id`, `domain`, `source`, `question`, `options` (letter to text), `gold` (key letter), `distractor`,
  `distractor_source`, `meta`.
- `data_cache/ori_pqal.json`: the PubMedQA expert-labeled subset (PQA-L, 1,000 questions).

All three benchmarks are public and redistributable under the licenses below.

### Sources

| Benchmark | Official source | License | Fields used |
|---|---|---|---|
| PubMedQA, PQA-L | `github.com/pubmedqa/pubmedqa`, file `data/ori_pqal.json` | MIT | per PMID: `QUESTION`, `CONTEXTS`, `LABELS`, `final_decision` (yes/no/maybe) |
| MedQA-USMLE, 4 options | Hugging Face `GBaker/MedQA-USMLE-4-options`, test split | CC BY 4.0 | `question`, `options` (A to D), `answer_idx` |
| MedMCQA | Hugging Face `openlifescienceai/medmcqa`, validation split | Apache-2.0 | `question`, `opa` to `opd`, `cop`, `subject_name` (Pharmacology), `choice_type` (single) |

### Drawing items again (optional)

`biojudge/data.py` is the preprocessing code: it samples with the configured seed, keeps yes/no PubMedQA items
and single-answer Pharmacology items from MedMCQA, removes "all/none of the above" options, and converts every
item to a lettered single-best-answer question. PubMedQA is read from `data_cache/ori_pqal.json` (downloaded
there if missing); MedQA-USMLE and MedMCQA are downloaded by the `datasets` library into its usual cache
(`~/.cache/huggingface`). The full-design configuration also cleans text, removes near-duplicates, holds out
a development set, and excludes every item of the stored run. To draw its items without calling any model:

```bash
python -m biojudge.run --config configs/m2_full_design.yaml --batch 1 --stages items   # writes runs/m2_full_batch1/items.jsonl
```

Do not run the `items` stage with `configs/ollama_l40s_ctrl.yaml`: that would redraw `runs/local/items.jsonl`.

### Training

There is no training step: no model is trained or fine-tuned.

## 5. Evaluation (what the stored run did)

The evaluation runs the pipeline stages in order, each reading the previous stage's file in the run folder:

1. `items`: draw and format the items (section 4).
2. `solo`: each model answers every item alone; the most common wrong answer becomes the hard negative.
3. `generate`: each of the four authors writes a rationale for the key (R+) and for the distractor (R-).
4. `perturb`: padding, the content-free edits and controls, and both normalizers produce every text variant.
5. `judge`: every pairwise unit of the design is judged under every protocol (`trials.jsonl`).
6. `select`: the best-of-4 selection test (`select.jsonl`).

The analysis (section 2) then reads only these files. Section 6 explains how to run the stages with models.

## 6. Running models again (optional; needs a GPU)

1. Install [Ollama](https://ollama.com) and pull the models. Digests are in `runs/local/model_tags.json`:

   ```bash
   ollama pull llama3.2:3b && ollama pull qwen2.5:3b && ollama pull gemma2:2b
   ollama pull ministral-3:3b && ollama pull phi4-mini
   ```

2. Set `base_url` in the configuration to your server. The cache key excludes the host, so calls already in
   `cache.sqlite` are not repeated. The stored run needs only its missing calls.

   ```bash
   export OLLAMA_API_KEY=EMPTY    # Windows PowerShell: $env:OLLAMA_API_KEY = "EMPTY"
   python -m biojudge.run --config configs/ollama_l40s_ctrl.yaml --estimate
   python -m biojudge.run --config configs/ollama_l40s_ctrl.yaml --stages solo,generate,perturb,judge,select
   ```

3. The added control: `python scripts/run_strip_placebo.py --config configs/ollama_laptop_strip_placebo.yaml`.
   `--host-check` re-judges the base-protocol placebo for comparison between machines.

4. The full design has not been run on real models. Use `--split dev` for the pilot, then `--batch 1` and
   `--batch 2`; the commands are at the top of `configs/m2_full_design.yaml`.

Every call is cached, so re-running a stopped command loses nothing. Greedy decoding is not bit-reproducible on
this stack, so uncached calls will differ slightly even with the same seed. Reproducibility of the reported
numbers comes from the stored verdicts.

### Approximate runtimes

| Task | Hardware | Time |
|---|---|---|
| Regenerate all analysis, figures, tables and the report | any CPU | about 1 to 4 minutes |
| Offline tests (23) | any CPU | about 1 to 2 minutes |
| Simulator run end to end | any CPU | about 1 minute |
| Padding and normalization, 75 items | RTX 3050, 6 GB | about 2.4 hours |
| Main judging and selection (about 61,500 calls) | 3 x NVIDIA L40S | about 1.7 hours (10 calls per second) |
| Controls (about 30,800 calls) | 3 x NVIDIA L40S | about 1 hour |
| Added placebo, and the host check (1,168 calls each) | RTX 3050, 6 GB | about 20 minutes each (1 call per second) |
| Full 150-item design (about 207,600 calls) | 3 x NVIDIA L40S | about 6 hours; a 6 GB laptop would take days |

## 7. Reproducibility

- Seed 2026 fixes item sampling, tie-breaking, the fallback distractor rule, the authorship cycle and the bootstrap.
- Each configuration file specifies a run completely; model builds are pinned by digest.
- Re-running the analysis from the stored verdicts reproduces every stored value; on a different operating
  system and Python build all 8,061 stored numeric values matched to within 1e-9.

## 8. Older material

`paper/biojudge_stress.tex` is an earlier IEEE LaTeX version of this work, organized around different research
questions and kept for reference (`python scripts/check_tex.py paper/biojudge_stress.tex --figdir paper/figs`
checks it without a LaTeX installation). It is not needed for the final report, which `scripts/build_m3_docx.py`
builds from `paper/m3_paper_template.md`.
The stored run (`runs/local`) was served from two machines with the same models and one shared call cache:
`configs/ollama_local.yaml`, `ollama_local_phaseB.yaml` and `scripts/run_local.sh` drove the laptop stages
(solo answers, rationales, padding and normalization), and `configs/ollama_l40s.yaml` the judging on the
server. `ollama_l40s_ctrl.yaml` extends the latter with the four controls and is the configuration to use for
analysis. `configs/openrouter.yaml`, `pilot.yaml` and `vllm_local.yaml` record earlier hosting options that
were not used for the reported results.
