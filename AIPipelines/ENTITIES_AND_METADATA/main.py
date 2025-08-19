from fastapi import FastAPI
from pydantic import BaseModel
from not_main import entity_and_metadata_extraction
import json
import subprocess  # to call the existing script

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (any frontend)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)


# define the request model
class EntitiesMetadataRequest(BaseModel):
    doc_id: int 
    doc_name: str
    metadata: dict
    entities: dict
    pages: list[dict]
    
    
# define the response model
class EntitiesMetadataResponse(BaseModel):
    doc_id: int  
    doc_name: str
    metadata: dict
    entities: dict
    pages: list[dict]


@app.post("/entity-metadata", response_model=EntitiesMetadataResponse)
def summarize_text(request: EntitiesMetadataRequest):
    """API endpoint to summarize text using the existing module."""
    
    # write input_data to input_data.json
    input_data = request.dict()
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = entity_and_metadata_extraction(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data


@app.get("/")
def home():
    return {"message": "Entity and Metadata Extraction API is running!"}
