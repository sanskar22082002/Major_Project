import json
import time
from handlers.search_handler import execute_search_handler

def searching(json_data):
    
    print("*** saerching_pipeline.py: starting the querying pipeline ***")

    search_result = []
    search_result = execute_search_handler(json_data)

    json_data['search_result'] = search_result

    print("*** searching_pipeline.py: searching pipeline completed ***")
    return json_data
