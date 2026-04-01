#!/usr/bin/env python3
"""Generate all data outputs for the revised MATBG-SIB policy manuscript.


Scientific premise
------------------
tBLG (twisted bilayer graphene) as an interfacial charge-transfer modifier
coating on hard-carbon anodes for sodium-ion batteries (SIBs).
It is NOT modelled as an active anode material.

All data are theoretical projections under conservative assumptions.
No experimental prototypes exist (TRL 2).

Outputs
-------
- data/TRL_Timeline.csv
- data/Market_Forecast.csv
- data/TEA_Cost_Trajectories.csv
- data/TEA_Sensitivity.csv
- data/TIS_Scores.csv
- data/Monte_Carlo_TIS_10000.csv
- data/Monte_Carlo_TEA_2035_Cost.csv
- data/Monte_Carlo_TEA_Summary.json
- data/Technology_Comparison_Table.csv
- data/Table_S1_TIS_Scoring_Criteria.csv

Usage
-----
    python generate_all.py                # default output to ./data/
    python generate_all.py -o results     # custom output directory

Requirements
------------
    numpy >= 1.24
    pandas >= 2.0
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
RANDOM_SEED: int = 42
"""Random seed for reproducibility of Monte Carlo simulations."""

YEAR_START: int = 2025
YEAR_END: int = 2036  # exclusive — np.arange(2025, 2036) → 2025‥2035

MC_SIMULATIONS: int = 10_000
"""Number of Monte Carlo iterations for TIS and TEA analyses."""

LFP_REFERENCE_COST: float = 100.0
"""LFP lithium-ion battery reference system cost (USD/kWh)."""

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logger = logging.getLogger(__name__)


# ============================================================
# 1. TRL Assessment and Projected Timeline
# ============================================================
def generate_trl_timeline(output_dir: Path) -> pd.DataFrame:
    """Generate Technology Readiness Level timeline data.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV file will be saved.

    Returns
    -------
    pd.DataFrame
        DataFrame containing TRL projections for conservative and
        optimistic scenarios (2025–2035).
    """
    years = list(range(2025, 2036))
    trl_conservative = [2, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6]
    trl_optimistic = [2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7]

    df = pd.DataFrame(
        {
            "Year": years,
            "TRL_Conservative": trl_conservative,
            "TRL_Optimistic": trl_optimistic,
            "Note": [
                "Concept formulation (DFT + theory only)",
                "Concept formulation; no experimental data",
                "Initial computational screening complete",
                "Lab proof-of-concept: coated half-cell test",
                "Half-cell validation with multiple electrolytes",
                "Component validation in lab environment",
                "Full-cell prototype (pouch cell)",
                "Prototype testing under realistic conditions",
                "System validation in relevant environment",
                "System demonstrated in operational environment",
                "Pilot-line demonstration (if funded)",
            ],
        }
    )
    filepath = output_dir / "TRL_Timeline.csv"
    df.to_csv(filepath, index=False)
    logger.info("TRL Timeline saved → %s", filepath)
    return df


# ============================================================
# 2. Global SIB Market Forecast + MATBG Niche Share
# ============================================================
def generate_market_forecast(output_dir: Path) -> pd.DataFrame:
    """Generate global SIB market forecast and tBLG niche share data.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV file will be saved.

    Returns
    -------
    pd.DataFrame
        DataFrame containing market forecast values (2025–2035).
    """
    years = np.arange(YEAR_START, YEAR_END)
    sib_market = np.array(
        [1.2, 1.8, 2.5, 3.6, 5.0, 6.8, 8.2, 9.5, 10.5, 11.3, 12.0]
    )

    matbg_low = sib_market * 0.001
    matbg_mid = sib_market * 0.005
    matbg_high = sib_market * 0.02

    df = pd.DataFrame(
        {
            "Year": years,
            "Global_SIB_Market_USD_bn": sib_market,
            "tBLG_Niche_Low_USD_mn": matbg_low * 1000,
            "tBLG_Niche_Mid_USD_mn": matbg_mid * 1000,
            "tBLG_Niche_High_USD_mn": matbg_high * 1000,
        }
    )
    filepath = output_dir / "Market_Forecast.csv"
    df.to_csv(filepath, index=False)
    logger.info("Market Forecast saved → %s", filepath)
    return df


# ============================================================
# 3. TEA Cost Trajectories + Sensitivity (Tornado)
# ============================================================
def generate_tea_cost(output_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate techno-economic analysis cost trajectories and sensitivity data.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV files will be saved.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame]
        A tuple of (cost trajectory DataFrame, sensitivity DataFrame).
    """
    years = np.arange(YEAR_START, YEAR_END)
    hc_baseline = np.array([85, 78, 72, 67, 63, 60, 57, 55, 53, 51, 50])
    matbg_baseline = np.array(
        [320, 290, 260, 230, 205, 185, 170, 158, 148, 140, 135]
    )
    matbg_low = matbg_baseline * 0.75
    matbg_high = matbg_baseline * 1.25

    df_cost = pd.DataFrame(
        {
            "Year": years,
            "HC_SIB_USD_kWh": hc_baseline,
            "tBLG_SIB_Baseline_USD_kWh": matbg_baseline,
            "tBLG_SIB_Low_USD_kWh": matbg_low,
            "tBLG_SIB_High_USD_kWh": matbg_high,
        }
    )
    cost_path = output_dir / "TEA_Cost_Trajectories.csv"
    df_cost.to_csv(cost_path, index=False)

    params = [
        "Raw material price",
        "Manufacturing yield",
        "Cumulative production",
        "Learning rate",
        "CVD scale-up cost",
    ]
    impacts_neg = [-18, -15, -22, -12, -5]
    impacts_pos = [22, 18, 8, 10, 25]

    df_sens = pd.DataFrame(
        {
            "Parameter": params,
            "Cost_Decrease_Pct": impacts_neg,
            "Cost_Increase_Pct": impacts_pos,
        }
    )
    sens_path = output_dir / "TEA_Sensitivity.csv"
    df_sens.to_csv(sens_path, index=False)

    logger.info("TEA Cost Trajectories saved → %s", cost_path)
    logger.info("TEA Sensitivity saved → %s", sens_path)
    return df_cost, df_sens


# ============================================================
# 4. TIS Radar Scores + Monte Carlo TIS
# ============================================================
def generate_tis_scores(
    output_dir: Path, rng: np.random.Generator
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate Technology Innovation System (TIS) scores and Monte Carlo data.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV files will be saved.
    rng : np.random.Generator
        NumPy random number generator for reproducibility.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame]
        A tuple of (TIS scores DataFrame, Monte Carlo samples DataFrame).
    """
    categories = [
        "Knowledge development",
        "Knowledge diffusion",
        "Entrepreneurial activities",
        "Guidance of the search",
        "Market formation",
        "Resource mobilisation",
        "Legitimation",
    ]
    scores = [5.5, 3.8, 1.5, 3.0, 1.2, 2.5, 2.0]
    scores_std = [0.8, 0.6, 0.4, 0.7, 0.3, 0.5, 0.5]

    # Monte Carlo sampling for TIS functions
    mc_results: dict[str, np.ndarray] = {}
    for cat, mu, sd in zip(categories, scores, scores_std):
        samples = np.clip(rng.normal(mu, sd, MC_SIMULATIONS), 1, 7)
        mc_results[cat] = samples

    mc_df = pd.DataFrame(mc_results)
    mc_path = output_dir / "Monte_Carlo_TIS_10000.csv"
    mc_df.to_csv(mc_path, index=False)

    # Deterministic score summary with 95 % CI
    scores_low = [max(1.0, s - 1.96 * sd) for s, sd in zip(scores, scores_std)]
    scores_high = [min(7.0, s + 1.96 * sd) for s, sd in zip(scores, scores_std)]

    df_tis = pd.DataFrame(
        {
            "TIS_Function": categories,
            "Score_Mean": scores,
            "Score_StdDev": scores_std,
            "Score_95CI_Low": scores_low,
            "Score_95CI_High": scores_high,
            "Assessment_Basis": [
                "Publication count (WoS) + DFT model maturity",
                "Conference presentations + preprint activity",
                "No startups; no patents filed (Espacenet search)",
                "Limited gov. roadmap inclusion (5 jurisdictions)",
                "No market demand; no products (Crunchbase)",
                "Scattered academic funding only",
                "Low public awareness; no ISO/IEC standards",
            ],
        }
    )
    tis_path = output_dir / "TIS_Scores.csv"
    df_tis.to_csv(tis_path, index=False)

    logger.info("Monte Carlo TIS saved → %s", mc_path)
    logger.info("TIS Scores saved → %s", tis_path)
    return df_tis, mc_df


# ============================================================
# 5. Monte Carlo TEA Cost Distribution
# ============================================================
def generate_monte_carlo_tea(
    output_dir: Path, rng: np.random.Generator
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run Monte Carlo simulation for 2035 TEA cost distribution.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV and JSON files will be saved.
    rng : np.random.Generator
        NumPy random number generator for reproducibility.

    Returns
    -------
    tuple[pd.DataFrame, dict[str, Any]]
        A tuple of (full Monte Carlo DataFrame, summary statistics dict).
    """
    n = MC_SIMULATIONS

    # Cost components (USD/kWh)
    raw_material = rng.normal(40, 8, n)
    cvd_coating = rng.lognormal(np.log(35), 0.4, n)
    cell_assembly = rng.normal(25, 5, n)
    bos = rng.normal(20, 4, n)
    overhead = rng.normal(15, 3, n)

    # Learning-curve parameters
    cum_prod = rng.uniform(1, 100, n)
    learning_rate = rng.uniform(0.10, 0.20, n)
    lr_multiplier = np.clip(
        1 - learning_rate * np.log10(cum_prod + 1) / 2, 0.5, 1.0
    )

    total_cost = (
        (raw_material + cvd_coating + cell_assembly + bos + overhead)
        * lr_multiplier
    )
    total_cost = np.clip(total_cost, 50, 600)

    # Full run-level data
    df = pd.DataFrame(
        {
            "Run": np.arange(1, n + 1),
            "Raw_Material_USD_kWh": np.round(raw_material, 2),
            "CVD_Coating_USD_kWh": np.round(cvd_coating, 2),
            "Cell_Assembly_USD_kWh": np.round(cell_assembly, 2),
            "BOS_USD_kWh": np.round(bos, 2),
            "Overhead_USD_kWh": np.round(overhead, 2),
            "Cumulative_Production_GWh": np.round(cum_prod, 2),
            "Learning_Rate": np.round(learning_rate, 4),
            "LR_Multiplier": np.round(lr_multiplier, 4),
            "Total_System_Cost_USD_kWh": np.round(total_cost, 2),
        }
    )
    csv_path = output_dir / "Monte_Carlo_TEA_2035_Cost.csv"
    df.to_csv(csv_path, index=False)

    # Summary statistics
    stats: dict[str, Any] = {
        "N_simulations": n,
        "Mean_USD_kWh": round(float(np.mean(total_cost)), 1),
        "Median_USD_kWh": round(float(np.median(total_cost)), 1),
        "Std_USD_kWh": round(float(np.std(total_cost)), 1),
        "P5_USD_kWh": round(float(np.percentile(total_cost, 5)), 1),
        "P25_USD_kWh": round(float(np.percentile(total_cost, 25)), 1),
        "P75_USD_kWh": round(float(np.percentile(total_cost, 75)), 1),
        "P95_USD_kWh": round(float(np.percentile(total_cost, 95)), 1),
    }
    json_path = output_dir / "Monte_Carlo_TEA_Summary.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    logger.info("Monte Carlo TEA CSV saved → %s", csv_path)
    logger.info(
        "Monte Carlo TEA Summary saved → %s  "
        "(Mean=%.1f, P5–P95=[%.1f, %.1f])",
        json_path,
        stats["Mean_USD_kWh"],
        stats["P5_USD_kWh"],
        stats["P95_USD_kWh"],
    )
    return df, stats


# ============================================================
# 6. Technology Comparison Table
# ============================================================
def generate_comparison_table(output_dir: Path) -> pd.DataFrame:
    """Generate a side-by-side technology comparison table.

    Compares conventional hard-carbon SIB, tBLG-coated HC-SIB, and
    LFP lithium-ion battery reference across key metrics.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV file will be saved.

    Returns
    -------
    pd.DataFrame
        Comparison table as a DataFrame.
    """
    data = {
        "Metric": [
            "System cost 2025 (USD/kWh)",
            "Projected cost 2035 (USD/kWh)",
            "Reversible capacity (mAh/g)",
            "Rate performance (2C\u20135C)",
            "Cycle life (80% retention)",
            "TRL (2026)",
            "Scalability",
            "Key cost driver",
            "LCA data available",
        ],
        "Conventional_HC_SIB": [
            "~85",
            "~50",
            "250\u2013350",
            "Moderate",
            ">2000 cycles",
            "TRL 7\u20139",
            "GWh-scale production",
            "Hard-carbon precursor",
            "Yes (Peters 2016; Wickerts 2024)",
        ],
        "tBLG_Coated_HC_SIB": [
            "~320",
            "120\u2013150 (optimistic)",
            "~300 (unchanged)",
            "Potentially enhanced 2\u20135\u00d7",
            "Unknown (no data)",
            "TRL 2",
            "Lab-scale CVD only (~100 \u03bcm\u00b2)",
            "CVD growth + twist-angle control",
            "No (insufficient process data)",
        ],
        "LFP_LIB_Reference": [
            "~100",
            "~80\u201390",
            "~170 (cell level)",
            "Good",
            ">3000 cycles",
            "TRL 9 (commercial)",
            "Tens of GWh/year",
            "Lithium carbonate price",
            "Yes (extensive literature)",
        ],
    }
    df = pd.DataFrame(data)
    filepath = output_dir / "Technology_Comparison_Table.csv"
    df.to_csv(filepath, index=False)
    logger.info("Comparison Table saved → %s", filepath)
    return df


# ============================================================
# 7. Supplementary Table S1 — TIS Scoring Criteria
# ============================================================
def generate_tis_scoring_table(output_dir: Path) -> pd.DataFrame:
    """Generate TIS scoring criteria for Supplementary Table S1.

    Documents the indicators, data sources, and scoring rationale
    for each of the seven TIS functions.

    Parameters
    ----------
    output_dir : Path
        Directory where the CSV file will be saved.

    Returns
    -------
    pd.DataFrame
        TIS scoring criteria as a DataFrame.
    """
    data = {
        "TIS_Function": [
            "Knowledge development",
            "Knowledge diffusion",
            "Entrepreneurial activities",
            "Guidance of the search",
            "Market formation",
            "Resource mobilisation",
            "Legitimation",
        ],
        "Score": [5.5, 3.8, 1.5, 3.0, 1.2, 2.5, 2.0],
        "Indicator_1": [
            "WoS publications on MATBG (>2000 since 2018)",
            "Cross-disciplinary citations (physics\u2192electrochemistry)",
            "Startups incorporating tBLG for batteries",
            "Government roadmap mentions of MATBG/tBLG for energy",
            "Commercial products using tBLG coatings",
            "Dedicated funding programs for tBLG-battery R&D",
            "ISO/IEC standards for 2D materials in batteries",
        ],
        "Indicator_1_Value": [
            ">2000 papers",
            "~50 papers bridge physics-echem",
            "0 identified (Crunchbase 2026)",
            "0 of 12 reviewed roadmaps",
            "0 products",
            "0 dedicated programs identified",
            "0 published standards",
        ],
        "Indicator_2": [
            "Yu et al. 2022 Nature Chemistry (key experimental proof)",
            "Conference sessions on twistronics+energy (ACS, ECS)",
            "Patents mentioning tBLG+battery (Espacenet)",
            "Expert survey: perceived relevance (N/A - desk study)",
            "Letters of intent from battery manufacturers",
            "Total public R&D investment identified",
            "Media coverage and public awareness",
        ],
        "Indicator_2_Value": [
            "High-impact experimental validation exists",
            "~5 sessions identified (2022\u20132025)",
            "0 patents found",
            "Not conducted (limitation)",
            "0 identified",
            "<$5M globally (scattered grants)",
            "Minimal; niche academic audience only",
        ],
        "Data_Source": [
            "Web of Science (March 2026)",
            "WoS cross-citation analysis + conference programs",
            "Crunchbase + Espacenet (March 2026)",
            "Review of 12 national battery roadmaps",
            "Industry outreach (desk study)",
            "Funding database search (NIH Reporter, CORDIS, NSFC)",
            "Google News + ISO catalogue search",
        ],
    }
    df = pd.DataFrame(data)
    filepath = output_dir / "Table_S1_TIS_Scoring_Criteria.csv"
    df.to_csv(filepath, index=False)
    logger.info("Table S1 (TIS Scoring Criteria) saved → %s", filepath)
    return df


# ============================================================
# CLI + Main
# ============================================================
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments.

    Parameters
    ----------
    argv : list[str] | None
        Argument list (defaults to ``sys.argv[1:]``).

    Returns
    -------
    argparse.Namespace
        Parsed arguments with ``output_dir`` attribute.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Generate all data outputs for the MATBG-SIB policy manuscript "
            "(Applied Energy — Technology Assessment format)."
        ),
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("data"),
        help="Directory for output CSV/JSON files (default: ./data/).",
    )
    parser.add_argument(
        "-s",
        "--seed",
        type=int,
        default=RANDOM_SEED,
        help=f"Random seed for reproducibility (default: {RANDOM_SEED}).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable verbose (DEBUG-level) logging.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Entry point: generate all data files for the manuscript.

    Parameters
    ----------
    argv : list[str] | None
        Optional argument list for testing; defaults to ``sys.argv[1:]``.
    """
    args = parse_args(argv)

    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Output directory: %s", output_dir.resolve())

    # Initialise reproducible RNG
    rng = np.random.default_rng(args.seed)
    logger.info("Random seed: %d", args.seed)

    # --- Generate all data ---
    logger.info("[1/7] TRL Timeline …")
    generate_trl_timeline(output_dir)

    logger.info("[2/7] Market Forecast …")
    generate_market_forecast(output_dir)

    logger.info("[3/7] TEA Cost & Sensitivity …")
    generate_tea_cost(output_dir)

    logger.info("[4/7] TIS Scores & Monte Carlo TIS …")
    generate_tis_scores(output_dir, rng)

    logger.info("[5/7] Monte Carlo TEA Distribution …")
    generate_monte_carlo_tea(output_dir, rng)

    logger.info("[6/7] Technology Comparison Table …")
    generate_comparison_table(output_dir)

    logger.info("[7/7] TIS Scoring Criteria (Table S1) …")
    generate_tis_scoring_table(output_dir)

    # Summary
    generated_files = sorted(f.name for f in output_dir.iterdir() if f.is_file())
    logger.info(
        "All outputs generated (%d files): %s", len(generated_files), generated_files
    )


if __name__ == "__main__":
    main()
