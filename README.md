# No Need to Be a Know-It-All: Fact Checking with Shallow Knowledge

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://hub.docker.com/)
[![Build Status](https://img.shields.io/github/actions/workflow/status/factcheckerr/ShallKnow/ci.yml?branch=main)](https://github.com/factcheckerr/ShallKnow/actions)
[![Docs](https://img.shields.io/badge/docs-complete-brightgreen.svg)](#)

[![CC BY 4.0][cc-by-shield]][cc-by-link]

This repository contains the official implementation of **ShallKnow**—a framework for improving fact-checking over knowledge graphs by augmenting them with automatically extracted RDF triples ("shallow knowledge") from unstructured text.

ShallKnow enables more effective support or refutation of factual claims by increasing KG coverage with high-utility, external information.

---

## 🚀 Quick Try Shallow Knowledge Extraction

| **Step**                   | **Command / Notes**                                                               |
|----------------------------|-----------------------------------------------------------------------------------|
| 1. Clone the repo & go to triple extraction folder    | `git clone https://github.com/factcheckerr/ShallKnow.git`<br>`cd ShallKnow/` <br> `cd TripleExtraction/`<br>       |
| 2. Start Docker containers<br>(may take a few minutes to load)     | `sudo docker compose up -d`<br> |
| 3. Start LLM (Ollama) container   | 1. List running containers: <br>`sudo docker ps` <br>2. Enter Ollama container shell (<CONTAINER_ID> where IMAGE is ollama/ollama:latest):<br> `sudo docker exec -it <CONTAINER_ID> bash` <br>3. Inside container, pull and run model:<br>`ollama pull deepseek-r1:14b` `ollama run deepseek-r1:14b` <br>(Press Ctrl+D to exit the container shell) |
| 4. See logs (optional)   | `sudo docker ps`<br>`sudo docker logs <CONTAINER_ID(factchecker/nebulatp:1.1.41)>` |
| 5. Test triple extraction API  |`curl --location --request POST 'http://localhost:5000/extract'   --header 'Content-Type: application/x-www-form-urlencoded'   --data-urlencode 'query=Edith Frank was married to Otto Frank and born in Frankfurt.'   --data-urlencode 'components=triple_extraction'`  |

## 🚀 Quick Start complete pipeline

| **Step**                   | **Command / Notes**                                                               |
|----------------------------|-----------------------------------------------------------------------------------|
| Clone repo & create env    | `git clone https://github.com/factcheckerr/ShallKnow.git`<br>`cd ShallKnow`       |
|                            | `python3 -m venv venv`<br>`source venv/bin/activate`<br>`pip install -r requirements.txt` |
| Install Ollama (for LLMs)  | [Ollama download & docs](https://ollama.com/download)                             |
| Run DeepSeek LLM           | `ollama pull deepseek-r1:14b`<br>`ollama run deepseek-r1:14b`                     |
| Run Entity-Centric Paragraph Simplification         | `python scripts/wikipedia_extractor_final.py deepseek-r1:14b`                     |
| (Advanced) Triple Extraction API | See below for Docker-based API extraction and example `curl` calls         |

---

## 💻 Hardware Requirements

- **Recommended:** 64 CPU cores, 64 GB RAM, 1×NVIDIA RTX 6000 Ada GPU
- **Notes:** A GPU is required for LLM and relation extraction (Relik) components.

---

## 🔧 Installation

```bash
 git clone https://github.com/factcheckerr/ShallKnow.git
 cd ShallKnow  
 python3 -m venv venv
 source venv/bin/activate
 pip install -r requirements.txt
```

---

## 🧪 Running Experiments

### 1. Start LLM (DeepSeek) with Ollama

```bash
ollama pull deepseek-r1:14b
ollama run deepseek-r1:14b
```
(See [Ollama download](https://ollama.com/download) if needed.)

### 2. Entity-Centric Paragraph Simplification and KG Augmentation

Run the Entity-Centric Paragraph Simplification script:

```bash
python scripts/wikipedia_extractor_final.py deepseek-r1:14b
```

---

### 3 🔄 Triple Extraction API (Advanced)

To extract new triples from unstructured text via API:

```bash
cd TripleExtraction
sudo docker compose up
```
Then, run DeepSeek in the Ollama container:
```bash
sudo docker ps  # Find the Ollama container ID
sudo docker exec -it <container_id> bash
# Inside the container:
ollama pull deepseek-r1:14b
ollama run deepseek-r1:14b
```

### Calling the Triple Extraction API

- **For a folder of preprocessed articles:**
  ```bash
  curl --location --request POST 'http://localhost:5000/dextract' \
    --header 'Content-Type: application/x-www-form-urlencoded' \
    --data-urlencode 'query=folder:/your/path/to/preprocessed_folder' \
    --data-urlencode 'components=triple_extraction'
  ```

- **For a single sentence or paragraph:**
  ```bash
  curl --location --request POST 'http://localhost:5000/extract' \
    --header 'Content-Type: application/x-www-form-urlencoded' \
    --data-urlencode 'query=Edith Frank was married to Otto Frank and born in Frankfurt.' \
    --data-urlencode 'components=triple_extraction'
  ```

**Note:** Use `dextract` for batch/folder processing or `extract` for a single text input.

**Example output:**
![Overview](utils/triples_extraction.png)

### 3 Alternate approach
Alternatively, use the script:
```bash
python scripts/extract_triples.py
```
Adjust the API endpoint in the script if needed (default: `http://localhost:5000/extract`).

---

## 📊 Output Stats

A snapshot of the top properties in our extracted triples:

| Property         | Count    |
|------------------|----------|
| wdt:P17          | 21,143   |
| wdt:P276         | 8,028    |
|------------------|----------|
| P-Located_in     | 1,407    |
| P-Nationality    | 844      |
|------------------|----------|

Full CSVs and charts are available in `/Prediction_files_and_AUROC_graphs`.

---


## 📚 Additional Resources

### Datasets

All datasets are provided on [Zenodo](https://zenodo.org/records/15390036).

### Supporting Tools

- [KnowledgeStream](https://github.com/saschaTrippel/knowledgestream): Path-based plausibility scoring for RDF triples
- [FAVEL](https://github.com/dice-group/favel): Benchmark fact-checking evaluation platform
- [GERBIL](https://gerbil-kbc.aksw.org/gerbil/config): Standardized benchmarking of KG tasks

---


---

## 🏆 Reproducing Results for Competing Approaches

To reproduce results for all fact-validation approaches over large knowledge graphs, we provide an updated version of the [Kstream-Graph-Transformer](https://github.com/factcheckerr/knowledgestream-graph-transformer) project. This tool transforms your KG for compatibility with large-scale path-based evaluation frameworks.

**Before you begin:**
- Download the latest Wikidata RDF dump.
- Append the extracted triples (G* or G** or both) provided in the `/Assertions` folder to the Wikidata dump.
- Specify the location of the combined KG file in the main configuration of the Kstream-Graph-Transformer project.

After transforming the KG, you can use [FAVEL](https://github.com/dice-group/favel) together with [KnowledgeStream](https://github.com/saschaTrippel/knowledgestream) to run and evaluate the following baseline approaches:

- **Katz** (`katz`)
- **PathEnt** (`pathent`)
- **SimRank** (`simrank`)
- **Adamic Adar** (`adamic_adar`)
- **Jaccard** (`jaccard`)
- **Degree Product** (`degree_product`)
- **PredPath** (`predpath`)
- **PRA** (`pra`)

For step-by-step instructions, refer to the documentation in each individual repository. The combination of these tools allows for reproducible evaluation and benchmarking in line with the results reported in our paper.

Note: For **COPAAL**, please refer to the [COPAAL documentation](https://github.com/dice-group/COPAAL) for instructions on setting the KG as endpoint and running the approach.

---



## 📜 Citation

If you use ShallKnow in your research, please cite:

```bibtex
@inproceedings{10.1007/978-3-032-25156-5_23,
author = {Qudus, Umair and Pokharel, Neha and R\"{o}der, Michael and Ngomo, Axel-Cyrille Ngonga},
title = {No Need to&nbsp;Be a&nbsp;Know-It-All: Fact Checking with&nbsp;Shallow Knowledge},
year = {2026},
isbn = {978-3-032-25155-8},
publisher = {Springer-Verlag},
address = {Berlin, Heidelberg},
url = {https://doi.org/10.1007/978-3-032-25156-5_23},
doi = {10.1007/978-3-032-25156-5_23},
booktitle = {The Semantic Web: 23rd European Semantic Web Conference, ESWC 2026, Dubrovnik, Croatia, May 10–14, 2026, Proceedings, Part I},
pages = {436–456},
numpages = {21},
keywords = {Automatic fact checking, Shallow knowledge, Information extraction, Open Information extraction, Knowledge graphs},
location = {Dubrovnik, Croatia}
}
```
---

## 🙏 Acknowledgements

This work is part of a project that has received funding from the German Federal Ministry of Education and Research (BMBF) within the project NEBULA (13N16364),
the Ministry of Culture and Science of North Rhine-Westphalia (MKW NRW) within the project SAIL (NW21-059D), and the German Federal Ministry of Research, Technology and Space (BMFTR) within the project KI-Akademie OWL under the grant no 16IS24057B and project Learn2RAG under the grant no. 01MK250104.

---
---

## 🤝 Contributing and Support

We welcome pull requests and issue reports! For questions and further contributions, please [open an issue](https://github.com/factcheckerr/ShallKnow/issues).



## License
[![CC BY 4.0][cc-by-shield]][cc-by-link]

This project is licensed under the [Creative Commons Attribution 4.0 International License][cc-by-link].

[cc-by-shield]: https://licensebuttons.net/l/by/4.0/88x31.png
[cc-by-link]: https://creativecommons.org/licenses/by/4.0/
