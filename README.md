# MATBG-SIB Policy Manuscript — Data Generation

Data generation pipeline for the revised MATBG-SIB policy manuscript.

## Scientific Premise

Twisted bilayer graphene (tBLG / MATBG) is modelled as an **interfacial charge-transfer modifier** coating on hard-carbon anodes for sodium-ion batteries (SIBs). It is **not** modelled as an active anode material.

All data are theoretical projections under conservative assumptions. No experimental prototypes exist (**TRL 2**).

## Repository Structure

```
.
├── generate_all.py          # Main data-generation script
├── requirements.txt         # Python dependencies
├── LICENSE                  # MIT License
├── .gitignore
└── data/                    # Generated outputs (not tracked by Git)
    ├── TRL_Timeline.csv
    ├── Market_Forecast.csv
    ├── TEA_Cost_Trajectories.csv
    ├── TEA_Sensitivity.csv
    ├── TIS_Scores.csv
    ├── Monte_Carlo_TIS_10000.csv
    ├── Monte_Carlo_TEA_2035_Cost.csv
    ├── Monte_Carlo_TEA_Summary.json
    ├── Technology_Comparison_Table.csv
    └── Table_S1_TIS_Scoring_Criteria.csv
```

## Quick Start

### Prerequisites

- Python ≥ 3.10

### Installation

```bash
git clone https://github.com/<your-username>/matbg-sib-data.git
cd matbg-sib-data
pip install -r requirements.txt
```

### Usage

```bash
# Default output to ./data/
python generate_all.py

# Custom output directory
python generate_all.py -o results

# Custom random seed + verbose logging
python generate_all.py -s 123 -v
```

### Command-Line Options

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output-dir` | Output directory for CSV/JSON files | `./data/` |
| `-s`, `--seed` | Random seed for Monte Carlo reproducibility | `42` |
| `-v`, `--verbose` | Enable DEBUG-level logging | off |

## Generated Outputs

| File | Description |
|------|-------------|
| `TRL_Timeline.csv` | Technology Readiness Level projections (conservative & optimistic, 2025–2035) |
| `Market_Forecast.csv` | Global SIB market forecast with tBLG niche share scenarios |
| `TEA_Cost_Trajectories.csv` | Techno-economic cost trajectories for HC-SIB vs. tBLG-coated SIB |
| `TEA_Sensitivity.csv` | Tornado-chart sensitivity parameters |
| `TIS_Scores.csv` | Technology Innovation System function scores with 95 % CI |
| `Monte_Carlo_TIS_10000.csv` | 10 000 Monte Carlo samples for TIS functions |
| `Monte_Carlo_TEA_2035_Cost.csv` | 10 000 Monte Carlo samples for 2035 system cost |
| `Monte_Carlo_TEA_Summary.json` | Summary statistics (mean, median, percentiles) |
| `Technology_Comparison_Table.csv` | Side-by-side comparison: HC-SIB vs. tBLG-SIB vs. LFP-LIB |
| `Table_S1_TIS_Scoring_Criteria.csv` | Supplementary Table S1 — TIS scoring indicators and data sources |

## Reproducibility

All Monte Carlo simulations use a fixed random seed (default `42`) via `numpy.random.default_rng()`, ensuring full reproducibility across runs.

## License

This project is licensed under the [MIT License](LICENSE).

## Citation

If you use this code or data in your work, please cite the associated manuscript:

> *[Qinyou Yang], "Policy Assessment of Twisted Bilayer Graphene as an Interfacial Modifier for Sodium-Ion Battery Anodes," Applied Energy, [2026].* (forthcoming)
