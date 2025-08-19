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
        return {'context': 'NO CONTEXT', 'references': []}
        
    context = ""
    ran_once = False
    references_dict = dict()
    for chunk in response['matches']:

        context += f"***** DOCUMENT NAME: {chunk['metadata']['doc_name']} *****\n"
        context += f"***** PAGE NUMBER: {chunk['metadata']['page_number']} *****\n"
        context += f"{chunk['metadata']['text']}\n\n"
        if references_dict[str(chunk['metadata']['doc_name'])] not in references_dict:
            references_dict[str(chunk['metadata']['doc_name'])] = set(int(chunk['metadata']['page_number']))
        else:
            references_dict[str(chunk['metadata']['doc_name'])].add(int(chunk['metadata']['page_number']))

    # references = list(references_dict)
    # for i in range(len(references)):
    #     references[i] = int(references[i])

    references_list = []
    for k, v in references_dict.items():
        temp_dict = {
            "doc_name": str(k),
            "page_number": list(v)
        }
        references_list.append(temp_dict)

    return {'context': context, 'references': references_list}


def execute_query_handler(json_data):
    
    make_global()
    context_and_references = fetch_relevant_informations(json_data)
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
