import io
import os
import torch
import time
import base64
import pickle
from qdrant_client.http import models
from qdrant_client import QdrantClient
from colpali_engine.models import ColPali, ColPaliProcessor

#######################################################################################################

QDRANT_API_KEY = ""
os.environ["QDRANT_API_KEY"] = QDRANT_API_KEY
qdrant_client = QdrantClient(
    url="",
    api_key=os.environ["QDRANT_API_KEY"],
)
collection_name = "reg_intel"
existing_collections = qdrant_client.get_collections().collections
existing_collection_names = [c.name for c in existing_collections]
if collection_name in existing_collection_names:
    qdrant_client.delete_collection(collection_name)
    time.sleep(5)
qdrant_client.create_collection(
    collection_name=collection_name,
    on_disk_payload=True,  # store the payload on disk
    vectors_config=models.VectorParams(
        size=128,
        distance=models.Distance.COSINE,
        on_disk=True,  # move original vectors to disk
        multivector_config=models.MultiVectorConfig(
            comparator=models.MultiVectorComparator.MAX_SIM
        ),
        quantization_config=models.BinaryQuantization(
            binary=models.BinaryQuantizationConfig(
                always_ram=True  # keep only quantized vectors in RAM
            ),
        ),
    ),
)
model_name = "vidore/colpali-v1.3"
colpali_model = ColPali.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,
    device_map="cuda:0",
)
colpali_processor = ColPaliProcessor.from_pretrained(model_name)

#######################################################################################################




def execute_querying(query_text):

    with torch.no_grad():
        batch_query = colpali_processor.process_queries([query_text]).to(
            colpali_model.device
        )
        query_embedding = colpali_model(**batch_query)

    multivector_query = query_embedding[0].cpu().float().numpy().tolist()
    start_time = time.time()
    search_result = qdrant_client.query_points(
        collection_name=collection_name,
        query=multivector_query,
        limit=10,
        timeout=100,
        search_params=models.SearchParams(
                exact=True,
            quantization=models.QuantizationSearchParams(
                ignore=False,
                rescore=True,
                oversampling=2.0,
            )
        )
    )
    end_time = time.time()

    elapsed_time = end_time - start_time
    print(f"Search completed in {elapsed_time:.4f} seconds")

    print(qdrant_client.count(collection_name=collection_name))
    print(f"Count Results Returned: {len(search_result.points)}")

    # During querying
    with open("dataset.pkl", "rb") as f:
        dataset = pickle.load(f)

    image_list = []
    for i in range(len(search_result.points)):
        idx = search_result.points[i].id
        image = dataset[idx]["image"]  # PIL.Image.Image
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        image_list.append(image_base64)

    return {
        "image_list": image_list,
    }