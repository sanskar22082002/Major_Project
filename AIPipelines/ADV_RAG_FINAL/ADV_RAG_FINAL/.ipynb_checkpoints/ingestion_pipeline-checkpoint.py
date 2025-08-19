import json
import time
from handlers.ingestion_handler import execute_ingestion_handler
from constants.constants import INDEX_NAME, NAMESPACE
import numpy as np


def ingestion(json_data):

    print("*** ingestion_pipeline.py: starting the ingestion pipeline ***")

    # ------------------------ the ingestion pipeline -----------------------------

    # with open("ingest_input.json", "r") as file:
    #     json_data = json.load(file)

    vector_upload_count = execute_ingestion_handler(json_data)
    print(f"Type: {type(vector_upload_count)}, Count: {vector_upload_count}")
        
    json_data["vector_upload_count"] = vector_upload_count
    json_data["index_name"] = INDEX_NAME 
    json_data["namespace"] = NAMESPACE

    # with open("ingest_output.json", "w") as file:
    #     json.dump(json_data, file, indent = 4)    

    print("*** ingestion_pipeline.py: ingestion pipeline completed ***")
    return json_data