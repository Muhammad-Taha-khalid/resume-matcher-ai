# Resume Matcher AI

A learning project for building a resume and job matching pipeline. Week 1 starts with a deterministic synthetic dataset generator.

## Project structure

```text
resume-matcher-ai/
├── src/
│   └── matcher/
│       ├── __init__.py
│       ├── data_gen.py
│       ├── taxonomy/
│       ├── ranking/
│       ├── safety/
│       └── api/
├── tests/
│   └── test_data_gen.py
├── data/
│   └── synthetic/
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
└── README.md
```

## Setup

1. Open this folder in Visual Studio Code.
2. Create and activate a virtual environment, then install dependencies:

   ```bash
   python -m venv .venv
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Generate the data and run tests:

   ```bash
   python src/matcher/data_gen.py
   pytest -v
   ```

## Expected dataset sizes

The generator creates:

* 300 synthetic candidates
* 60 synthetic job postings
* 1,200 unique candidate and job application outcomes

The JSON Lines files are written to `data/synthetic/`.

## Reproducibility

The generator uses a local random number generator with a fixed seed. Calling `generate_dataset(seed=42)` twice returns equal Python data structures. The tests check repeatability, record counts, unique application pairs, and the six month timestamp window.

## Data note

All records are synthetic and are not real candidate or employer information. The data is for development and testing only.
