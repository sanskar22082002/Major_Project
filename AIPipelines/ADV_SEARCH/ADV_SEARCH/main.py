from fastapi import FastAPI
from pydantic import BaseModel
import json
from searching_pipeline import searching


from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (any frontend)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)


class SearchRequest(BaseModel):
    search_query: str 
    metadata: dict
    entities: dict

class SearchResponse(BaseModel):
    search_query: str
    metadata: dict
    entities: dict
    search_result: list

# --------------------------------- SEARCHING ROUTE ----------------------------------------

@app.post("/search", response_model = SearchResponse)
def search_repo(request: SearchRequest):
    """API endpoint to summarize text using the existing module."""
    
    input_data = request.dict()
    with open("search_input.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = searching(input_data)

    with open("search_output.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

# --------------------------------- HOME ROUTE ----------------------------------------
    
@app.get("/")
def home():
    return {"message": "SEARCH API IS RUNNING!"}
