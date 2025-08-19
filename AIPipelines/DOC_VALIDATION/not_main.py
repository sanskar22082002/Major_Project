from handlers.doc_validation_handler import execute_doc_validation
from constants.constants import MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F

def doc_validation(json_data):

    doc_validation_score = execute_doc_validation(json_data, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F)
    json_data["validation_score"] = float(doc_validation_score)   # adding new <key: value> pair

    return json_data
