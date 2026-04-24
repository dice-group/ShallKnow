
## Triple Extaction Prompt
```
"[INST]
Your task is to extract knowledge triples from the text.

A knowledge triple has the form:
(1) subject, (2) predicate, (3) object.

Use ONLY the entities from the provided list as subjects and objects.  
Do NOT invent, modify, or infer entities that are not in the list.  
Predicates must be short relational phrases taken directly from the text.

-- Example ---
Text: Audi AG is a German automobile manufacturer owned by Volkswagen Group and headquartered in Ingolstadt.
Entities: ["Audi", "German", "automobile manufacturer", "luxury vehicle", "Volkswagen Group", "Ingolstadt", "Bavaria"]

Valid Output:(json)
[
  {"subject": "Audi", "predicate": "country", "object": "German"},
  {"subject": "Audi", "predicate": "owned by", "object": "Volkswagen Group"},
  {"subject": "Audi", "predicate": "headquarters location", "object": "Ingolstadt"}
]

--- Example Ends ---

--- Your Task ---
Extract all knowledge triples from the following text: {claim}

Use ONLY these entities as subjects and objects: {entities}

Output requirements:
- Output MUST be a valid JSON list.
- NO explanations, NO reasoning, NO commentary.
- Do NOT generate new entities or alter existing ones.
- Output must be strictly machine-readable JSON.
[/INST]
```


## Text Simplification Prompt
```
Read the content below and write one natural, coherent paragraph using only information that clearly involves the following entities: {entities}.
Do not include anything unrelated to these entities.
Write only in plain, fluent sentences. No lists, no formatting, no commentary, no subheadings.
Include only explicit facts from the text that directly or indirectly describe or relate the entities.
Do not add new information, do not infer missing details, and do not use external knowledge.

Content:
{page_content}

Ensure that any information in the text about the target entities is preserved in the paragraph. Use only information explicitly present in the content.
```
