from pinecone import Pinecone
from constants.constants import PINECONE_API_KEY

def execute_deletion_handler(json_data):

    pc = Pinecone(PINECONE_API_KEY)
    INDEX_NAME = json_data["index_name"]
    
    if INDEX_NAME in pc.list_indexes().names():
        pc.delete_index(INDEX_NAME)
        json_data['deleted'] = True
        json_data['comments'] = f"index with the name {INDEX_NAME} did exist and now deleted successfully."
    else:
        json_data['deleted'] = True
        json_data['comments'] = f"index with the name {INDEX_NAME} does not exist."

    return json_data
