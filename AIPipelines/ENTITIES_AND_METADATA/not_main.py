import json
from handlers.entities_extraction_handler import execute_entities_extraction
from handlers.metadata_extraction_handler import execute_metadata_extraction

from constants.constants import MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F

def entity_and_metadata_extraction(json_data):

    entities_response = execute_entities_extraction(json_data, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F)
    metadata_response = execute_metadata_extraction(json_data, MAX_TOKEN_LIMIT, SENTENCE_OVERLAP, OUTPUT_LIMIT_I, OUTPUT_LIMIT_F)
    json_data["entities"] = entities_response   # adding new <key: value> pair
    json_data["metadata"] = metadata_response   # adding new <key: value> pair

    return json_data
