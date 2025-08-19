from fastapi import FastAPI
from pydantic import BaseModel
import json
from ingestion_pipeline import ingestion
from querying_pipeline import querying
from deletion_pipeline import deletion

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (any frontend)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

class IngestionRequest(BaseModel):
    doc_id: int 
    doc_name: str
    metadata: dict
    entities: dict
    pages: list[dict]
    
class IngestionResponse(BaseModel):
    doc_id: int  
    doc_name: str
    metadata: dict
    entities: dict
    pages: list[dict]
    vector_upload_count: int
    index_name: str
    namespace: str

class QueryingRequest(BaseModel):
    query: str 
    metadata: dict
    entities: dict

class QueryingResponse(BaseModel):
    query: str
    metadata: dict
    entities: dict
    response: str
    references: list[dict]

class DeletionRequest(BaseModel):
    doc_id: str

class DeletionResponse(BaseModel):
    doc_id: str
    deleted: bool
    comments: str

# --------------------------------- INGESTION ROUTE ----------------------------------------

@app.post("/ingest", response_model = IngestionResponse)
def ingest_text(request: IngestionRequest):
    """API endpoint to summarize text using the existing module."""
    
    input_data = request.dict()
    with open("ingest_input.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = ingestion(input_data)

    with open("ingest_output.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

# --------------------------------- QUERYING ROUTE ----------------------------------------

@app.post("/query", response_model = QueryingResponse)
def query_text(request: QueryingRequest):
    """API endpoint to summarize text using the existing module."""
    
    input_data = request.dict()
    with open("query_input.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = querying(input_data)

    with open("query_output.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

# --------------------------------- DELETION ROUTE ----------------------------------------

@app.post("/delete", response_model = DeletionResponse)
def delete_text(request: DeletionRequest):
    """API endpoint to summarize text using the existing module."""
    
    input_data = request.dict()
    with open("delete_input.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = deletion(input_data)

    with open("delete_output.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

# --------------------------------- HOME ROUTE ----------------------------------------
    
@app.get("/")
def home():
    return {"message": "RAG API IS RUNNING!"}
