from fastapi import FastAPI
from pydantic import BaseModel
from not_main import classifier
import json
import subprocess  # to call the existing script

app = FastAPI()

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
    classification: str


@app.post("/classify", response_model=ClassificationResponse)
def classify_text(request: ClassificationRequest):
    """API endpoint to classify text using the existing module."""
    
    # write input_data to input_data.json
    input_data = request.dict()
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    # Run the existing classification module (assumes main.py reads input.json & writes output.json)
    # subprocess.run(["python", "/content/not_main.py"])

    output_data = classifier(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    # return {"query": output_data["new_query"]}
    return output_data


@app.get("/")
def home():
    return {"message": "Classification API is running!"}