import tiktoken
from handlers.map_reduce_handler import execute_map_reduce
from utils.doc_validation_utility import validate_docs


def count_tokens(text):
    tokenizer = tiktoken.encoding_for_model('gpt-4o')
    return len(tokenizer.encode(text))


def execute_doc_validation(json_data, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F):
    repetitions = json_data['repetition']
    repetitions = int(repetitions)
    doc_pages = json_data['pages']
    context = ""
    for page in doc_pages:
        context += f"*** Page Number: {page['page_number']} ***\n" + f"{page['text']}\n\n"

    total_token = count_tokens(str(context))
    if total_token < MAX_TOKEN_LIMIT:
        print(f"\n\n**** TOTAL-TOKENS: {total_token} | RECURSIVE MAP-REDUCE NOT USED (ENTITIES EXTRN.) ****\n\n")
    else:
        context = execute_map_reduce(context, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F)

    validation_score = 0
    for i in range(repetitions):
        print(f'{i+1}th iteration..')
        validation_score += int(validate_docs(context))

    validation_score = float(validation_score / repetitions)
    return validation_score


