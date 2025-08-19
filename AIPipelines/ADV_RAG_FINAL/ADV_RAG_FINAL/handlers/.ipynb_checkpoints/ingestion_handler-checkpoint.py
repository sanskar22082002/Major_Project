import time
import os
from pinecone import Pinecone
from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeEmbeddings
# from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain.schema import Document
from constants.constants import OPENAI_API_KEY, PINECONE_API_KEY, CLOUD, REGION, INDEX_NAME, EMBEDDING_MODEL_NAME, METRIC, NAMESPACE, WAIT_FOR_INGESTION
from utils.chunking import chunking

def execute_ingestion_handler(json_data):

    pc = Pinecone(PINECONE_API_KEY)
    spec = ServerlessSpec(cloud = CLOUD, region = REGION)
    embeddings = PineconeEmbeddings(
        model = EMBEDDING_MODEL_NAME,
        pinecone_api_key = PINECONE_API_KEY
    )
    # embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=OPENAI_API_KEY)

    
    namespace = NAMESPACE

    if INDEX_NAME in pc.list_indexes().names():
        pc.delete_index(INDEX_NAME)

    pc.create_index(
        name = INDEX_NAME,
        dimension = embeddings.dimension,
        # dimension = 1536,
        metric = METRIC,
        spec = spec
    )

    while not pc.describe_index(INDEX_NAME).status['ready']:
        time.sleep(1)

    index = pc.Index(INDEX_NAME)
    # index has been created...
    chunks = chunking(json_data)
    
    print(f"Chunk Size: {len(chunks)}")

    # need to set the metadata field of Document...
    documents = [
        Document(
            page_content = chunk['text'],
            metadata = {
                'page_number': chunk['page_number'] # can contains other metadatas as well..
            }
        )
        for chunk in chunks
    ]


    # the Pinecone API key needs to be set as environment variables for the from_document() to run successfully..
    os.environ['PINECONE_API_KEY'] = PINECONE_API_KEY

    docsearch = PineconeVectorStore.from_documents(
        documents = documents,
        index_name = INDEX_NAME,
        embedding = embeddings,
        namespace = namespace
    )
    print(f"*** ingestion_handler.py: waiting for the ingestion completion for {WAIT_FOR_INGESTION} seconds ***")
    time.sleep(WAIT_FOR_INGESTION)
    
    print(f"Index Describe: {index.describe_index_stats()}")
    
    vector_upload_count = int(index.describe_index_stats()['total_vector_count'])
    return vector_upload_count