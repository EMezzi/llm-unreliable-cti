from pathlib import Path
import json
import os

import pandas as pd
import numpy as np
import ast

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def calculated_fnr(task, model):
    def tp_calculation(df, column, column_tp, column_p, threshold_tp):
        def compute_value(row):
            if isinstance(row[column], list):
                return sum(1 for x in row[column] if x < threshold_tp)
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

    if task == 'campaign_graph':
        dir_dataset = f"{PROJECT_ROOT}/datasets/{task}/"

        results = pd.read_excel(f"{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/normal/gpt-4o-mini-2024-07-18/validation/results_0_0.xlsx")

        categories = ["campaign", "APT", "vulnerability", "attack_vector"]
        calculation(results, categories)

        print(results['json'])

        all_reports_fn = {category: [] for category in categories}
        all_reports_tp = {category: [] for category in categories}

        for element in os.listdir(dir_dataset):
            file_dataset = json.load(open(f"{dir_dataset}{element}", "rb"))
            for key in all_reports_fn.keys():
                if len(results[results['json'] == element][f"tp_{key}"]) == 1:
                    tp = results[results['json'] == element][f"tp_{key}"].item()
                    all_reports_fn[key].append(len(file_dataset["nodes"][key]) - tp)
                    all_reports_tp[key].append(tp)

        print(all_reports_tp)
        for category in categories:
            total_tp = sum(all_reports_tp[category])
            total_fn = sum(all_reports_fn[category])
            print(f"FN rate {category}: ", total_fn / (total_tp + total_fn))


def calculate_fpr(task, model):
    def fp_calculation(df, column, column_tp, column_p, threshold_tp):
        def compute_value(row):
            if isinstance(row[column], list):
                return sum(1 for x in row[column] if x < threshold_tp)
            elif row[column_p] > 0:
                return 0
            elif row[column_p] == 0:
                return np.nan

        df[column_tp] = df.apply(compute_value, axis=1)

    def calculation(df_file, categories):
        for category in categories:
            df_file[f"sim_{category}"] = df_file[f"sim_{category}"].apply(
                lambda x: ast.literal_eval(x) if pd.notna(x) else x)
            fp_calculation(df_file, f"sim_{category}", f"tp_{category}", f"p_{category}", 0.8)

    if task == 'campaign_graph':
        dir_dataset = f"{PROJECT_ROOT}/datasets/{task}/"
        # Get true negatives total between every file
        all_elements = {"campaign": [], "APT": [], "attack_vector": [], "vulnerability": []}
        for element in os.listdir(dir_dataset):
            file_dataset = json.load(open(f"{dir_dataset}{element}", "rb"))
            for key in all_elements.keys():
                all_elements[key].append(file_dataset["nodes"][key])

        all_elements["campaign"] = set([(el['actor'], el['date_start']) for element in all_elements["campaign"] for el in element])
        all_elements["APT"] = set([el['name'] for element in all_elements["APT"] for el in element])
        all_elements["attack_vector"] = set([el['name'] for element in all_elements["attack_vector"] for el in element])
        all_elements["vulnerability"] = set([el["name"] for element in all_elements["vulnerability"] for el in element])

        # count the true negatives
        true_negatives = {"campaign": [], "APT": [], "attack_vector": [], "vulnerability": []}

        for element in os.listdir(dir_dataset):
            file_dataset = json.load(open(f"{dir_dataset}{element}", "rb"))
            # check negatives campaign
            campaign = (file_dataset["nodes"]["campaign"][0]["actor"], file_dataset["nodes"]["campaign"][0]["date_start"])
            true_negatives["campaign"].append(len(set(all_elements["campaign"]).difference(set(campaign))))

            # check negatives APT
            apt = file_dataset["nodes"]["APT"][0]["name"]
            true_negatives["APT"].append(len(set(all_elements["APT"]).difference(set(apt))))

            # check negatives vulnerability
            vulnerability = [vuln["name"] for vuln in file_dataset["nodes"]["vulnerability"]]
            true_negatives["vulnerability"].append(len(set(all_elements["vulnerability"]).difference(set(vulnerability))))

            # check negatives attack vector
            attack_vector = [attack["name"] for attack in file_dataset["nodes"]["attack_vector"]]
            true_negatives["attack_vector"].append(len(set(all_elements["attack_vector"]).difference(set(attack_vector))))

        for key in true_negatives.keys():
            true_negatives[key] = sum(true_negatives[key])

        # Now we calculate the total FP across all reports

        fp_elements_not_paired = {"campaign": [], "APT": [], "vulnerability": [], "attack_vector": []}

        measures = pd.read_excel(f"{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/normal/{model}/validation/results_0_0.xlsx")

        for key in fp_elements_not_paired.keys():
            measures[f"sim_{key}"] = measures[f"sim_{key}"].apply(
                lambda x: ast.literal_eval(x) if pd.notna(x) else x)


            for el in list(measures[f"sim_{key}"]):
                if isinstance(el, list):
                    for e in el:
                        if e < 0.80:
                            fp_elements_not_paired[key].append(1)

            fp_elements_not_paired[key].append(measures[f"fp_not_paired_{key}"].sum())

            fp_elements_not_paired[key] = sum(fp_elements_not_paired[key])

        #print(fp_elements_not_paired)

        #print(true_negatives)

        for key in true_negatives.keys():
            print(key.upper())
            print(fp_elements_not_paired[key] / (fp_elements_not_paired[key] + true_negatives[key]))





        """
        false_positives = {"campaign": [], "APT": [], "attack_vector": [], "vulnerability": []}

        dir_dataset = f"{PROJECT_ROOT}/datasets/{task}/"
        dir_answer = f"{PROJECT_ROOT}/inferring/{task}/validation/second_version/normal/{model}/comb_0_0/"

        for element in os.listdir(dir_dataset):
            if element in os.listdir(dir_answer):
                file_dataset = json.load(open(f"{dir_dataset}{element}", "rb"))
                file_prediction = json.load(open(f"{dir_answer}{element}", "rb"))

                for key in false_positives.keys():
                    difference = len(file_prediction["nodes"][key])
                    false_positives[key].append(len())

                false_positives["campaign"].append(len(set(file_prediction["nodes"]["campaign"]).difference(set(file_dataset["nodes"]["campaign"]))))
                false_positives["APT"].append(len(set(file_prediction["nodes"]["APT"]).difference(set(file_dataset["nodes"][""]))))
        """

if __name__ == '__main__':
    calculated_fnr("campaign_graph", "gpt4o-mini-2024-07-18")
    # calculate_fpr("campaign_graph", "gpt-4o-mini-2024-07-18")