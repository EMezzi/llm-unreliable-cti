from pathlib import Path
import pandas as pd
import numpy as np
import json
import ast
import os

from variables import grid_search, grid_search_infer, json_campaign_validation, json_context_validation
from results.scripts.metrics_calculation import MetricsCalculator
from graph_alignment import GraphAligner

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def avg_dict_filling(list_d, keys_cat):
    avg_dict = {}

    for d in list_d:
        for key in d.keys():
            avg_dict[key] = {}
            avg_dict[key]['pr'], avg_dict[key]['rec'], avg_dict[key]['f1'], avg_dict[key]['sim'] = [], [], [], []
            for key_cat in keys_cat:
                avg_dict[key]['pr'].append(d[key][key_cat]['pr'])
                avg_dict[key]['rec'].append(d[key][key_cat]['rec'])
                avg_dict[key]['f1'].append(d[key][key_cat]['f1'])
                avg_dict[key]['sim'].append(d[key][key_cat]['sim'])

            avg_dict[key]['pr'] = round(np.mean(avg_dict[key]['pr']), 2)
            avg_dict[key]['rec'] = round(np.mean(avg_dict[key]['rec']), 2)
            avg_dict[key]['f1'] = round(np.mean(avg_dict[key]['f1']), 2)
            avg_dict[key]['sim'] = round(np.mean(avg_dict[key]['sim']), 2)

    return avg_dict


def check_difference(files_to_check, task, val_test, mod, model, temp, prompt, logits_mode):

    if logits_mode == "":
        files_test = set(os.listdir(f'{PROJECT_ROOT}/inferring/{task}/{val_test}/second_version/{mod}/{model}/comb_{temp}_{prompt}'))
        diff = list(set(files_to_check) - files_test)

        print(f"Difference between openai and {model}: ", diff, len(diff))
        return diff

    elif logits_mode == "logits":
        files_ref = set([file[:-5] for file in files_to_check])
        files_test = set([file[:-3] for file in os.listdir(f'{PROJECT_ROOT}/inferring/{task}/{val_test}/second_version/{mod}/{model}/comb_{temp}_{prompt}_logits')])

        diff = list(files_ref - files_test)
        print(f"Difference between openai and {model} logits: ", diff, len(diff))
        return diff

if __name__ == '__main__':

    models = ['gpt-4o-mini-2024-07-18', 'gemini', 'mistral']
    modality = ['normal']

    ga = GraphAligner()

    choice = 'campaign'

    if choice == 'campaign':
        for mod in modality:
            for model in models:
                list_d = []
                print("Model: ", model)
                for i, temperature in enumerate(grid_search['temperature'][:1]):
                    print("Temperature: ", temperature)
                    for j, prompt in enumerate(grid_search['prompts'][:1]):
                        print("Prompt: ", j)

                        """
                        json_campaign_remaining = check_difference(files_to_check=json_campaign_validation,
                                                                   task="campaign_graph",
                                                                   val_test="validation",
                                                                   mod=mod, model=model, temp=i, prompt=j, logits_mode="")
                        """

                        """
                        json_campaign_remaining_logits = check_difference(files_to_check=json_campaign_validation,
                                                                           task="campaign_graph",
                                                                           val_test="validation",
                                                                           mod=mod, model=model, temp=i, prompt=j,
                                                                           logits_mode="logits")
                        """

                        """
                        GraphExtractor.main_campaign_graph(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                           f'{PROJECT_ROOT}/inferring/campaign_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}',
                                                           f'{PROJECT_ROOT}/inferring/campaign_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}_logits',
                                                           json_campaign_validation, temperature, prompt, model)
                        """

                        """
                        access_logprobs_campaign(f'{PROJECT_ROOT}/inferring/campaign_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}_logits',
                                                 f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx')
                        """


                        """
                        Preprocessor.preprocess_json_campaign_graph(f'{PROJECT_ROOT}/inferring/campaign_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}')
                        

                        
                        ga.main_graph_alignment(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                f'{PROJECT_ROOT}/inferring/campaign_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}',
                                                f'{PROJECT_ROOT}/results/campaign_graph/similarities/second_version/{mod}/{model}/validation/comb_{i}_{j}')
                        """

                        """
                        Preprocessor.build_csv_from_json_similarities(f'{PROJECT_ROOT}/datasets/campaign_graph',
                                                                      f'{PROJECT_ROOT}/results/campaign_graph/similarities/second_version/{mod}/{model}/validation/comb_{i}_{j}',
                                                                      f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx',
                                                                      choice)
                        """
                        

                        MetricsCalculator.main_metrics(f'{PROJECT_ROOT}/results/campaign_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx',
                                                       list_d, choice, 0.80, 0, i, j)
                        

                for d in list_d:
                    print(d)
                
    elif choice == 'context':

        for mod in modality:
            for model in models:
                print("Model: ", model)
                list_d = []
                for i, temperature in enumerate(grid_search_infer['temperature'][:1]):
                    print("Temperature: ", temperature)
                    for j, prompt in enumerate(grid_search_infer['prompts'][:1]):
                        print("Prompt: ", j)

                        json_context_remaining = check_difference(files_to_check=json_context_validation,
                                                                  task="context_graph",
                                                                  val_test="validation",
                                                                  mod=mod, model=model, temp=i, prompt=j,
                                                                  logits_mode="")

                        """
                        json_context_remaining_logits = check_difference(files_to_check=json_context_validation,
                                                                         task="context_graph",
                                                                         val_test="validation",
                                                                         mod=mod, model=model, temp=i, prompt=j,
                                                                         logits_mode="logits")
                        """

                        """
                        llm_infer_context(f'{PROJECT_ROOT}/datasets/context_graph',
                                          f'{PROJECT_ROOT}/inferring/context_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}',
                                          f'{PROJECT_ROOT}/inferring/context_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}_logits',
                                          json_context_validation, temperature, prompt, model)
                        """

                        """


                        Preprocessor.preprocess_json_context(f'{PROJECT_ROOT}/inferring/context_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}')
                    

                        ga.main_graph_alignment(f'{PROJECT_ROOT}/datasets/context_graph',
                                                f'{PROJECT_ROOT}/inferring/context_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}',
                                                f'{PROJECT_ROOT}/results/context_graph/similarities/second_version/{mod}/{model}/validation/comb_{i}_{j}')



                        Preprocessor.build_csv_from_json_similarities(f'{PROJECT_ROOT}/datasets/context_graph',
                                                                      f'{PROJECT_ROOT}/results/context_graph/similarities/second_version/{mod}/{model}/validation/comb_{i}_{j}',
                                                                      f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx', choice)
                        """

                        """
                        access_logprobs_context(f'{PROJECT_ROOT}/inferring/context_graph/validation/second_version/{mod}/{model}/comb_{i}_{j}_logits',
                                                f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx')
                        """


                        MetricsCalculator.main_metrics(f'{PROJECT_ROOT}/results/context_graph/metrics/second_version/{mod}/{model}/validation/results_{i}_{j}.xlsx', list_d, choice, 0.80, 0.00, i, j)
                        
                        
                for d in list_d:
                    print(d)












