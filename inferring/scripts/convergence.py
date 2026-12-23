from pathlib import Path
import pickle as pk
import pandas as pd
import json
import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

mods = ["normal"]
models = ["gpt-4o-mini-2024-07-18", "gemini", "mistral"]
limits = [2, 3, 4, 5, 6, 7, 8, 9, 10]

def plot_graphs(data_original, categories, task, metric, limit):
    colors = ["orange", "olive", "darkmagenta", "deepskyblue", "coral"]
    linewidths = [5, 5, 5, 5, 5]

    print("Task: ", task)

    data_to_plot = {}
    for mod in mods:
        data_to_plot[mod] = {}
        for model in models:
            data_to_plot[mod][model] = []
            for lim in limits:
                data_to_plot[mod][model].append(data_original[mod][model][lim])

    data = {}
    for mod in mods:
        data[mod] = {}
        for model in models:
            data[mod][model] = {}
            for category in categories:
                data[mod][model][category] = []
                for result in data_to_plot[mod][model]:
                    data[mod][model][category].append(round((result[category][metric]['upper'] - result[category][metric]['lower']), 2))

    for mod in mods:
        print("Mod: ", mod)
        plt.rc("font", family="Helvetica")
        fig, ax = plt.subplots(1, 3, figsize=(22, 6))
        title_metric = None
        if metric == 'pr':
            title_metric = 'Precision'
        elif metric == 'rec':
            title_metric = 'Recall'
        fig.suptitle(f'Information {task} {title_metric} Convergence', fontsize=18)
        for i, model in enumerate(models):
            print("Model: ", model)
            #ax.set_title(f"Convergence Graph for {model} for {task}")

            ax[i].set_xlabel("# re-prompts", fontsize=16)
            #ax[i].set_ylabel("Interval width")
            ax[i].set_ylim(-0.001, limit)

            if model == 'gpt-4o-mini-2024-07-18':
                ax[i].set_title("gpt4o-mini", fontsize=16)
            else:
                ax[i].set_title(f"{model}", fontsize=16)

            ax[i].spines["right"].set_visible(False)
            ax[i].spines["left"].set_visible(False)
            ax[i].spines["top"].set_visible(False)

            ax[i].yaxis.set_ticks_position("left")
            ax[i].xaxis.set_ticks_position("bottom")
            ax[i].spines["bottom"].set_bounds(min(limits), max(limits))

            for j, category in enumerate(categories):
                ax[i].plot(limits, np.array(data[mod][model][category]) + np.full(len(data[mod][model][category]), j/10000), color=colors[j], label=category, linewidth=2, linestyle='--')
                ax[i].legend()

            # plt.legend()
        fig.text(0.08, 0.5, f'$\Delta$ {metric}', va='center', rotation='vertical', fontsize=16,  fontweight='bold')
        plt.savefig(f"{PROJECT_ROOT}/results/convergence/{task}_{metric}.png", dpi=300)
        plt.show()




if __name__ == '__main__':

    categories_campaign = ['campaign', 'APT', 'vulnerability', 'vector']
    convergence_campaign = pd.read_pickle(f"{PROJECT_ROOT}/inferring/scripts/convergence_campaign.pk")
    plot_graphs(convergence_campaign, categories_campaign, "Extraction", 'rec', 0.03)
    plot_graphs(convergence_campaign, categories_campaign, "Extraction", 'pr', 0.03)

    categories_context = ['country', 'goals', 'labels', 'vulnerability', 'vector']
    convergence_context = pd.read_pickle(f"{PROJECT_ROOT}/inferring/scripts/convergence_context.pk")
    plot_graphs(convergence_context, categories_context, "Generation", 'rec', 0.10)
    plot_graphs(convergence_context, categories_context, "Generation", 'pr', 0.10)
