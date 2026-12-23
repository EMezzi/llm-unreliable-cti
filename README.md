# Large Language Models are Unreliable for Cyber Threat Intelligence

<p align="center">
  <img src="methodology.png" alt="Evaluation methodology: zero-shot, few-shot, fine-tuning, confidence interval calculation and calibration analysis, for information extraction and information generation" width="100%">
</p>

Code and ground-truth graphs for the paper *Large Language Models are Unreliable for Cyber Threat Intelligence*.

The project evaluates LLMs on Cyber Threat Intelligence (CTI) tasks and measures how accurate, consistent and well calibrated their answers are.

## Evaluation methodology

The figure above shows the evaluation, which covers two tasks: **information extraction** from CTI reports (orange) and **information generation** about Advanced Persistent Threats, or APTs (green). Both go through the same five steps:

1. **Zero-shot:** the models receive only the instructions.
2. **Few-shot:** the prompt also includes examples.
3. **Fine-tuning:** the models are fine-tuned on the task.
4. **Confidence intervals:** the test is repeated, and precision, recall and F1 are reported as intervals. This shows how consistent the models are.
5. **Calibration analysis:** the Expected Calibration Error (ECE) and Brier score measure whether the models' confidence matches how often they are correct.

## Tasks

| Task | Input | Output |
|---|---|---|
| **Campaign graph** (information extraction) | The text of a CTI report | Campaign, APT, attack vectors, vulnerabilities and their relations |
| **Context graph** (information generation) | An APT's name and description | Goals, labels, country, attack vectors, vulnerabilities and their relations |

The experiments use GPT-4o, Gemini and Mistral.

### Information extraction: campaign graph

Given a CTI report, the model extracts the attack campaign it describes: who carried it out, when it started, which vulnerabilities it targeted and which attack vectors it used.

<p align="center">
  <img src="campaign_graph.png" alt="Example campaign graph: an APT41 campaign from 10/2020 linked to APT41, drive-by compromise, CVE-2017-8759 and CVE-2017-0144" width="60%">
</p>

### Information generation: context graph

Given an APT's name and a short description, the model generates what it knows about the group: its country, goals, type (label), attack vectors and exploited vulnerabilities. No report is provided, so the answer depends on the model's own knowledge.

<p align="center">
  <img src="apt_graph.png" alt="Example context graph: APT41 linked to China, espionage, state actor, drive-by compromise and CVE-2017-0144" width="60%">
</p>

## Repository structure

| Folder | Contents |
|---|---|
| `datasets/` | Ground-truth graphs (`campaign_graph/` and `context_graph/`) and a script that computes statistics on related CTI datasets |
| `data_preprocessing/` | PDF-to-JSON conversion and cleaning of ground truth and model output |
| `fine_tuning/` | Preparation of fine-tuning data for each provider |
| `inferring/` | Prompts, model queries, graph alignment, validation, test, convergence and calibration scripts |
| `results/` | Code that computes the metrics |
| `neo4j_db/` | Neo4j dump, raw CSV data and loading scripts ([README](neo4j_db/README.md)) |
| `data_analysis/` | MATLAB analysis of APT campaigns and update strategies ([README](data_analysis/README.md)) |
| `miscellaneous/` | Shared helper functions and consistency checks |
| `visualization.py` | Plots of the performance confidence intervals |

## Setup

Use Python 3.10:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then fill in `.env` with your own credentials. The `*_endpoint_id`, `openai_*_model` and `mistral_*_model` variables must point to models that your accounts can use.

## Running the code

Scripts locate their files from the project root, so no paths need editing. Some import modules from other folders, so add the project root to `PYTHONPATH`:

```bash
export PYTHONPATH="$(pwd)"
python inferring/scripts/model_validation.py
```

| Script | Purpose |
|---|---|
| `inferring/scripts/model_validation.py` | Metrics on the validation set |
| `inferring/scripts/model_test.py` | Metrics over repeated runs on the test set, with bootstrapped confidence intervals |
| `inferring/scripts/convergence.py` | Convergence plots for the number of repetitions |
| `inferring/scripts/calibration.py` | Calibration plots and Brier scores |

- In the validation and test scripts, set `choice` to `campaign` or `context`. `convergence.py` and `calibration.py` need outputs from earlier steps.
- Querying the models calls paid APIs.
- Some steps ask for confirmation before replacing an existing output folder. Back up the results you want to keep.

## Acknowledgements

This work builds on the open-access *Advanced Persistent Threats (APTs) campaigns database* by Giorgio Di Tizio, Michele Armellini and Fabio Massacci ([GitHub](https://github.com/giorgioditizio/APTs-database), [Zenodo](https://doi.org/10.5281/zenodo.7357568)). The contents of `data_analysis/` and most of `neo4j_db/` come from that repository and are distributed under its [MIT License](third_party_licenses/APTs-database-LICENSE.txt).

The database is described in:

> G. Di Tizio, M. Armellini and F. Massacci, "Software Updates Strategies: A Quantitative Evaluation Against Advanced Persistent Threats," *IEEE Transactions on Software Engineering*, vol. 49, no. 3, pp. 1359–1373, 2023. [doi:10.1109/TSE.2022.3176674](https://doi.org/10.1109/TSE.2022.3176674)

## Citation

If you use this work, please cite the paper *Large Language Models are Unreliable for Cyber Threat Intelligence*.

```bibtex
@inproceedings{mezzi2025large,
  title={Large language models are unreliable for cyber threat intelligence},
  author={Mezzi, Emanuele and Massacci, Fabio and Tuma, Katja},
  booktitle={International Conference on Availability, Reliability and Security},
  pages={343--364},
  year={2025},
  organization={Springer}
}
```

## License

This project is released under the [MIT License](LICENSE). Material from the APTs campaigns database remains under [its own MIT License](third_party_licenses/APTs-database-LICENSE.txt).
