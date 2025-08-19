import base64
from handlers.ingestion_handler import execute_ingestion
from handlers.querying_handler import execute_querying

def ingest_pdf(input_data):

    try:
        pdf_bytes = base64.b64decode(input_data["pdf_base64"])
        res = execute_ingestion(pdf_bytes)
        if res == 1:
            status = "Success"
        else:
            status = "Failure"

        output_data = {
            "doc_id": input_data["doc_id"],
            "num_pages": 1,
            "status": status
        }
        return output_data

    except Exception as e:
        print(f"exception in not_main.ingest_pdf: {e}")
        err_json = {
            "doc_id": input_data["doc_id"],
            "num_pages": 0,
            "status": "Failure",
        }
        return err_json

########################################################################

def query_pdf(json_data):
    try:
        res = execute_querying(json_data["query"])
        json_data.update(res)
        json_data["status"] = 'Success'
        return json_data

    except Exception as e:
        print(f"exception in not_main.query_pdf: {e}")
        json_data["image_list"] = []
        json_data["status"] = 'Failure'
        return json_data