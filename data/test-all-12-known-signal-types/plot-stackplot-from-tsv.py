# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "matplotlib>=3.10.8",
#     "pandas>=3.0.2",
# ]
# ///

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd


def create_stack_plot(input_file):
    try:
        # Load the TSV file
        # Expected columns: timestamp, _, feedContext
        df = pd.read_csv(
            input_file,
            sep="\t",
            header=None,
            names=["timestamp", "ignored", "feedContext"],
        )
    except Exception as e:
        print(f"Error: Could not read file. {e}")
        sys.exit(1)

    # 1. Determine the order of feedContext by occurrence (increasingly)
    # The least frequent items will be at the start of the list (bottom of the stack)
    occurrence_counts = df["feedContext"].value_counts(ascending=False)
    ordered_categories = occurrence_counts.index.tolist()

    # 2. Prepare the data for plotting
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # Pivot the data: Rows = timestamps, Columns = feedContext, Values = count
    pivot_df = df.groupby(["timestamp", "feedContext"]).size().unstack(fill_value=0)

    # Reorder columns: least frequent to most frequent
    pivot_df = pivot_df[ordered_categories]

    # 3. Generate the Stack Plot
    plt.figure(figsize=(10, 6))

    # We transpose pivot_df.values so each category is a separate array
    plt.stackplot(pivot_df.index, pivot_df.values.T, labels=pivot_df.columns, alpha=0.8)

    # Styling the plot
    # Styling the plot with a subtitle
    # os.path.basename(input_file) extracts just the filename if a full path is provided
    file_name = os.path.basename(input_file)
    plt.title(f"Occurrence of feedContext Over Time\nFile: {file_name}")
    plt.xlabel("Timestamp")
    plt.ylabel("Total Occurrences")
    plt.xticks(rotation=45)

    # 4. Reverse the Legend Order
    # By default, stackplot labels appear in the legend in the order they were added (bottom-to-top).
    # Reversing them makes the top-most visual layer the top-most item in the legend.
    handles, labels = plt.gca().get_legend_handles_labels()
    plt.legend(
        handles[::-1],
        labels[::-1],
        loc="center",
        ncol=5 if len(labels) > 10 else 1,
        title=f"feedContext ({len(labels)})",
        fontsize="small" if len(labels) > 10 else None,
    )

    plt.tight_layout()

    # Save the output
    plt.savefig("output.png")
    print("Success: Chart saved as 'output.png'")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python generate_plot.py <data.tsv>")
    else:
        create_stack_plot(sys.argv[1])
