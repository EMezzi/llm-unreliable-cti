from pathlib import Path
import os
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]

def count_tokens():
    total_word_count, total_token_count, max_tokens = 0, 0, 0
    total_reports = len(os.listdir(f'{PROJECT_ROOT}/datasets/pdf_json/'))
    print("Total reports: ", total_reports)
    for i, report in enumerate(os.listdir(f'{PROJECT_ROOT}/datasets/pdf_json/')):
        try:
            with open(f'{PROJECT_ROOT}/datasets/pdf_json/{report}', 'rb') as json_file:
                text = json.load(json_file)['text']
                text = text.strip("")

                word_count = len(text.split(' '))
                token_count = int(word_count * 1.33)

                if max_tokens < word_count:
                    max_tokens = word_count

                total_word_count += int(word_count)
                total_token_count += int(token_count)

        except Exception as e:
            print(f"Exception {e}")

    return (total_word_count, total_token_count, total_word_count / total_reports,
            total_token_count / total_reports, max_tokens)


if __name__ == '__main__':
    total_word_count, total_token_count, average_word_count, average_token_count, max_tokens = count_tokens()
    print("Total word count: ", total_word_count)
    print("Total number of tokens: ", total_token_count)
    print("Average word count: ", average_word_count)
    print("Average token count: ", average_token_count)
    print("Max number of words: ", max_tokens)