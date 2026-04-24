import json
import logging
# import ollama
# import requests
import os
import re
import subprocess
import requests
# from ollama import Client
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity



model_id = "mistralai/Mixtral-8x7B-v0.1"
# tokenizer = AutoTokenizer.from_pretrained(model_id)
#
# model = AutoModelForCausalLM.from_pretrained(model_id)


from nltk.tokenize import sent_tokenize
def tokenize_into_sentences(paragraph):
    sentences = sent_tokenize(paragraph)
    return sentences



def is_contextual_match(string1, string_list, similarity_threshold=0.5):
    def is_abbreviation(s, word):
            # Checks if 's' is an abbreviation of 'word'
        it = iter(word)
        return all(char in it for char in s)

        # Calculate cosine similarity scores
        # Create a list containing the input string followed by the string list
    if not isinstance(string1,str):
        return False
    if isinstance(string_list,str)==True:
        string_list = [string_list]
    documents = [string1] + list(string_list)  # Ensure we are working with a list
    if len(documents)<2:
        return False
    # print("document"+str(documents))
    cosine_failed = False
    try:
        vectorizer = CountVectorizer().fit_transform(documents)
        vectors = vectorizer.toarray()
        cosine_sim = cosine_similarity(vectors)
    except:
        cosine_failed = True

        # Check the similarity score of the string against each string in the list
    for i, candidate in enumerate(string_list):
            # Check for contextual match (substring match)
        if string1 in candidate:
            return True

            # Check if the string is an abbreviation of any string in the list
        if is_abbreviation(string1, candidate):
            return True

            # Check if the string is a subset (set of characters present in the list element)
        if set(string1).issubset(set(candidate)):
            return True

            # Check cosine similarity score
        if not cosine_failed and cosine_sim[0][i + 1] >= similarity_threshold:  # i + 1 because the first row is the input string
            return True

        # If no matches found, return False
    return False
# llama3:70b
# mixtral:8x7b
# deepseek-r1:7b
class LLMStanceDetector:
    def __init__(self,
                 entities: list,
                 claim: str, model: str = "mistral",
                 url: str = "http://localhost:11436/api/chat",
                 port: str="11434"):
        self.entities = entities
        # self.client = Client(host='http://localhost:'+port)
        self.model = model
        self.url = url
        record_delimiter = ","
        

        self.cot_prompt = (
            "[INST] Your task is to extract knowledge triples from text."
            " A knowledge triple consists of three elements: (1) Subject, (2) Predicate, (3) Object."
            " Subjects and objects must be entities from the provided list, and the predicate represents the relation between them."
            " Think step by step before extracting the triples."

            "\n### Example ###"
            "\nText: Audi AG is a German automobile manufacturer that designs, engineers, produces, markets and distributes luxury vehicles."
            "\nEntities: [\"Audi\", \"German\", \"automobile manufacturer\", \"luxury vehicle\", \"Volkswagen Group\", \"Ingolstadt\", \"Bavaria\"]"

            "\nStep 1 - Identify entity types:"
            "\n - \"Automobile manufacturer\" is a concept."
            "\n - \"Luxury vehicle\" is a concept."

            "\nStep 2 - Identify potential relations:"
            "\n - Possible predicates: [\"country\", \"owned by\", \"headquarters location\"]"

            "\nStep 3 - Extract triples:"
                "\n ```json"
            "\n [{\"subject\": \"Audi\", \"predicate\": \"Country\", \"object\": \"Germany\"},"
            "\n  {\"subject\": \"Audi\", \"predicate\": \"Owned by\", \"object\": \"Volkswagen Group\"},"
            "\n  {\"subject\": \"Audi\", \"predicate\": \"Headquarters location\", \"object\": \"Ingolstadt\"}]"
            "\n ```"
            "\n### Example Ends ###"

            "\n### Your Task ###"
            f"\n Extract knowledge triples from the following text: {claim}"
            f"\n Use only these entities as subjects and objects: {str(entities)}"
            f"\n You are strictly not allowed to use any other entities."
            f"\n Do not generate new text, omit information, or use any external knowledge other than the provided text,"
            f"\n Output must be a valid JSON list in machine-readable format."
            f"\n Do not include explanations, reasoning, or additional text."
            f"\n [/INST]"
        )


    def remove_thinking_part(self, response):
        """
        Removes LLM thinking parts (handles unclosed tags and some variations).
        """
        # Handles <think>...</think>, <reasoning>...</reasoning>, and unclosed tags
        cleaned = re.sub(
            r'(<think>|<reasoning>|<internal>).*?(</think>|</reasoning>|</internal>|$)',
            '',
            response,
            flags=re.DOTALL
        )
        return cleaned.strip()
    def get_response_from_api_call(self):
        """
        :param text: String representation of an OWL Class Expression
        """
        # Define the URL and data payload

        url = os.environ.get('OLLAMA_URL', default='http://localhost:11434/api/generate')
        model = os.environ.get('MODEL',default='llama3.3:70b')


        data = {
            "model": model,
            "prompt": self.cot_prompt,
            "stream": False,
            "keep_alive": -1,
            "temperature": 0
        }

        # Send the POST request with JSON data
        response = requests.post(url, json=data)
        # response = requests.post(self.api_url, headers=headers, data=json.dumps(payload))

        # if response.status_code == 200:
        #     res =  response.json().get("choices", [{}])[0].get("message", {}).get("content", "No response received.")
        # else:
        #     res = f"Error: {response.status_code}, {response.text}"
        # data = {
        #     "model": model,
        #     "prompt": self.cot_prompt,
        #     "stream": False,
        #     "keep_alive": -1,
        #     "temperature": 0
        # }
        #
        # # Send the POST request with JSON data
        # response = requests.post(url, json=data)
        if not response.content or response.status_code != 200:
            logging.error(f"API returned an empty response or error: {response.status_code} - {response.text}")
            return [{"head": "Unknown", "type": "not-related", "tail": "Unknown"}]

        try:
            res = response.content
            # try:
            #     json_str = json.loads(res.decode('utf-8'))  # Ensure proper decoding
            # except json.JSONDecodeError as e:
            #     logging.error(f"JSON decoding error: {e}, Response content: {res}")
            #     return [{"head": "Unknown", "type": "not-related", "tail": "Unknown"}]

            if str(res).startswith("b'"):
                json_str = json.loads(res)
                # if 'response' in json_str.keys():
                #     json_str = json_str['response']
                # Extract 'response' key if it exists
                if isinstance(json_str, dict) and "response" in json_str:
                    json_str = json_str["response"]
                    json_str = self.remove_thinking_part(json_str)
                json_str = str(json_str).replace("```json\\n", "").replace("```json","").replace("```","")
                json_str = json_str.replace("\\n", "")  # Remove unnecessary newlines
                if str(json_str).__contains__("]"):
                    json_str = json.loads(json_str)

                res = json_str
            else:
                if str(res).__contains__("]"):
                    res = json.loads(str(res['response']))

            # json_str = json.loads(json.loads(response.content)['response'])
        except json.JSONDecodeError as e:
            # Handle JSON decoding error
            logging.error(str(response.content).replace('\n',''))
            logging.error("JSON decoding error:", e)
            # logging.error("{\"head\": \"" + self.entities.pop() + "\", \"type\": \"not-related\", \"tail\": \"" + self.entities.pop() + "\"}")
            return "{\"head\": \"" + self.entities.pop() + "\", \"type\": \"not-related\", \"tail\": \"" + self.entities.pop() + "\"}"

        json_str = res
        if not isinstance(json_str,list):
            json_str = [json_str]

        triples = []
        logging.info("LLM returns output:"+str(json_str))
        for obj in json_str:
            # ent1 = self.entities.pop()
            # ent2 = self.entities.pop()
            if isinstance(obj,dict) and "subject" in obj.keys():
                if not is_contextual_match(obj["subject"],self.entities):
                    continue
                if isinstance(obj["subject"], str):
                    ent1 = obj["subject"]
            else:
                continue
            if isinstance(obj,dict) and "object" in obj.keys():
                if not is_contextual_match(obj["object"],self.entities):
                    continue
                if isinstance(obj["object"], str):
                    ent2 = obj["object"]
            else:
                continue

            if isinstance(obj,dict) and "predicate" in obj.keys() and obj["predicate"] != "null"  and obj.get("predicate") is not None:
                logging.info("The relation between entities:" + str(obj["predicate"]))
                logging.info("----------------------------------------LLM Ends----------------------------------------")
                # {'head': 'play on you', 'type': 'opposite of', 'tail': 'back'}
                if ent1 is not None and ent2 is not None:
                    triples.append("{\"head\": \"" + ent1 + "\", \"type\": \"" + obj[
                        "predicate"] + "\", \"tail\": \"" + ent2 + "\"}")
                else:
                    print(
                        f"Skipping triple due to None value: ent1={ent1}, predicate={obj.get('predicate')}, ent2={ent2}")

                # triples.append("{\"head\": \"" + ent1 + "\", \"type\": \"" + obj["predicate"] + "\", \"tail\": \"" + ent2 + "\"}")
            else:
                logging.info(obj)
                triples.append( "{\"head\": \"" + ent1 + "\", \"type\": \"not-related\", \"tail\": \"" + ent2 + "\"}")
        if len(triples) == 0:
            triples.append("{\"head\": \"" + self.entities.pop() + "\", \"type\": \"not-related\", \"tail\": \"" + self.entities.pop() + "\"}")
        return triples



    def get_line_from_file(self, file_path, search_pattern):
        # Define the grep command to search for the pattern in the file
        grep_command = ["grep", "-m", "1", search_pattern, file_path]

        # Execute the grep command
        result = subprocess.run(grep_command, capture_output=True, text=True)

        # Check if the command was successful
        if result.returncode == 0:
            # Extract and return the output line
            output_lines = result.stdout.splitlines()
            if output_lines:
                return output_lines[0]
            else:
                return None
        else:
            # Print an error message if the command failed
            print("Error executing grep command:", result.stderr)
            return None
