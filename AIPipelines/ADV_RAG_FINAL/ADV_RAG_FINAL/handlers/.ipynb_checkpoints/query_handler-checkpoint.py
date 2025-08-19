from constants.constants import INDEX_NAME, NAMESPACE, OPENAI_API_KEY, PINECONE_API_KEY, EMBEDDING_MODEL_NAME, CLOUD, REGION, METRIC, TOP_K_RETRIEVAL
from prompts.prompts import RAG_PROMPT
from langchain_openai import ChatOpenAI
from pinecone import Pinecone
from pinecone import ServerlessSpec 
from langchain_pinecone import PineconeEmbeddings
# from langchain_openai import OpenAIEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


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

def get_query_embeddings(query):

    query_embeddings = embeddings.embed_query(query)
    # print(f"QUERY EMBEDDINGS: {query_embeddings}")
    return query_embeddings


def fetch_relevant_informations(query, top_k = TOP_K_RETRIEVAL):
    
    query_embeddings = get_query_embeddings(query)
    if INDEX_NAME in pc.list_indexes().names():
        response = index.query(
            vector = query_embeddings,
            top_k = top_k,
            namespace = namespace,
            include_metadata = True  
        )
    else:
        return {'context': 'NO CONTEXT', 'references': []}
        
    context = ""
    references_set = set()
    for chunk in response['matches']:
        context += f"***** PAGE NUMBER: {chunk['metadata']['page_number']} *****\n"
        context += f"{chunk['metadata']['text']}\n\n"
        references_set.add(chunk['metadata']['page_number'])

    references = list(references_set)
    for i in range(len(references)):
        references[i] = int(references[i])

    return {'context': context, 'references': references}


def execute_query_handler(json_data):

    query = json_data['query']
    context_and_references = fetch_relevant_informations(query)
    context = context_and_references['context']
    references = context_and_references['references']

    prompt_template = PromptTemplate(
        template = RAG_PROMPT,
        input_variables = ['query', 'context']
    )

    llm = ChatOpenAI(
        openai_api_key = OPENAI_API_KEY,
        model_name = 'gpt-4o',
        temperature = 0.001
    )

    chain = prompt_template | llm | StrOutputParser()
    response = chain.invoke(input = {'query': query, 'context': context})

    return {'response': response, 'references': references}