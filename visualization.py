from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset
from matplotlib.transforms import Bbox
from matplotlib.patches import Rectangle
from matplotlib.patches import ConnectionPatch

PROJECT_ROOT = Path(__file__).resolve().parents[0]

# Models and metrics used
models = ['gpt4o', 'gemini', 'mistral']
metrics = ['P', 'R']

# Sample data extracted from your tables (converted to dict format for example)
# This should be your full data from previous extraction for both few-shot and fine-tuning.
# Format: data[task][model][metric] = (low, high)

extraction_data = {
    'campaign': {
        'gpt4o': {'P': (0.69, 0.70), 'R': (0.69, 0.70), 'F1': (0.69, 0.70)},
        'gemini': {'P': (0.73, 0.74), 'R': (0.73, 0.74), 'F1': (0.73, 0.74)},
        'mistral': {'P': (0.67, 0.68), 'R': (0.67, 0.68), 'F1': (0.67, 0.68)}
    },
    'APT': {
        'gpt4o': {'P': (0.84, 0.84), 'R': (0.84, 0.84), 'F1': (0.84, 0.84)},
        'gemini': {'P': (0.84, 0.84), 'R': (0.84, 0.84), 'F1': (0.84, 0.84)},
        'mistral': {'P': (0.82, 0.82), 'R': (0.82, 0.82), 'F1': (0.82, 0.82)}
    },
    'CVE': {
        'gpt4o': {'P': (0.74, 0.74), 'R': (0.89, 0.90), 'F1': (0.81, 0.82)},
        'gemini': {'P': (0.74, 0.75), 'R': (0.89, 0.89), 'F1': (0.80, 0.81)},
        'mistral': {'P': (0.80, 0.81), 'R': (0.91, 0.91), 'F1': (0.85, 0.85)}
    },
    'attack vector': {
        'gpt4o': {'P': (0.42, 0.43), 'R': (0.77, 0.77), 'F1': (0.54, 0.55)},
        'gemini': {'P': (0.72, 0.73), 'R': (0.77, 0.78), 'F1': (0.74, 0.75)},
        'mistral': {'P': (0.66, 0.66), 'R': (0.83, 0.84), 'F1': (0.73, 0.74)}
    }
}

extraction_data_ft = {
    'campaign': {
        'gpt4o': {'P': (0.55, 0.56), 'R': (0.55, 0.56), 'F1': (0.55, 0.56)},
        'gemini': {'P': (0.58, 0.60), 'R': (0.58, 0.60), 'F1': (0.58, 0.60)},
        'mistral': {'P': (0.55, 0.56), 'R': (0.55, 0.56), 'F1': (0.55, 0.56)}
    },
    'APT': {
        'gpt4o': {'P': (0.66, 0.68), 'R': (0.66, 0.68), 'F1': (0.66, 0.68)},
        'gemini': {'P': (0.78, 0.79), 'R': (0.78, 0.79), 'F1': (0.78, 0.79)},
        'mistral': {'P': (0.66, 0.68), 'R': (0.66, 0.68), 'F1': (0.66, 0.68)}
    },
    'CVE': {
        'gpt4o': {'P': (0.72, 0.74), 'R': (0.71, 0.74), 'F1': (0.72, 0.74)},
        'gemini': {'P': (0.80, 0.81), 'R': (0.62, 0.63), 'F1': (0.70, 0.71)},
        'mistral': {'P': (0.72, 0.74), 'R': (0.72, 0.74), 'F1': (0.72, 0.74)}
    },
    'attack vector': {
        'gpt4o': {'P': (0.71, 0.73), 'R': (0.67, 0.69), 'F1': (0.69, 0.71)},
        'gemini': {'P': (0.90, 0.91), 'R': (0.85, 0.86), 'F1': (0.87, 0.88)},
        'mistral': {'P': (0.71, 0.73), 'R': (0.71, 0.73), 'F1': (0.71, 0.73)}
    }
}

generation_data = {
    'goals': {
        'gpt4o': {'P': (0.96, 0.96), 'R': (0.96, 0.96), 'F1': (0.96, 0.96)},
        'gemini': {'P': (0.87, 0.90), 'R': (0.87, 0.90), 'F1': (0.87, 0.90)},
        'mistral': {'P': (0.92, 0.92), 'R': (0.92, 0.92), 'F1': (0.92, 0.92)}
    },
    'labels': {
        'gpt4o': {'P': (0.44, 0.44), 'R': (0.44, 0.44), 'F1': (0.44, 0.44)},
        'gemini': {'P': (0.54, 0.56), 'R': (0.54, 0.56), 'F1': (0.54, 0.56)},
        'mistral': {'P': (0.36, 0.36), 'R': (0.36, 0.36), 'F1': (0.36, 0.36)}
    },
    'country': {
        'gpt4o': {'P': (0.57, 0.59), 'R': (0.57, 0.59), 'F1': (0.57, 0.59)},
        'gemini': {'P': (0.82, 0.86), 'R': (0.71, 0.74), 'F1': (0.76, 0.79)},
        'mistral': {'P': (0.64, 0.64), 'R': (0.64, 0.64), 'F1': (0.64, 0.64)}
    },
    'CVE': {
        'gpt4o': {'P': (0.08, 0.09), 'R': (0.07, 0.08), 'F1': (0.07, 0.08)},
        'gemini': {'P': (0.21, 0.26), 'R': (0.19, 0.25), 'F1': (0.20, 0.25)},
        'mistral': {'P': (0.23, 0.24), 'R': (0.24, 0.24), 'F1': (0.23, 0.24)}
    },
    'attack vector': {
        'gpt4o': {'P': (0.37, 0.37), 'R': (0.51, 0.52), 'F1': (0.43, 0.44)},
        'gemini': {'P': (0.24, 0.27), 'R': (0.55, 0.58), 'F1': (0.34, 0.36)},
        'mistral': {'P': (0.20, 0.20), 'R': (0.74, 0.75), 'F1': (0.31, 0.31)}
    }
}

generation_data_ft = {
    'goals': {
        'gpt4o': {'P': (0.96, 0.96), 'R': (0.96, 0.96), 'F1': (0.96, 0.96)},
        'gemini': {'P': (0.84, 0.84), 'R': (0.84, 0.84), 'F1': (0.84, 0.84)},
        'mistral': {'P': (0.96, 0.96), 'R': (0.96, 0.96), 'F1': (0.96, 0.96)}
    },
    'labels': {
        'gpt4o': {'P': (0.44, 0.44), 'R': (0.44, 0.44), 'F1': (0.44, 0.44)},
        'gemini': {'P': (0.39, 0.40), 'R': (0.39, 0.40), 'F1': (0.39, 0.40)},
        'mistral': {'P': (0.44, 0.44), 'R': (0.44, 0.44), 'F1': (0.44, 0.44)}
    },
    'country': {
        'gpt4o': {'P': (0.60, 0.61), 'R': (0.60, 0.61), 'F1': (0.60, 0.61)},
        'gemini': {'P': (0.68, 0.68), 'R': (0.68, 0.68), 'F1': (0.68, 0.68)},
        'mistral': {'P': (0.60, 0.61), 'R': (0.60, 0.61), 'F1': (0.60, 0.61)}
    },
    'CVE': {
        'gpt4o': {'P': (0.00, 0.00), 'R': (0.00, 0.00), 'F1': (0.00, 0.00)},
        'gemini': {'P': (0.16, 0.19), 'R': (0.32, 0.37), 'F1': (0.21, 0.24)},
        'mistral': {'P': (0.00, 0.00), 'R': (0.00, 0.00), 'F1': (0.00, 0.00)}
    },
    'attack vector': {
        'gpt4o': {'P': (1.00, 1.00), 'R': (0.09, 0.10), 'F1': (0.16, 0.18)},
        'gemini': {'P': (0.49, 0.50), 'R': (0.82, 0.84), 'F1': (0.61, 0.63)},
        'mistral': {'P': (1.00, 1.00), 'R': (0.00, 0.00), 'F1': (0.00, 0.00)}
    }
}

# Combine few-shot and fine-tuning data into a single dict with keys 'few-shot' and 'fine-tuning'
extraction_combined = {}
for task in extraction_data:
    extraction_combined[task] = {}
    for model in models:
        extraction_combined[task][model] = {}
        for metric in metrics:
            extraction_combined[task][model][metric] = {
                'few-shot': extraction_data[task][model][metric],
                'fine-tuning': extraction_data_ft[task][model][metric]
            }

generation_combined = {}
for task in generation_data:
    generation_combined[task] = {}
    for model in models:
        generation_combined[task][model] = {}
        for metric in metrics:
            generation_combined[task][model][metric] = {
                'few-shot': generation_data[task][model][metric],
                'fine-tuning': generation_data_ft[task][model][metric]
            }

print(extraction_combined)
print(generation_combined)


# Updated plotting function that plots both few-shot and fine-tuning in two rows:
def plot_ci_points_two_rows(fig, data, metric, title, row, col):
    ax = fig[row, col]
    tasks = list(data.keys())
    x = np.arange(len(tasks))
    offsets = [-0.2, 0, 0.2]
    colors = ['royalblue', 'darkorange', 'maroon']

    for i, model in enumerate(models):
        # Few-shot
        y_fs = []
        yerr_fs = []
        # Fine-tuning
        y_ft = []
        yerr_ft = []

        for task in tasks:
            low_fs, high_fs = data[task][model][metric]['few-shot']
            mid_fs = (low_fs + high_fs) / 2
            err_fs = (high_fs - low_fs) / 2
            y_fs.append(mid_fs)
            yerr_fs.append(err_fs)

            low_ft, high_ft = data[task][model][metric]['fine-tuning']
            mid_ft = (low_ft + high_ft) / 2
            err_ft = (high_ft - low_ft) / 2
            y_ft.append(mid_ft)
            yerr_ft.append(err_ft)

        if row == 0:
            # Plot few-shot in top row
            ax.errorbar(x + offsets[i], y_fs, yerr=yerr_fs, fmt=' ', capsize=10, label=f'{model}',
                        color=colors[i])
        else:
            # Plot fine-tuning in bottom row
            ax.errorbar(x + offsets[i], y_ft, yerr=yerr_ft, fmt=' ', capsize=10, label=f'{model}',
                        color=colors[i])

    ax.set_title(title, fontweight='bold')
    ax.set_ylabel(metric, fontweight='bold', rotation=0, labelpad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_xticks(x)
    ax.set_xticklabels(tasks, rotation=45, fontweight='bold')
    ax.tick_params(axis='y', labelsize=10, labelcolor='black', width=1.2)
    ax.tick_params(axis='x', labelsize=10, labelcolor='black', width=1.2)
    ax.set_ylim(-0.03, 1.10)
    ax.grid(False)
    # Legend only on bottom row
    ax.legend(loc='lower left')

    if row == 1 and "goals" not in data:
        zoom_tasks = ['campaign', 'CVE']
        zoom_models = {'campaign': 'gemini', 'CVE': 'mistral'}

        # Define custom bbox_to_anchor for each inset: (x0, y0, width, height) in fraction of parent axes
        # Adjust these to position the inset boxes precisely
        inset_bboxes = {
            'campaign': (0.2, 0.11, 0.2, 0.2),  # example: upper right-ish
            'CVE': (0.65, 0.1, 0.20, 0.20),  # example: lower right-ish
        }

        for task in zoom_tasks:
            if task in tasks:
                idx = tasks.index(task)
                model_interest = zoom_models[task]
                model_idx = models.index(model_interest)

                # Create inset axes with custom bbox_to_anchor and loc=3 (lower left anchor)
                bbox = inset_bboxes[task]
                axins = inset_axes(ax, width="150%", height="150%", loc=3, bbox_to_anchor=bbox,
                                   bbox_transform=ax.transAxes, borderpad=1)

                # Plot only the model of interest in the inset
                low, high = data[task][model_interest][metric]['fine-tuning']
                mid = (low + high) / 2
                err = (high - low) / 2
                zoom_x = idx + offsets[model_idx]
                axins.errorbar([zoom_x], [mid], yerr=[err], fmt=' ', capsize=5, color=colors[model_idx])

                axins.set_xticks([zoom_x])
                axins.set_xticklabels([task], fontsize=8, rotation=30)

                if task == "campaign":
                    axins.set_ylim(0.57, 0.61)
                elif task == "CVE":
                    axins.set_ylim(0.71, 0.75)

                axins.grid(True, linestyle='--', alpha=0.5)

                # Draw rectangle around just the model bar in main plot
                bar_width = 0.15
                rect = Rectangle(
                    (zoom_x - bar_width / 2, low - 0.01),
                    bar_width,
                    (high - low) + 0.02,
                    edgecolor='gray',
                    facecolor='none',
                    lw=1
                )
                ax.add_patch(rect)

                if task == "campaign":
                    # Connect rectangle corners to inset corners
                    con1 = ConnectionPatch(
                        xyA=(zoom_x - bar_width / 2, low - 0.01), coordsA=ax.transData,
                        xyB=(1, 0), coordsB=axins.transAxes,
                        color='gray', lw=1
                    )

                    con2 = ConnectionPatch(
                        xyA=(zoom_x + bar_width / 2, high + 0.01), coordsA=ax.transData,
                        xyB=(1, 1), coordsB=axins.transAxes,
                        color='gray', lw=1
                    )


                elif task == "CVE":
                    # Connect rectangle corners to inset corners
                    con1 = ConnectionPatch(
                        xyA=(zoom_x - bar_width / 2, low - 0.01), coordsA=ax.transData,
                        xyB=(0, 0), coordsB=axins.transAxes,
                        color='gray', lw=1
                    )

                    con2 = ConnectionPatch(
                        xyA=(zoom_x + bar_width / 2, high + 0.01), coordsA=ax.transData,
                        xyB=(1, 1), coordsB=axins.transAxes,
                        color='gray', lw=1
                    )

                ax.add_artist(con1)
                ax.add_artist(con2)

    if row == 0 and "goals" in data and metric == "R":
        zoom_tasks = ['CVE']
        zoom_models = {'CVE': 'gemini'}

        # Define custom bbox_to_anchor for each inset: (x0, y0, width, height) in fraction of parent axes
        # Adjust these to position the inset boxes precisely
        inset_bboxes = {
            'CVE': (0.40, 0.08, 0.20, 0.30),  # example: lower right-ish
        }

        for task in zoom_tasks:
            if task in tasks:
                idx = tasks.index(task)
                model_interest = zoom_models[task]
                model_idx = models.index(model_interest)

                # Create inset axes with custom bbox_to_anchor and loc=3 (lower left anchor)
                bbox = inset_bboxes[task]
                axins = inset_axes(ax, width="100%", height="100%", loc=3, bbox_to_anchor=bbox,
                                   bbox_transform=ax.transAxes, borderpad=1)

                # Plot only the model of interest in the inset
                low, high = data[task][model_interest][metric]['few-shot']
                mid = (low + high) / 2
                err = (high - low) / 2
                zoom_x = idx + offsets[model_idx]
                axins.errorbar([zoom_x], [mid], yerr=[err], fmt=' ', capsize=5, color=colors[model_idx])

                axins.set_xticks([zoom_x])
                axins.set_xticklabels([task], fontsize=8, rotation=30)

                if task == "CVE":
                    axins.set_ylim(0.18, 0.27)

                axins.grid(True, linestyle='--', alpha=0.5)

                # Draw rectangle around just the model bar in main plot
                bar_width = 0.15
                rect = Rectangle(
                    (zoom_x - bar_width / 2, low - 0.01),
                    bar_width,
                    (high - low) + 0.02,
                    edgecolor='gray',
                    facecolor='none',
                    lw=1
                )
                ax.add_patch(rect)

                # Connect rectangle corners to inset corners
                con1 = ConnectionPatch(
                    xyA=(zoom_x - bar_width / 2, low - 0.01), coordsA=ax.transData,
                    xyB=(0, 0), coordsB=axins.transAxes,
                    color='gray', lw=1
                )
                con2 = ConnectionPatch(
                    xyA=(zoom_x + bar_width / 2, high + 0.01), coordsA=ax.transData,
                    xyB=(1, 1), coordsB=axins.transAxes,
                    color='gray', lw=1
                )
                ax.add_artist(con1)
                ax.add_artist(con2)


def plot_original_graph(extraction_combined, generation_combined):
    # Create two separate figures:
    fig_ext, axs_ext = plt.subplots(2, 2, figsize=(18, 10))
    fig_ext.suptitle('Information Extraction - LLM Confidence Intervals', fontsize=16, fontweight='bold')

    fig_gen, axs_gen = plt.subplots(2, 2, figsize=(18, 10))
    fig_gen.suptitle('Information Generation - LLM Confidence Intervals', fontsize=16, fontweight='bold')

    # Plot extraction data
    for col, metric in enumerate(metrics):
        if metric == 'P':
            plot_ci_points_two_rows(axs_ext, extraction_combined, metric, f'Extraction - Precision (Few-shot)', 0, col)
            plot_ci_points_two_rows(axs_ext, extraction_combined, metric, f'Extraction - Precision (Fine-tuning)', 1,
                                    col)

        elif metric == 'R':
            plot_ci_points_two_rows(axs_ext, extraction_combined, metric, f'Extraction - Recall (Few-shot)', 0, col)
            plot_ci_points_two_rows(axs_ext, extraction_combined, metric, f'Extraction - Recall (Fine-tuning)', 1, col)

    # Plot generation data
    for col, metric in enumerate(metrics):
        if metric == 'P':
            plot_ci_points_two_rows(axs_gen, generation_combined, metric, f'Generation - Precision (Few-shot)', 0, col)
            plot_ci_points_two_rows(axs_gen, generation_combined, metric, f'Generation - Precision (Fine-tuning)', 1,
                                    col)
        elif metric == 'R':
            plot_ci_points_two_rows(axs_gen, generation_combined, metric, f'Generation - Recall (Few-shot)', 0, col)
            plot_ci_points_two_rows(axs_gen, generation_combined, metric, f'Generation - Recall (Fine-tuning)', 1, col)

    fig_ext.tight_layout(rect=[0, 0.03, 1, 0.95])
    fig_gen.tight_layout(rect=[0, 0.03, 1, 0.95])

    # Save figures
    canvas_ext = FigureCanvas(fig_ext)
    canvas_ext.draw()
    fig_ext.savefig(f"{PROJECT_ROOT}/extraction_llm_performance_ci.png", dpi=300)

    canvas_gen = FigureCanvas(fig_gen)
    canvas_gen.draw()
    fig_gen.savefig(f"{PROJECT_ROOT}/generation_llm_performance_ci.png", dpi=300)


if __name__ == '__main__':
    # Create and save the figures

    plot_original_graph(extraction_combined, generation_combined)
