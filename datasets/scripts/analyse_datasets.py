from pathlib import Path
import os

import numpy as np
import pandas as pd
import json
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def manage_txt(dir):
    files = os.listdir(dir)[0:1]

    avg_mother = []
    for file in files:
        print("File: ", file)
        df = pd.read_csv(dir + file, header=None, names=["word", "tag"])

        # Step 2: Initialize variables to store the sentences
        sentences = []
        current_sentence = []

        # Step 3: Iterate through the DataFrame to group rows into sentences
        for _, row in df.iterrows():
            word = row["word"]

            # Add word to the current sentence
            current_sentence.append(word)

            if word == '.':
                sentences.append(len(current_sentence))
                current_sentence = []

        avg_mother.append(sum(sentences) / len(sentences))

    print("Avg number of words: ", round(sum(avg_mother) / len(files), 0))

if __name__ == '__main__':

    x = '2'
    # hu2024llm

    if x == '0':
        json_list = list(open(f'{PROJECT_ROOT}/datasets/other_datasets/hu2024llm/entity&relationship.jsonl', 'r'))
        total_words = sum([len(json.loads(json_str)['instruction'].split(' ')) for json_str in json_list])
        print("Average number of words hu2024llm: ", round(total_words / len(json_list), 0) * 4/3)

    elif x == '2':
        # liu2023constructing
        dir = f'{PROJECT_ROOT}/datasets/other_datasets/liu2023constructing/'
        files = os.listdir(dir)
        total_words = sum([len(json.load(open(dir + file, 'r'))['text'].split(' ')) for file in files])
        print("Average number of words for liu2023constructing: ", round(total_words / len(files), 0) * 4/3)

    elif x == '3':
        # wang2020dnrti
        dir = f'{PROJECT_ROOT}/datasets/other_datasets/wang2020dnrti/'
        files = os.listdir(dir)

        avg_mother = []
        for file in files:
            print("File: ", file)
            text = open(dir + file, 'r', encoding='utf-8').read()
            text = text.replace('B-Idus', '')
            text = text.replace('I-Idus', '')
            text = text.replace('B-OffAct', '')
            text = text.replace('I-OffAct', '')
            text = text.replace('B-HackOrg', '')
            text = text.replace('I-HackOrg', '')
            text = text.replace('B-OffAct', '')
            text = text.replace('B-SamFile', '')
            text = text.replace('I-SamFile', '')
            text = text.replace('B-SecTeam', '')
            text = text.replace('I-SecTeam', '')
            text = text.replace('B-Time', '')
            text = text.replace('I-Time', '')
            text = text.replace('B-Way', '')
            text = text.replace('I-Way', '')
            text = text.replace('B-Tool', '')
            text = text.replace('I-Tool', '')
            text = text.replace('B-Idus', '')
            text = text.replace('I-Idus', '')
            text = text.replace('B-Org', '')
            text = text.replace('I-Org', '')
            text = text.replace('B-Area', '')
            text = text.replace('I-Area', '')
            text = text.replace('B-Purp', '')
            text = text.replace('I-Purp', '')
            text = text.replace('B-Features', '')
            text = text.replace('I-Features', '')
            text = text.replace('B-Exp', '')
            text = text.replace('I-Exp', '')
            text = re.sub(r'O\n', '', text)
            text = re.sub(r'\n', '', text)
            text = re.sub(' ,', ',', text)
            text = re.sub(' ;', ';', text)

            #text = text.replace(r'O\n', '')  # Remove any remaining 'O' by itself
            sentences_file = re.split(r'\.', text)

            sentences = [sentence.strip() for sentence in sentences_file if sentence.strip()]

            total_words = sum([len(sentence.split(' ')) for sentence in sentences])
            avg_mother.append(round(total_words / len(sentences), 0))

        print("Avg number of words for wang2020dnrti: ", round(sum(avg_mother) / len(files), 0))

    elif x == '4':
        #alam2023looking ner
        dir = f"{PROJECT_ROOT}/datasets/other_datasets/alam2023looking/ner/dataset:150/"
        files = os.listdir(dir)

        avg_mother = []
        for file in files:
            print("File: ", file)
            text = open(dir + file, 'r', encoding='utf-8').read()

            text = text.replace('B-Malware', '')
            text = text.replace('I-Malware', '')
            text = text.replace('B-Malware', '')
            text = text.replace('I-Malware', '')
            text = text.replace('B-Organization', '')
            text = text.replace('I-Organization', '')
            text = text.replace('B-Location', '')
            text = text.replace('I-Location', '')
            text = text.replace('B-Threat', '')
            text = text.replace('I-Threat', '')
            text = text.replace('B-Application', '')
            text = text.replace('I-Application', '')

            text = re.sub(r'\tO\n', ' ', text)
            text = re.sub(r'\n', '', text)
            text = re.sub(r'\t', '', text)
            text = re.sub(' ,', ',', text)
            text = re.sub(' ;', ';', text)

            # text = text.replace(r'O\n', '')  # Remove any remaining 'O' by itself
            sentences_file = re.split(r'\.', text)

            sentences = [sentence.strip() for sentence in sentences_file if sentence.strip()]

            total_words = sum([len(sentence.split(' ')) for sentence in sentences])
            avg_mother.append(round(total_words / len(sentences), 0))

        print("Avg number of words for alam2023looking ner: ", round(sum(avg_mother) / len(files), 0) * 4/3)

        # attack pattern
        dir = f"{PROJECT_ROOT}/datasets/other_datasets/alam2023looking/attack_pattern/data/entity_extraction/"
        files = os.listdir(dir)

        avg_mother = []
        for file in files:
            text = open(dir + file, 'r', encoding='utf-8').read()

            text = text.replace('ATK', '')

            text = re.sub(r'O\n', ' ', text)
            text = re.sub(r'\n', '', text)
            text = re.sub(' ,', ',', text)
            text = re.sub(' ;', ';', text)

            sentences_file = re.split(r'\.', text)

            sentences = [sentence.strip() for sentence in sentences_file if sentence.strip()]

            total_words = sum([len(sentence.split(' ')) for sentence in sentences])
            avg_mother.append(round(total_words / len(sentences), 0))

        print("Avg number of words for alam2023looking attack_pattern entity: ", round(sum(avg_mother) / len(files), 0) * 4/3)

        # attack pattern sentence classification
        dir = f"{PROJECT_ROOT}/datasets/other_datasets/alam2023looking/attack_pattern/data/sentence_classification/"
        files = os.listdir(dir)

        avg_mother = []
        for file in files:
            file_csv = pd.read_csv(dir + file, sep='\t')
            file_csv['n_words'] = file_csv['text'].apply(lambda x: len(x.split(' ')))

            avg_mother.append(round(file_csv['n_words'].mean(), 0))

        print("Avg number of words for alam2023looking attack_pattern sentence classification: ",
              sum(avg_mother) / len(avg_mother) * 4/3)

        # RELATION EXTRACTION
        dir = f"{PROJECT_ROOT}/datasets/other_datasets/alam2023looking/relation_extraction/data:150/"
        files = os.listdir(dir)

        avg_mother = []
        for file in files:
            json_file = json.load(open(dir + file, 'r'))
            num_sentences = len(json_file)
            print(num_sentences)

            total_words = sum([len(sentence.split(' ')) for sentence in json_file])
            avg_mother.append(total_words / num_sentences)

        print("Avg number of words for alam2023looking relation extraction: ", round(sum(avg_mother) / len(avg_mother), 0) * 4/3)





