from fastapi import FastAPI
from pydantic import BaseModel
from not_main import doc_validation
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
class DocValidationRequest(BaseModel):
    doc_id: int 
    doc_name: str
    metadata: dict
    entities: dict
    repetition: int
    pages: list[dict]
    
    
# define the response model
class DocValidationResponse(BaseModel):
    doc_id: int  
    doc_name: str
    metadata: dict
    entities: dict
    repetition: int
    pages: list[dict]
    validation_score: float


@app.post("/doc-validation", response_model=DocValidationResponse)
def summarize_text(request: DocValidationRequest):
    """API endpoint to summarize text using the existing module."""
    
    # write input_data to input_data.json
    input_data = request.dict()
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = doc_validation(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data


@app.get("/")
def home():
    return {"message": "DOC VALIDATION API IS RUNNING!"}
