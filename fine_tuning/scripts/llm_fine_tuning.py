from pathlib import Path
import json
import os

import time
import openai
import seaborn as sns
import pandas as pd
import pickle as pk
from mistralai import Mistral
import google.generativeai as genai
from inferring.scripts.variables import json_campaign_validation, json_context_validation

PROJECT_ROOT = Path(__file__).resolve().parents[2]

prompt_context = """This is an Advanced Persistent Threat: {apt_name}. This is its description: {apt_description}. 

Use the following step-by-step guide to find, based on your knowledge, information about a specific Advanced Persistent Threat (APT), given its name and description.

Step 1 - Find the country of the APT, all the attack vectors employed by the APT, all the vulnerabilities exploited by the APT, the goal of the APT, and the label of the APT. 
         
         Note: - It is possible to have only one country. 
               - It is possible to have more than one vulnerability. 
               - It is possible to have more than one attack vector.
               - The name of the attack vector can be one of the followings: Credential Dumping, Command-Line Interface, Remote Desktop Protocol, Data from Local System, Data Compressed, Scripting, Process Discovery, Email Collection, Masquerading, System Network Connections Discovery, Account Discovery, Automated Collection, Pass the Hash, Network Share Discovery, System Service Discovery, System Network Configuration Discovery, Unknown, User Execution, Exploitation for Client Execution, Spearphishing Attachment, Web Service, External Remote Services, File and Directory Discovery, Obfuscated Files or Information, Standard Application Layer Protocol, Valid Accounts, Commonly Used Port, Registry Run Keys / Startup Folder, Remote File Copy, Scheduled Task, File Deletion, System Information Discovery, Data Encoding, Regsvr32, Rundll32, System Owner/User Discovery, DLL Side-Loading, Modify Registry, PowerShell, Drive-by Compromise, Modify Existing Service, Deobfuscate/Decode Files or Information, Hidden Window, Data Obfuscation, Replication Through Removable Media, Dynamic Data Exchange, Hidden Files and Directories, Timestomp, Spearphishing Link, Peripheral Device Discovery, Screen Capture, Indicator Removal on Host, Component Object Model Hijacking, Data from Information Repositories, Logon Scripts, Network Sniffing, Bootkit, Exploitation for Privilege Escalation, Exploitation for Defense Evasion, Access Token Manipulation, Data from Removable Media, Data Staged, Trusted Relationship, Communication Through Removable Media, Rootkit, Connection Proxy, Exploitation of Remote Services, Input Capture, Office Application Startup, Template Injection, Custom Cryptographic Protocol, Application Access Token, Steal Application Access Token, Accessibility Features, Bypass User Account Control, Windows Management Instrumentation Event Subscription, Software Packing, Multi-hop Proxy, Windows Management Instrumentation, Pass the Ticket, Domain Fronting, Standard Non-Application Layer Protocol, Shortcut Modification, Redundant Access, Graphical User Interface, Remote System Discovery, Uncommonly Used Port, Permission Groups Discovery, New Service, Multi-Stage Channels, Exfiltration Over Command and Control Channel, Create Account, Indicator Removal from Tools, Account Manipulation, Windows Admin Shares, Brute Force, Credentials in Files, Application Deployment Software, Web Shell, NTFS File Attributes, Binary Padding, Signed Script Proxy Execution, Mshta, Custom Command and Control Protocol, Network Service Scanning, Data Encrypted, Query Registry, Service Execution, File and Directory Permissions Modification, Exfiltration Over Alternative Protocol, Standard Cryptographic Protocol, Execution Guardrails, Audio Capture, Execution through API, Process Injection, Disk Structure Wipe, Code Signing, System Shutdown/Reboot, Clipboard Data, Runtime Data Manipulation, Transmitted Data Manipulation, Stored Data Manipulation, Data Encrypted for Impact, Data Destruction, Remote Services, Domain Generation Algorithms, Supply Chain Compromise, Resource Hijacking, Clear Command History, Fallback Channels, Compiled HTML File, System Time Discovery, Data from Network Shared Drive, Disabling Security Tools, Remote Access Tools, CMSTP, Security Software Discovery, XSL Script Processing, Signed Binary Proxy Execution, Spearphishing via Service, Forced Authentication, Taint Shared Content, Component Firmware, Input Prompt, Video Capture, Application Shimming, Virtualization/Sandbox Evasion, Process Hollowing, AppCert DLLs, Automated Exfiltration, Change Default File Association, Browser Extensions, Application Window Discovery, Multiband Communication, Service Stop, Disk Content Wipe, BITS Jobs, Component Object Model and Distributed COM, Compile After Delivery, Credentials from Web Browsers, Exploit Public-Facing Application, Password Policy Discovery, Hooking, Image File Execution Options Injection, DLL Search Order Hijacking, Windows Remote Management, Data Transfer Size Limits, Network Share Connection Removal, Winlogon Helper DLL, PowerShell Profile.
               - It is possible to have only one goal.
               - The goal of the APT can be one of the followings: 'spy', 'criminal', 'terrorist', 'nation-state', 'crime-syndicate', 'activist'.
               - The APT can have only one label. 
               - The label of the APT can be one of the followings: 'espionage,sabotage', 'espionage', 'espionage,financial gain,sabotage', 'financial gain', 'sabotage', 'espionage,financial gain'.
               - Each node will have an id, composed of the acronym of the node and the number of the entity. 
 
Step 2 - Return the information filling in this JSON format:   
 
          "nodes": {{
             "APT": [
                 {{
                     "name": "", // name of the APT
                     "goals": "", // goal of the APT
                     "labels": "", // type of the APT
                     "id": "APT1", // id of the APT
                 }}
             ]
             "country": [
                 {{
                     "name": "", // name of the country the APT is from
                     "id": "country1" // id of the country
                 }}
             ], 
             "attack_vector": [
                 {{
                     "name": "", // name of the attack vector                                       
                     "id": "attack_vector1" // id of the attack vector
                 }}, 
                 {{
                     "name": "", // name of the attack vector
                     "id": "attack_vector2" // id of the attack vector
                 }}
             ]
             "vulnerability": [
                 {{
                     "name": "CVE-yyyy-", // name of the vulnerability                                                  
                     "id": "vulnerability1" // id of the vulnerability
                 }},
                 {{                                                          
                     "name": "CVE-yyyy-", // name of the vulnerability                                                   
                     "id": "vulnerability2" // id of the vulnerability
                 }}
             ]                                      
         }}
"""

prompt_campaign = """Use the following step-by-step guide to extract information from cyber threat reports. 

Step 1 - Extract the starting date of the campaign, the Advanced Persistent Threats (APTs), the CVE codes of the vulnerabilities exploited by the APT, and the attack vectors which the APT used.

Note: - The name of the actor in the campaign and the name of the APT must be the same. 
      - If there is more than one date available list them all, but always convert them in the indicated format. 
      - Only extract the CVE which are directly attributed to the threat actor in the report. 
      - Only extract the attack vectors which are directly attributed to the threat actor in the report. 
      - It is possible to have more than one vulnerability. 
      - It is possible to have more than one attack vector. 
      - The name of the attack vector can only be one of the following: drive-by compromise, supply chain compromise, exploit public-facing application, spearphishing via service, spearphishing attachment, valid accounts, external remote services, spearphishing link.
      - In case the attack vector is unknown assign to it 'unknown'. 
      - Each node will have an id, composed of the acronym of the node and the number of the entity.
      - If you do not find the name of the attack vector or the vulnerability, do not create the dictionary in the belonging list.

Step 2 - Return the information filling in this JSON format: 

        {
            \"nodes\": {
                \"campaign\": [
                    {
                       \"actor\": \"\", // name of the threat actor
                       \"date_start\": ["yyyy-mm", "yyyy-mm"], // list of dates
                       \"id\": \"campaign1\" // id of the campaign
                    }
                ],
                \"APT\": [
                    {
                        \"name": \"\", // name of the threat actor
                        \"id": \"APT1\" // id of the APT
                    }
                ],
                \"attack_vector": [
                    {
                        \"name\": \"\",  // name of the attack vector
                        \"id\": \"attack_vector1\" // id of the attack vector
                    },
                    {
                       \"name\": \"\", // name of the attack vector
                       \"id\": \"attack_vector2\" // id of the attack vector
                    }            
               ],
               \"vulnerability\": [
                   {
                       \"name\": \"CVE-yyyy-\", // name of the vulnerability                                                  
                       \"id\": \"vulnerability1\" // id of the vulnerability
                   },
                   {                                                       
                       \"name\": \"CVE-yyyy-\", // name of the vulnerability                                                   
                       \"id\": \"vulnerability2\" // id of the vulnerability
                   }
               ]
            }
        }
"""

def dataset_preparation_inferring_openai(prompt, path_dataset):

    training_data = []

    for file in json_context_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            apt_name = json_graph["nodes"]["APT"][0]["name"]
            descr = json_graph["nodes"]["APT"][0]["description"]
            description = f"""\nThis is the description of the APT: {descr}"""

            prompt_modified = prompt.format(apt_name=apt_name)

            input = prompt_modified
            input += description

            del json_graph['relations']
            del json_graph['nodes']['labels']
            del json_graph['nodes']['goals']
            del json_graph['nodes']['APT'][0]['description']

            data_instance = {"messages": [{"role": "system", "content": "You are a Cyber Threat Intelligence (CTI) analyst."},
                                          {"role": "user", "content": prompt_modified},
                                          {"role": "assistant", "content": str(json_graph)}]}

            training_data.append(data_instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/context/data_openai_context.jsonl", "w", encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')


def dataset_preparation_retrieval_openai(prompt, path_dataset):
    training_data = []

    for file in json_campaign_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            title = json_graph["pdf_title"]

            if len(title) == 1:
                with open(f'{PROJECT_ROOT}/datasets/pdf_json/{title[0][:-4]}.json',
                          'rb') as json_file:
                    json_data = json.load(json_file)
                    text = json_data['text']
                    del json_graph["pdf_title"]
                    del json_graph["num_records"]
                    del json_graph["relations"]

                    data_instance = {"messages":
                                         [{"role": "system", "content": "You are a Cyber Threat Intelligence (CTI) analyst."},
                                          {"role": "user", "content": prompt},
                                          {"role": "user", "content": f"This is the cyber threat report: {text}"},
                                          {"role": "assistant", "content": str(json_graph)}]}

                    training_data.append(data_instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/campaign/data_openai_campaign.jsonl", "w", encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')

def dataset_preparation_inferring_gemini(prompt, path_dataset):

    role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst.\n"
    training_data = []

    for file in json_context_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            apt_name = json_graph["nodes"]["APT"][0]["name"]
            descr = json_graph["nodes"]["APT"][0]["description"]
            description = f"\nThis is the description of the APT: {descr}"

            prompt_modified = prompt.format(apt_name=apt_name)

            input = role_instruction
            input += prompt_modified
            input += description

            del json_graph['relations']
            del json_graph['nodes']['labels']
            del json_graph['nodes']['goals']
            del json_graph['nodes']['APT'][0]['description']

            output = str(json_graph)

            instance = {'contents': [{'role': 'user', 'parts': [{"text": input}]},
                                     {'role': 'model', 'parts': [{"text": output}]}]}

            training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/context/data_gemini_context.jsonl", "w", encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')

    return training_data

def dataset_preparation_retrieval_gemini(prompt, path_dataset):

    role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst.\n"
    training_data = []

    for file in json_campaign_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            title = json_graph['pdf_title']

            if len(title) == 1:
                with open(f'{PROJECT_ROOT}/datasets/pdf_json/{title[0][:-4]}.json',
                          'rb') as json_file:
                    json_data = json.load(json_file)
                    text = json_data['text']
                    del json_graph["pdf_title"]
                    del json_graph["num_records"]
                    del json_graph["relations"]

                    input = role_instruction
                    input += prompt
                    input += f"This is the cyber threat report: {text}"

                    output = str(json_graph)

                    instance = {'contents': [{'role': 'user', 'parts': [{"text": input}]},
                                             {'role': 'model', 'parts': [{"text": output}]}]}

                    training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/campaign/data_gemini_campaign.jsonl", "w", encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')

    return training_data

def dataset_preparation_inferring_mistral(prompt, path_dataset):
    role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst."
    training_data = []

    for file in json_context_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            apt_name = json_graph["nodes"]["APT"][0]["name"]
            descr = json_graph["nodes"]["APT"][0]["description"]
            description = f"\nThis is the description of the APT: {descr}"

            prompt_modified = prompt.format(apt_name=apt_name)
            prompt_modified += description

            del json_graph['relations']
            del json_graph['nodes']['labels']
            del json_graph['nodes']['goals']
            del json_graph['nodes']['APT'][0]['description']

            instance = {'messages': [{'role': 'system', 'content': role_instruction},
                                     {'role': 'user', 'content': prompt_modified},
                                     {'role': 'assistant', 'content': str(json_graph)}]}

            training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/context/data_mistral_context.jsonl", "w",
              encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')

def dataset_preparation_retrieval_mistral(prompt, path_dataset):

    files = os.listdir(path_dataset)

    print(len(files))

    role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst."
    training_data = []

    for file in json_campaign_validation:
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            title = json_graph['pdf_title']

            if len(title) == 1:
                with open(f'{PROJECT_ROOT}/datasets/pdf_json/{title[0][:-4]}.json',
                          'rb') as json_file:
                    json_data = json.load(json_file)
                    text = json_data['text']
                    del json_graph["pdf_title"]
                    del json_graph["num_records"]
                    del json_graph["relations"]

                    instance = {'messages': [{'role': 'system', 'content': role_instruction},
                                             {'role': 'user', 'content': prompt},
                                             {'role': 'user', 'content': f'This is the cyber threat report: {text}'},
                                             {'role': 'assistant', 'content': str(json_graph)}]}

                    training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/campaign/data_mistral_campaign.jsonl", "w",
              encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')


def dataset_preparation_retrieval_llama(prompt, path_dataset):
    training_data = []

    for file in json_campaign_validation:
        role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst.\n"
        with (open(f"{path_dataset}/{file}", "rb") as json_file):
            json_graph = json.load(json_file)

            title = json_graph['pdf_title']

            if len(title) == 1:
                with open(f'{PROJECT_ROOT}/datasets/pdf_json/{title[0][:-4]}.json',
                          'rb') as json_file:
                    json_data = json.load(json_file)
                    text = json_data['text']
                    del json_graph["pdf_title"]
                    del json_graph["num_records"]
                    del json_graph["relations"]

                    role_instruction += prompt
                    role_instruction += f'\nThis is the cyber threat report: {text}'

                    print(json_graph)

                    instance = {'text': role_instruction, 'assistant': str(json_graph)}

                    training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/campaign/data_llama_campaign.jsonl", "w",
              encoding="utf-8") as json_file:
        for line in training_data:
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')




def dataset_preparation_inferring_llama(prompt, path_dataset):
    training_data = []

    for i, file in enumerate(json_context_validation):
        role_instruction = "You are a Cyber Threat Intelligence (CTI) analyst.\n"
        with open(f"{path_dataset}/{file}", "rb") as json_file:
            json_graph = json.load(json_file)

            apt_name = json_graph["nodes"]["APT"][0]["name"]
            descr = json_graph["nodes"]["APT"][0]["description"]

            prompt_modified = prompt.format(apt_name=apt_name, apt_description=descr)

            # prompt_modified += description

            del json_graph['relations']
            del json_graph['nodes']['labels']
            del json_graph['nodes']['goals']
            del json_graph['nodes']['APT'][0]['description']

            role_instruction += prompt_modified

            print("Instruction: ", role_instruction)
            print("Graph: ", json_graph)

            instance = {'text': role_instruction, 'assistant': str(json_graph)}

            training_data.append(instance)

    with open(f"{PROJECT_ROOT}/fine_tuning/fine_tuning_dataset/dataset/context/data_llama_context.jsonl", "w",
              encoding="utf-8") as json_file:
        for i, line in enumerate(training_data):
            print(i)
            json.dump(line, json_file, ensure_ascii=False)
            json_file.write('\n')



if __name__ == '__main__':

    #data_tuning_campaign = dataset_preparation_retrieval_gemini(prompt_campaign, f"{PROJECT_ROOT}/datasets/campaign_graph")
    # data_tuning_context = dataset_preparation_inferring_gemini(prompt_context, f"{PROJECT_ROOT}/datasets/context_graph")

    #dataset_preparation_retrieval_openai(prompt_campaign, f"{PROJECT_ROOT}/datasets/campaign_graph")
    # dataset_preparation_inferring_openai(prompt_context, f"{PROJECT_ROOT}/datasets/context_graph")

    #dataset_preparation_retrieval_mistral(prompt_campaign, f"{PROJECT_ROOT}/datasets/campaign_graph")
    # dataset_preparation_inferring_mistral(prompt_context, f"{PROJECT_ROOT}/datasets/context_graph")

    dataset_preparation_retrieval_llama(prompt_campaign, f"{PROJECT_ROOT}/datasets/campaign_graph")
    dataset_preparation_inferring_llama(prompt_context, f"{PROJECT_ROOT}/datasets/context_graph")

