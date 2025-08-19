import time
import math
import os
from pinecone import Pinecone
from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeEmbeddings
# from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain.schema import Document
from constants.constants import OPENAI_API_KEY, PINECONE_API_KEY, CLOUD, REGION, INDEX_NAME, EMBEDDING_MODEL_NAME, METRIC, NAMESPACE, WAIT_FOR_INGESTION
from utils.chunking import chunking
from tenacity import retry, wait_exponential, stop_after_attempt

MAX_WAIT_TIME = 300
POLL_INTERVAL = 5
BATCH_SIZE = 250
MAX_TOKENS_PER_MINUTE = 250000

@retry(wait=wait_exponential(multiplier=1, min=5, max=60), stop=stop_after_attempt(3))
def upload_batch_to_pinecone(batch, index_name, embeddings, namespace):
    """ Uploads a batch of documents to Pinecone with retry logic """
    PineconeVectorStore.from_documents(
        documents=batch,
        index_name=index_name,
        embedding=embeddings,
        namespace=namespace
    )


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
    
    print(f"*** (ingestion_handler.py): Chunk size: {len(chunks)} ***")

    # need to set the metadata field of Document...
    documents = [
        Document(
            page_content = chunk['text'],
            metadata = {
                'doc_id': json_data['doc_id'],
                'doc_name': json_data['doc_id'],
                'page_number': chunk['page_number'],
                **json_data.get("metadata", {}),
                **json_data.get("entities", {})
            }
        )
        for chunk in chunks
    ]
    
    initial_vector_count = int(index.describe_index_stats()['total_vector_count'])

    # the Pinecone API key needs to be set as environment variables for the from_document() to run successfully..
    os.environ['PINECONE_API_KEY'] = PINECONE_API_KEY

    #docsearch = PineconeVectorStore.from_documents(
    #    documents = documents,
    #    index_name = INDEX_NAME,
    #    embedding = embeddings,
    #    namespace = namespace
    #)

    total_batches = math.ceil(len(documents) / BATCH_SIZE)

    for i in range(total_batches):
        batch = documents[i * BATCH_SIZE:(i + 1) * BATCH_SIZE]
        print(f"Uploading batch {i + 1}/{total_batches} ({len(batch)} vectors)...")
        
        try:
            upload_batch_to_pinecone(batch, INDEX_NAME, embeddings, namespace)
        except Exception as e:
            print(f"Batch {i + 1} failed: {e}")
            continue

        # Dynamically calculate wait time based on tokens used
        estimated_tokens = sum(len(doc.page_content.split()) for doc in batch)
        wait_time = (estimated_tokens / MAX_TOKENS_PER_MINUTE) * 60
        print(f"Waiting {wait_time:.2f} seconds to respect rate limit...")
        time.sleep(wait_time)   


    #print(f"*** ingestion_handler.py: waiting for the ingestion completion for {WAIT_FOR_INGESTION} seconds ***")
    #time.sleep(WAIT_FOR_INGESTION)


    print("*** (ingestion_handler.py): Waiting for ingestion to complete dynamically ***")

    start_time = time.time()
    while time.time() - start_time < MAX_WAIT_TIME:
        current_vector_count = int(index.describe_index_stats()['total_vector_count'])
        if current_vector_count >= initial_vector_count + len(chunks):
            print(f"*** Ingestion complete. Total vectors: {current_vector_count} ***")
            break
        time.sleep(POLL_INTERVAL)

    if current_vector_count < initial_vector_count + len(chunks):
        print(f"*** (ingestion_handler.py): MAX_TIMED_OUT.. Total ingested: {current_vector_count - initial_vector_count} / {len(chunks)} ***")

    print(f"*** (ingestion_handler.py): Index describe: {index.describe_index_stats()} ***")

    vector_upload_count = int(index.describe_index_stats()['total_vector_count'])
    return vector_upload_count
