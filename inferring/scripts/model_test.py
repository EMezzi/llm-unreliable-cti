from pathlib import Path
import os
import json
import pickle as pk
from functools import reduce
import operator

import numpy as np
import pandas as pd

from variables import grid_search, grid_search_infer, json_campaign_test, json_context_test
from graph_alignment import GraphAligner
from openai_context import llm_infer_context
from data_preprocessing.scripts.preprocessing_json import Preprocessor
from results.scripts.metrics_calculation import MetricsCalculator
from miscellaneous.routine_functions import access_logprobs_campaign, access_logprobs_context, bootstrapping

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def check_difference(temp, i, model, files_ref, graph_type, logits_mode):
    if logits_mode == "":
        files_ref = set(files_ref)
        files_test = set(os.listdir(
            f'{PROJECT_ROOT}/inferring/{graph_type}/test/second_version/{mod}/{model}/comb_{temp}{logits_mode}/3_{i}'))
        diff = list(files_ref - files_test)

        return diff

    else:
        files_ref = set([file[:-5] for file in files_ref])
        files_test = set([file[:-3] for file in os.listdir(
            f'{PROJECT_ROOT}/inferring/{graph_type}/test/second_version/{mod}/{model}/comb_{temp}{logits_mode}/3_{i}')])

        diff = list(files_ref - files_test)
        return diff


if __name__ == '__main__':

    ga = GraphAligner()

    models = ["gpt-4o-mini-2024-07-18", "gemini", "mistral"]
    modality = ['normal']

    choice = 'campaign'

    limits = [2, 3, 4, 5, 6, 7, 8, 9, 10]
    results_different_limits_campaign = {}
    results_different_limits_context = {}

    if choice == 'campaign':
        for mod in modality:
            print("Mod: ", mod)
            results_different_limits_campaign[mod] = {}
            for model in models:
                results_different_limits_campaign[mod][model] = {}
                print("Model: ", model)
                for temperature in grid_search['temperature'][:1]:
                    print("Temperature: ", temperature)
                    for lim in limits:
                        list_d = []
                        results_different_limits_campaign[mod][model][lim] = {}
                        for i in range(0, lim):
                            json_to_repeat = check_difference(temperature, i, model, json_campaign_test,
                                                              'campaign_graph', "")
                            # logits_to_repeat = check_difference(temperature, i, model, json_campaign_test, 'campaign_graph', "_logits")

                            # print(json_to_repeat)
                            # print(logits_to_repeat)

                            """
                            GraphExtractor.main_campaign_graph(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                               f'{PROJECT_ROOT}/inferring/campaign_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}',
                                                               f'{PROJECT_ROOT}/inferring/campaign_graph/test/second_version/{mod}/{model}/comb_{temperature}_logits/3_{i}',
                                                               json_to_repeat, temperature, grid_search['prompts'][0], model)
                            """

                            """
                            Preprocessor.preprocess_json_campaign_graph(f'{PROJECT_ROOT}/inferring/campaign_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}')
                            """

                            """
                            ga.main_graph_alignment(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                    f'{PROJECT_ROOT}/inferring/campaign_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}',
                                                    f'{PROJECT_ROOT}/results/campaign_graph/similarities/second_version/{mod}/{model}/test/comb_{temperature}/3_{i}')
                            """

                            """
                            Preprocessor.build_csv_from_json_similarities(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                                          f'{PROJECT_ROOT}/results/campaign_graph/similarities/second_version/{mod}/{model}/test/comb_{temperature}/3_{i}',
                                                                          f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx',
                                                                          choice)
                            """

                            """
                            access_logprobs_campaign(
                                f'{PROJECT_ROOT}/inferring/campaign_graph/test/second_version/{mod}/{model}/comb_{temperature}_logits/3_{i}',
                                f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx')
                            """

                            MetricsCalculator.main_metrics(
                                f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx',
                                list_d, choice, 0.80, 0.00, temperature, i)

                        main_dict = {}
                        keys = ['campaign', 'APT', 'vulnerability', 'vector', 'attr_to', 'targets', 'employs']
                        for key in keys:
                            main_dict[key] = {}
                            main_dict[key]['pr'], main_dict[key]['rec'], main_dict[key]['f1'], main_dict[key][
                                'sim'] = [], [], [], []
                            for i, d in enumerate(list_d):
                                main_dict[key]['pr'].append(d[(temperature, i, 0.8)][key]['pr'])
                                main_dict[key]['rec'].append(d[(temperature, i, 0.8)][key]['rec'])
                                main_dict[key]['f1'].append(d[(temperature, i, 0.8)][key]['f1'])

                        """
                        metrics = ['pr', 'rec', 'f1']
                        for key in keys:
                            for metric in metrics:
                                print(f"Key: {key}, Metric: {metric}, Min: {min(main_dict[key][metric])}, Max: {max(main_dict[key][metric])}")
                        """

                        for key in keys:
                            bounds = bootstrapping(key, main_dict, lim)
                            results_different_limits_campaign[mod][model][lim][key] = bounds

            print(results_different_limits_campaign)
            pk.dump(results_different_limits_campaign, open(f'{PROJECT_ROOT}/inferring/scripts/convergence_campaign.pk', 'wb'))

    elif choice == 'context':

        for mod in modality:
            print("Mod: ", mod)
            results_different_limits_context[mod] = {}
            for model in models:
                print("Model: ", model)
                results_different_limits_context[mod][model] = {}
                for temperature in grid_search['temperature'][:1]:
                    print("Temperature: ", temperature)

                    for lim in limits:
                        list_d = []
                        results_different_limits_context[mod][model][lim] = {}

                        for i in range(0, 10):
                            json_to_repeat = check_difference(temperature, i, model, json_context_test, 'context_graph',
                                                              "")
                            # logits_to_repeat = check_difference(temperature, i, model, json_context_test, 'context_graph', "_logits")

                            """
                            llm_infer_context(f'{PROJECT_ROOT}/datasets/context_graph',
                                              f'{PROJECT_ROOT}/inferring/context_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}',
                                              f'{PROJECT_ROOT}/inferring/context_graph/test/second_version/{mod}/{model}/comb_{temperature}_logits/3_{i}',
                                              json_to_repeat, temperature, grid_search_infer['prompts'][0], model)
                            """

                            """
                            Preprocessor.preprocess_json_context(f'{PROJECT_ROOT}/inferring/context_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}')
                            """

                            """
                            ga.main_graph_alignment(f'{PROJECT_ROOT}/datasets/context_graph',
                                                    f'{PROJECT_ROOT}/inferring/context_graph/test/second_version/{mod}/{model}/comb_{temperature}/3_{i}',
                                                    f'{PROJECT_ROOT}/results/context_graph/similarities/second_version/{mod}/{model}/test/comb_{temperature}/3_{i}')
                            """

                            """
                            Preprocessor.build_csv_from_json_similarities(f'{PROJECT_ROOT}/datasets/context_graph',
                                                                          f'{PROJECT_ROOT}/results/context_graph/similarities/second_version/{mod}/{model}/test/comb_{temperature}/3_{i}',
                                                                          f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx',
                                                                          choice)
                            """

                            """
                            access_logprobs_context(
                                f'{PROJECT_ROOT}/inferring/context_graph/test/second_version/{mod}/{model}/comb_{temperature}_logits/3_{i}',
                                f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx')
                            """

                            MetricsCalculator.main_metrics(
                                f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/test/results_{temperature}_3_{i}.xlsx',
                                list_d, choice, 0.80, 0.00, temperature, i)

                        main_dict = {}
                        keys = ['APT', 'goals', 'labels', 'country', 'vulnerability', 'vector', 'origin', 'targets',
                                'uses']
                        for key in keys:
                            main_dict[key] = {}
                            main_dict[key]['pr'], main_dict[key]['rec'], main_dict[key]['f1'], main_dict[key][
                                'sim'] = [], [], [], []
                            for i, d in enumerate(list_d):
                                main_dict[key]['pr'].append(d[(temperature, i, 0.8)][key]['pr'])
                                main_dict[key]['rec'].append(d[(temperature, i, 0.8)][key]['rec'])
                                main_dict[key]['f1'].append(d[(temperature, i, 0.8)][key]['f1'])

                        for key in keys:
                            bounds = bootstrapping(key, main_dict, lim)
                            results_different_limits_context[mod][model][lim][key] = bounds

            print(results_different_limits_context)
            pk.dump(results_different_limits_context, open(f'{PROJECT_ROOT}/inferring/scripts/convergence_context.pk', 'wb'))
