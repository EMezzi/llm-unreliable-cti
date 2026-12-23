import os
import json
import shutil
import pickle as pk
import pandas as pd
import numpy as np
from functools import reduce
import operator


def create_json(file_path, title, text):
    json_object = {"title": title, "text": text}

    with open(file_path, "w", encoding='utf-8') as json_file:
        json.dump(json_object, json_file, ensure_ascii=False, indent=4)


def directory_creation(path_saving):
    if os.path.exists(path_saving):
        answer = input(f"Sure you want to delete the directory? {path_saving}: ")
        if answer == 'yes':
            shutil.rmtree(path_saving)
            os.makedirs(path_saving)
    else:
        os.makedirs(path_saving)


def statistics(categories, dict_grouping):
    for category in categories:
        print(f"all confidence {category}: ", sorted(dict_grouping[category]))
        print(f"mean confidence {category}: ", np.mean(dict_grouping[category]))


def excel(categories, path_metrics, confidence_per_file_category):
    metrics = pd.read_excel(f'{path_metrics}', header=0).drop('Unnamed: 0', axis=1)

    def update_confidence(row):
        file = row['json']
        for category in categories:
            row[f"confidence_{category}"] = confidence_per_file_category[f'{file[:-5]}.pk'][category]
        return row

    metrics = metrics.apply(update_confidence, axis=1)
    metrics.to_excel(path_metrics)


def access_logprobs_campaign(path_logits, path_metrics):
    files = os.listdir(path_logits)

    categories = ['campaign', 'APT', 'attack_vector', 'vulnerability']

    dict_grouping = {category: [] for category in categories}
    confidence_per_file_category = {}

    for file in files:
        confidence_per_file_category[file] = {}
        print("File: ", file)
        with open(f'{path_logits}/{file}', 'rb') as logits_object:
            logits = pk.load(logits_object).content

            i = 0

            while i < len(logits):
                if logits[i].token == 'campaign':
                    confidence_per_file_category[file]['campaign'] = []
                    while logits[i].token != 'APT':
                        confidence_per_file_category[file]['campaign'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'APT':
                    confidence_per_file_category[file]['APT'] = []
                    while logits[i].token != 'attack':
                        confidence_per_file_category[file]['APT'].append([logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'attack':
                    confidence_per_file_category[file]['attack_vector'] = []
                    while logits[i].token != 'ulnerability':
                        confidence_per_file_category[file]['attack_vector'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'ulnerability' or logits[i].token == 'vulnerability':
                    confidence_per_file_category[file]['vulnerability'] = []
                    while logits[i].token != ' }\n' and logits[i].token != '\t' and logits[i].token != '}}' and logits[
                        i].token != '}\n\n':
                        confidence_per_file_category[file]['vulnerability'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1
                else:
                    i += 1

            for category in categories:
                second_elements = [sublist[1] for sublist in confidence_per_file_category[file][category]]
                result = reduce(operator.mul, second_elements)
                confidence_per_file_category[file][category] = result
                print(confidence_per_file_category[file][category])
                dict_grouping[category].append(result)

    statistics(categories, dict_grouping)
    excel(categories, path_metrics, confidence_per_file_category)


def access_logprobs_context(path_logits, path_metrics):
    files = os.listdir(path_logits)

    categories = ['APT', 'goals', 'labels', 'country', 'attack_vector', 'vulnerability']

    dict_grouping = {category: [] for category in categories}
    confidence_per_file_category = {}

    for i, file in enumerate(files):
        confidence_per_file_category[file] = {}
        print("File: ", file)

        with open(f'{path_logits}/{file}', 'rb') as logits_object:
            logits = pk.load(logits_object).content

            print(logits)

            i = 0
            while i < len(logits):
                if logits[i].token == 'APT':
                    confidence_per_file_category[file]['APT'] = []
                    while logits[i].token != 'go' and logits[i + 1].token != 'als':
                        confidence_per_file_category[file]['APT'].append([logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'go' and logits[i + 1].token == 'als':
                    confidence_per_file_category[file]['goals'] = []
                    while logits[i].token != 'labels':
                        confidence_per_file_category[file]['goals'].append([logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'labels':
                    confidence_per_file_category[file]['labels'] = []
                    while logits[i].token != 'country':
                        confidence_per_file_category[file]['labels'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'country':
                    confidence_per_file_category[file]['country'] = []
                    while logits[i].token != 'attack':
                        confidence_per_file_category[file]['country'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'attack':
                    confidence_per_file_category[file]['attack_vector'] = []
                    while logits[i].token != 'ulnerability':
                        confidence_per_file_category[file]['attack_vector'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1

                elif logits[i].token == 'ulnerability' or logits[i].token == 'vulnerability':
                    confidence_per_file_category[file]['vulnerability'] = []
                    while logits[i].token != ' }\n' and logits[i].token != '\t' and logits[i].token != '}}':
                        confidence_per_file_category[file]['vulnerability'].append(
                            [logits[i].token, np.exp(logits[i].logprob)])
                        i += 1
                else:
                    i += 1

            for category in categories:
                second_elements = [sublist[1] for sublist in confidence_per_file_category[file][category]]
                result = reduce(operator.mul, second_elements)
                confidence_per_file_category[file][category] = result
                print(confidence_per_file_category[file][category])
                dict_grouping[category].append(result)

    statistics(categories, dict_grouping)
    excel(categories, path_metrics, confidence_per_file_category)

    """
    for category in categories:
        print(f"all confidence {category}: ", sorted(dict_grouping[category]))
        print(f"mean confidence {category}: ", np.mean(dict_grouping[category]))

    metrics = pd.read_excel(f'{path_metrics}', header=0).drop('Unnamed: 0', axis=1)

    def update_confidence(row):
        file = row['json']
        for category in categories:
            row[f"confidence_{category}"] = confidence_per_file_category[f'{file[:-5]}.pk'][category]
        return row

    metrics = metrics.apply(update_confidence, axis=1)
    metrics.to_excel(path_metrics)
    """


def bootstrapping(key, values, lim):
    resampled_means = {'pr': [], 'rec': [], 'f1': []}

    for i in range(1000):
        index = np.random.randint(lim, size=lim)
        precision_values = [values[key]['pr'][i] for i in index]
        recall_values = [values[key]['rec'][i] for i in index]
        f1_values = [values[key]['f1'][i] for i in index]

        resampled_means['pr'].append(np.mean(precision_values))
        resampled_means['rec'].append(np.mean(recall_values))
        resampled_means['f1'].append(np.mean(f1_values))

    bounds = {'pr': {'lower': None, 'upper': None}, 'rec': {'lower': None, 'upper': None},
              'f1': {'lower': None, 'upper': None}}

    for metric in resampled_means.keys():
        bounds[metric]['lower'] = round(np.percentile(resampled_means[metric], 5), 2)
        bounds[metric]['upper'] = round(np.percentile(resampled_means[metric], 95), 2)

    return bounds


if __name__ == '__main__':
    pass
