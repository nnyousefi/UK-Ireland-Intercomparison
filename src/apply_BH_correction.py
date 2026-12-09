import os
import pandas as pd
from statsmodels.stats.multitest import multipletests

def main():
    # Set desired taxa
    taxa = ["Betu", "Poac"]

    # Set test types
    test_types = ["pearson", "spearman"]

    # Set list of metrics
    metrics = ["APIn", "duration", "high_days", "start_DOY", "end_DOY"]

    all_results = []

    # For each taxon, metric and statistical test
    for taxon in taxa:
        for metric in metrics:
            for test in test_types:

                # Access specific file
                file_path = f"data/processed/analysis/synchrony/{test}/{taxon}_{metric}_detailed_{test}.csv"

                # Read file
                data = pd.read_csv(file_path)

                # Create new column for metric
                data["metric"] = metric

                # Append to all_results list
                all_results.append(data)

    # Combine all Pearson and Spearman results into one dataframe
    all_results = pd.concat(all_results, ignore_index=True)

    # Apply BH correction to all p-values together
    reject, q_values, _, _ = multipletests(
        all_results["p_value"],
        alpha=0.05,
        method="fdr_bh"
    )

    # Add the BH-adjusted p-values (q-values)
    all_results["q_value"] = q_values

    # Add significance columns using ≤ 0.05
    all_results["p_significant"] = all_results["p_value"] <= 0.05
    all_results["q_significant"] = all_results["q_value"] <= 0.05

    # Put Pearson and Spearman correlation coefficients into one column
    all_results["correlation coefficient"] = all_results[
        "correlation coefficient"
    ].fillna(all_results["correlation"])

    # Round correlation coefficients to 2 decimal places
    all_results["correlation coefficient"] = all_results[
        "correlation coefficient"
    ].round(2)

    # Keep only the columns wanted in final tables
    columns_to_keep = [
        "taxon",
        "metric",
        "site_1",
        "site_2",
        "method",
        "correlation coefficient",
        "correlation strength",
        "correlation direction",
        "p_value",
        "p_significant",
        "q_value",
        "q_significant"
    ]

    all_results = all_results[columns_to_keep]

    # Create output folder
    output_directory = "data/processed/analysis/synchrony/BH_adjusted"
    os.makedirs(output_directory, exist_ok=True)

    # Save one table for each metric
    for metric in metrics:
        metric_data = all_results[
            all_results["metric"] == metric
        ]

        output_path = f"{output_directory}/{metric}_q_values.csv"

        metric_data.to_csv(output_path, index=False)


if __name__ == "__main__":
    main()