import json
from fastapi import FastAPI
from pydantic import BaseModel
from not_main import ingest_pdf, query_pdf
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (any frontend)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

class ColpaliRequestIngestion(BaseModel):
    doc_id: str
    pdf_base64: str

class ColpaliResponseIngestion(BaseModel):
    doc_id: str
    num_pages: int
    status: str

class ColpaliRequestQuery(BaseModel):
    query: str

class ColpaliResponseQuery(BaseModel):
    query: str
    image_list: list[str]
    status: str

###############

@app.post("/ingest-pdf", response_model=ColpaliResponseIngestion)
def main_ingest_pdf(request: ColpaliRequestIngestion):
    """API endpoint to ingest the data."""

    input_data = request.dict()

    # write input_data to input_data.json
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = ingest_pdf(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

###############

@app.post("/query-pdf", response_model=ColpaliResponseQuery)
def main_query_pdf(request: ColpaliRequestQuery):
    """API endpoint to query the data."""

    input_data = request.dict()

    # write input_data to input_data.json
    with open("input_data.json", "w") as f:
        json.dump(input_data, f, indent = 4)

    output_data = query_pdf(input_data)

    # write output_data to output_data.json
    with open("output_data.json", "w") as f:
        json.dump(output_data, f, indent = 4)

    return output_data

###############

@app.get("/")
def home():
    return {"message": "DOC VALIDATION API IS RUNNING!"}