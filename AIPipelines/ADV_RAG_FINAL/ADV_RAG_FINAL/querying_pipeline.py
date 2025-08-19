import json
import time
from handlers.query_handler import execute_query_handler

def querying(json_data):
    
    print("*** querying_pipeline.py: starting the querying pipeline ***")

    # ------------------------ the querying pipeline ------------------------------

    # with open("query_input.json", "r") as file:
    #     json_data = json.load(file)
    
    response  = execute_query_handler(json_data)

    llm_response = response['response']
    json_data['response'] = llm_response

    if llm_response == "Sorry! No relevant information found!":
        json_data['references'] = []
    else:
        json_data['references'] = response['references']

    # with open("query_output.json", "w") as file:
    #     json.dump(json_data, file)    
        
    print("*** querying_pipeline.py: querying pipeline completed ***")
    return json_data
