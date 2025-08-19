import io
import os
import pickle
import torch
import time
import fitz
import base64
import threading
import stamina
import numpy as np
from tqdm import tqdm
from PIL import Image
from io import BytesIO
from datasets import Dataset
from datasets import load_dataset
from qdrant_client.http import models
from qdrant_client import QdrantClient
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from colpali_engine.models import ColPali, ColPaliProcessor

#######################################################################################################

batch_size = 4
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

def execute_ingestion(pdf_bytes):

    try:
        images = convert_pdf_to_images(pdf_bytes)
        images = [{"page": idx + 1, "image": img} for idx, img in enumerate(images)]
        dataset = Dataset.from_list(images)
        # During ingestion
        with open("dataset.pkl", "wb") as f:
            pickle.dump(dataset, f)

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = []
            with tqdm(total=len(dataset), desc="Indexing Progress") as pbar:
                for i in range(0, len(dataset), batch_size):
                    batch = dataset[i: i + batch_size]
                    futures.append(executor.submit(process_and_upsert_batch, i, batch))

                for future in as_completed(futures):
                    processed_count = future.result()
                    pbar.update(processed_count)

        print("Indexing Complete!")
        return 1
    except Exception as e:
        print(f"Error during PDF processing and indexing: {e}")
        return 0


@stamina.retry(on=Exception, attempts=3)
def upsert_to_qdrant(points):
    try:
        qdrant_client.upsert(
            collection_name=collection_name,
            points=points,
            wait=False,
        )
    except Exception as e:
        print(f"Error during upsert: {e}")
        return False
    return True

def process_and_upsert_batch(start_idx, batch):
    try:
        images = batch["image"]
        with torch.no_grad():
            batch_images = colpali_processor.process_images(images).to(colpali_model.device)
            image_embeddings = colpali_model(**batch_images)
        points = []
        for j, embedding in enumerate(image_embeddings):
            multivector = embedding.cpu().float().numpy().tolist()
            points.append(
                models.PointStruct(
                    id=start_idx + j,
                    vector=multivector,
                    payload={"source": "internet archive"},
                )
            )
        upsert_to_qdrant(points)
        print(f"Thread ID: {threading.get_ident()}")
        return len(points)
    except Exception as e:
        print(f"Error during upsert: {e}")
        return 0

def convert_pdf_to_images(pdf_bytes):
    images = []
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap()
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            images.append(img)

        return images
    except Exception as e:
        print(f"Error converting PDF: {e}")
        return []