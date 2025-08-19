import tiktoken
from handlers.map_reduce_handler import execute_map_reduce
from utils.entities_extraction_utility import extract_entities

def count_tokens(text):
    tokenizer = tiktoken.encoding_for_model('gpt-4o')
    return len(tokenizer.encode(text))


def execute_entities_extraction(json_data, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F):
    doc_pages = json_data["pages"]
    context = ""
    for page in doc_pages:
        context += f"*** Page Number: {page['page_number']} ***\n" + f"{page['text']}\n\n"

    total_token = count_tokens(str(context))
    if total_token < MAX_TOKEN_LIMIT:
        print(f"\n\n**** TOTAL-TOKENS: {total_token} | RECURSIVE MAP-REDUCE NOT USED (ENTITIES EXTRN.) ****\n\n")
    else:
        context = execute_map_reduce(context, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F)

    entities = extract_entities(context)
    return dict(entities)
