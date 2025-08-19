from fastapi import FastAPI
from pydantic import BaseModel
from not_main import classifier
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
class ClassificationRequest(BaseModel):
    doc_id: int 
    doc_name: str
    metadata: dict
    pages: list[dict]
    
    
# define the response model
class ClassificationResponse(BaseModel):
    doc_id: int  
    doc_name: str
    metadata: dict
    pages: list[dict]
    summarization: str
    classification: dict


@app.post("/classify", response_model=ClassificationResponse)
def classify_text(request: ClassificationRequest):
    """API endpoint to classify text using the existing module."""
    
    print(f"----- CLASSIFICATION MODULE -----")

    # write input_data to input_data.json
    print(f"*** main.py: saving input_data into input_data.json ***")
    input_data = request.dict()
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    # Run the existing classification module (assumes main.py reads input.json & writes output.json)
    # subprocess.run(["python", "/content/not_main.py"])
    
    print(f"*** main.py: processing classification task ***")
    output_data = classifier(input_data)

    # write output_data to output_data.json
    print(f"*** main.py: saving output_data to output_data.json")
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    # return {"query": output_data["new_query"]}
    return output_data


@app.get("/")
def home():
    return {"message": "classification api is running!"}
