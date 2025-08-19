from constants.constants import INDEX_NAME, NAMESPACE, OPENAI_API_KEY, PINECONE_API_KEY, EMBEDDING_MODEL_NAME, CLOUD, REGION, METRIC, TOP_K_RETRIEVAL
from prompts.prompts import RAG_PROMPT
from langchain_openai import ChatOpenAI
from pinecone import Pinecone
from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeEmbeddings
# from langchain_openai import OpenAIEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


def make_global():
    pc = Pinecone(PINECONE_API_KEY)
    spec = ServerlessSpec(cloud = CLOUD, region = REGION)
    embeddings = PineconeEmbeddings(
        model = EMBEDDING_MODEL_NAME,
        pinecone_api_key = PINECONE_API_KEY
    )
    # embeddings = OpenAIEmbeddings(model="text-embedding-ada-002", openai_api_key=OPENAI_API_KEY)
    if INDEX_NAME in pc.list_indexes().names():
        index = pc.Index(INDEX_NAME)
        namespace = NAMESPACE
    globals().update(locals())



def get_query_embeddings(query):

    query_embeddings = embeddings.embed_query(query)
    # print(f"QUERY EMBEDDINGS: {query_embeddings}")
    return query_embeddings


def fetch_relevant_informations(json_data, top_k = TOP_K_RETRIEVAL):

    query = json_data['query']

    metadata = json_data["metadata"]
    entities = json_data["entities"]

    filter_dict = {}
    if metadata is not None and metadata is not {}:
        for key, value in metadata.items():
            if value is not None:
                filter_dict[key] = value

    if entities is not None and entities is not {}:
        for key, value in entities.items():
            if value is not None:
                filter_dict[key] = value


    query_embeddings = get_query_embeddings(query)
    if INDEX_NAME in pc.list_indexes().names():
        index = pc.Index(INDEX_NAME)
        namespace = NAMESPACE
        response = index.query(
            vector = query_embeddings,
            top_k = top_k,
            namespace = namespace,
            include_metadata = True,
            filter=filter_dict  # 👈 Filter added here
        )
    else:
        return []
        
    doc_id_list = []
    for chunk in response['matches']:
        doc_id_list.append(int(chunk['metadata']['doc_id']))

    return doc_id_list


def execute_search_handler(json_data):
    
    make_global()
    doc_id_list = fetch_relevant_informations(json_data)
    return doc_id_list
