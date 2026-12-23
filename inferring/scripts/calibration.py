from pathlib import Path
import os

import pandas
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import ast
import os

PROJECT_ROOT = Path(__file__).resolve().parents[2]

categories = {'campaign_graph': ['campaign', 'APT', 'attack_vector', 'vulnerability'],
              'context_graph': ['APT', 'goals', 'labels', 'country', 'attack_vector', 'vulnerability']}

def tp_calculation(df, column, column_tp, column_p, threshold_tp):
    def compute_value(row):
        if isinstance(row[column], list):
            return sum(1 for x in row[column] if x >= threshold_tp)
        elif row[column_p] > 0:
            return 0
        elif row[column_p] == 0:
            return np.nan

    df[column_tp] = df.apply(compute_value, axis=1)

def calculation(df_file, categories):
    for category in categories:
        df_file[f"sim_{category}"] = df_file[f"sim_{category}"].apply(
            lambda x: ast.literal_eval(x) if pd.notna(x) else x)
        tp_calculation(df_file, f"sim_{category}", f"tp_{category}", f"p_{category}", 0.8)

def brier_score(df_file, categories):

    brier_scores = {category: 0 for category in categories}

    for category in categories:
        filtered_df = df_file.dropna(subset=[f"confidence_{category}", f"tp_{category}"])

        squared_differences = (filtered_df[f"confidence_{category}"] - filtered_df[f"tp_{category}"]) ** 2
        sum_squared_differences = squared_differences.sum()

        n = len(filtered_df)

        # Calculate the result if there are valid rows
        result = sum_squared_differences / n

        brier_scores[category] = result

    brier_scores = {category: round(brier_scores[category], 2) for category in brier_scores.keys()}

    return brier_scores


def read_file(task, mod, val_test, zero_few_shot, categories):
    path_file = f"{PROJECT_ROOT}/results/{task}/metrics/second_version/{mod}/gpt-4o-mini-2024-07-18/{val_test}"
    files = []

    if val_test == 'validation':
        i, j = 0, 0
        if mod == 'fine_tune' or (mod == 'normal' and zero_few_shot == 'zero'):
            i, j = 0, 0

        elif mod == 'normal' and zero_few_shot == 'few_shot':
            i, j = 0, 1

        df_file = pandas.read_excel(f"{path_file}/results_{i}_{j}.xlsx").drop("Unnamed: 0", axis=1)
        calculation(df_file, categories)
        files.append(df_file)

    elif val_test == 'test':

        for i in range(10):
            df_file = pandas.read_excel(f"{path_file}/results_0_3_{i}.xlsx").drop("Unnamed: 0", axis=1)
            calculation(df_file, categories)
            files.append(df_file)

    total = pd.concat(files, ignore_index=True)

    # calculation of the brier score. To do it, we do not even need to split it in bins.
    bscores = brier_score(total, categories)

    tp_list = [f'tp_{category}' for category in categories]
    sim_list = [f'sim_{category}' for category in categories]
    confidence_list = [f'confidence_{category}' for category in categories]

    cat = ['json'] + tp_list + sim_list + confidence_list

    total = total[cat]

    total.set_index('json', inplace=True)

    return total, bscores

def bins(collapsed, categories):
    averages = []
    ece_scores = {category: 0 for category in categories}

    for category in categories:
        print("Category: ", category)

        # Create the bins
        collapsed[f'binned_confidence_{category}'] = pd.qcut(collapsed[f'confidence_{category}'], q=7)

        # Get the average confidence for a bin
        average_per_bin_conf = collapsed.groupby(f'binned_confidence_{category}')[f'confidence_{category}'].mean()

        # Get the average number of correct for a bin
        collapsed[f'tp_{category}'] = collapsed[f'tp_{category}'].clip(upper=1)
        average_per_bin_correct = collapsed.groupby(f'binned_confidence_{category}')[f'tp_{category}'].mean()

        print(average_per_bin_correct)

        averages.append(pd.concat([average_per_bin_conf, average_per_bin_correct], axis=1))

        # calculation of ECE score for "category"
        bin_counts = collapsed[f'binned_confidence_{category}'].value_counts().reset_index()
        bin_counts.columns = [f'binned_confidence_{category}', 'count']

        bin_counts['prob'] = bin_counts['count'] / len(collapsed)
        bin_counts['average_conf_bin'] = average_per_bin_conf.values
        bin_counts['average_correct_bin'] = average_per_bin_correct.values

        print(bin_counts[['average_correct_bin', 'average_conf_bin', 'prob']])

        bin_counts['scores'] = (bin_counts['average_correct_bin'] - bin_counts['average_conf_bin']).abs() * bin_counts['prob']

        ece_scores[category] = bin_counts['scores'].sum().round(decimals=2)

    return averages, ece_scores

def plot_graphs(collapsed, categories, type, bscores, ylabel):
    calibration_df, ece_scores = bins(collapsed, categories)

    print("Ece scores: ", ece_scores)

    plt.rc("font", family="Helvetica")
    fig, ax = plt.subplots(1, 1, figsize=(10, 10))
    for category, calibration_data in list(zip(categories, calibration_df)):
        print("Category: ", category)
        x_values = [item for sublist in calibration_data.loc[:, [f'confidence_{category}']].values.tolist() for item in sublist][:-1]
        y_values = [item for sublist in calibration_data.loc[:, [f'tp_{category}']].values.tolist() for item in sublist][:-1]

        bar_width = 0.00001

        print(x_values, y_values)
        # Create the bar plot
        ax.scatter(x_values, y_values, color='orange', edgecolor='black', s=50) #width=bar_width)

        # Add titles and labels
        ax.set_title(f'{type} Reliability Plot', fontsize=25)
        ax.set_xlabel('P(Estimate)', fontsize=20, labelpad=3)
        #ax.set_ylabel('P(Correct)', fontsize=18)

        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.spines["top"].set_visible(False)

        # Add a diagonal dotted line from bottom left (0, 0) to top right (1, 1)
        ax.plot([0.00, 1.03], [0.00, 1], 'k--', label='Calibration line')

        ax.set_xticks(ticks=x_values, labels=[f"{x:.2f}" for x in x_values], size=15)
        ax.set_yticks(ticks=[0.00, 0.20, 0.40, 0.60, 0.80, 1.00], labels=[0.00, 0.20, 0.40, 0.60, 0.80, 1.00], size=15)

        ax.yaxis.set_ticks_position("left")

        ax.xaxis.set_ticks_position("bottom")
        ax.spines["bottom"].set_bounds(0.00, 1.03)

        ax.set_xlim(0.00, 1.05)
        ax.set_ylim(0, 1)
        # Optional: Add a legend

        if ylabel:
            fig.text(0.02, 0.5, 'P(Correct)', va='center', rotation='vertical', fontsize=20, fontweight='bold')

        fig.text(0.20, 0.80, f"ECE: {ece_scores[category]}\nBScore: {bscores[category]}",
                 va='center', rotation='horizontal', fontsize=18, fontweight='bold',
                 bbox=dict(facecolor='none', edgecolor='black', boxstyle='round,pad=0.5'))

        plt.savefig(f"{PROJECT_ROOT}/inferring/scripts/{category}_{type}.png", dpi=300)

        # Show the plot
        plt.show()

def show_data_function(total, categories, type, bscores, ylabel):
    collapsed_df = total.groupby(total.index).mean()
    collapsed_df.to_excel(f'{PROJECT_ROOT}/inferring/scripts/collapsed.xlsx')

    plot_graphs(collapsed_df, categories, type, bscores, ylabel)


if __name__ == '__main__':

    tasks = ['campaign_graph', 'context_graph']
    mods = ['normal', 'fine_tuned']
    val_tests = ['validation', 'test']
    zero_few_shots = ['zero', 'few_shot']

    # WITHOUT FINE TUNING

    # Graph retrieval

    # validation, zero-shot
    total, bscores = read_file("campaign_graph", "normal", "validation", "zero",
                               categories["campaign_graph"])
    show_data_function(total, categories["campaign_graph"][1:2], "Zero-Shot", bscores, True)

    print("Brier scores: ", bscores)


    # validation, few-shot
    total, bscores = read_file("campaign_graph", "normal", "validation", "few_shot",
                               categories["campaign_graph"])
    ece_scores = show_data_function(total, categories["campaign_graph"][1:2], "Few-Shot No Control", bscores, False)

    print("Brier scores: ", bscores)

    # test, few-shot
    total, bscores = read_file("campaign_graph", "normal", "test", "few_shot",
                               categories["campaign_graph"])
    show_data_function(total, categories["campaign_graph"][1:2], "Few-Shot Control", bscores, False)

    print("Brier scores: ", bscores)

    # WITH FINE TUNING

    # validation
    total, bscores = read_file("campaign_graph", "fine_tuned", "validation", "zero", categories["campaign_graph"])
    show_data_function(total, categories["campaign_graph"][1:2], "Fine-Tuning Training", bscores, False)

    print("Bscores: ", bscores)

    # test
    total, bscores = read_file("campaign_graph", "fine_tuned", "test", "few-shot", categories["campaign_graph"])
    show_data_function(total, categories["campaign_graph"][1:2], "Fine-Tuning Test", bscores, False)
    print("Bscores: ", bscores)

    # Graph inferring

    """
    # validation, zero-shot
    total, bscores = read_file("context_graph", "normal", "validation", "zero", categories["context_graph"][2:3])
    show_data_function(total, categories["context_graph"][2:3], "Zero-Shot", bscores, True)

    print("Brier scores: ", bscores)

    # validation, few-shot
    total, bscores = read_file("context_graph", "normal", "validation", "few_shot", categories["context_graph"][2:3])
    show_data_function(total, categories["context_graph"][2:3], "Few-Shot No Control", bscores, False)

    print("Brier scores: ", bscores)

    # test, few-shot
    total, bscores = read_file("context_graph", "normal", "test", "few_shot", categories["context_graph"][2:3])
    show_data_function(total, categories["context_graph"][2:3], "Few Shot Control", bscores, False)

    print("Brier scores: ", bscores)
    
    # Graph inferring

    # validation
    total, bscores = read_file("context_graph", "fine_tuned", "validation", "zero", categories["context_graph"][2:3])
    show_data_function(total, categories["context_graph"][2:3], "Fine-Tuning Training", bscores, False)

    print("Brier scores: ", bscores)

    # test
    total, bscores = read_file("context_graph", "fine_tuned", "test", "few-shot", categories["context_graph"][2:3])
    show_data_function(total, categories["context_graph"][2:3], "Fine-Tuning Test", bscores, False)

    print("Brier scores: ", bscores)
    """