import json
import time
from handlers.deletion_handler import execute_deletion_handler

def deletion(json_data):
    
    print("*** deletion_pipeline.py: starting the deletion pipeline ***")

    # ------------------------ the deletion pipeline ------------------------------

    # with open("delete_input.json", "r") as file:
    #     json_data = json.load(file)
    
    json_data  = execute_deletion_handler(json_data)
    json_data['index_name'] = ''

    # with open("delete_output.json", "w") as file:
    #     json.dump(json_data, file, indent = 4)
        
    print("*** deletion_pipeline.py: deletion pipeline completed ***")
    return json_data
