from fastapi import FastAPI
from pydantic import BaseModel
from not_main import summarizer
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
class SummarizationRequest(BaseModel):
    doc_id: int 
    doc_name: str
    metadata: dict
    pages: list[dict]
    
    
# define the response model
class SummarizationResponse(BaseModel):
    doc_id: int  
    doc_name: str
    metadata: dict
    pages: list[dict]
    summarization: str


@app.post("/summarize", response_model=SummarizationResponse)
def summarize_text(request: SummarizationRequest):
    """API endpoint to summarize text using the existing module."""
    
    # write input_data to input_data.json
    input_data = request.dict()
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    # Run the existing summarization module (assumes main.py reads input.json & writes output.json)
    # subprocess.run(["python", "/content/not_main.py"])

    output_data = summarizer(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    # return {"query": output_data["new_query"]}
    return output_data


@app.get("/")
def home():
    return {"message": "Summarization API is running!"}
