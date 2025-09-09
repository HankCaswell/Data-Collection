import os
from pinecone import Pinecone

# 🔹 Set your API keys
PINECONE_API_KEY = "pcsk_6WnFDr_HKxH2prWTKnzZwezQuYYaA38YZjxTK1UVt57iSafNCRfLiSMEMHftMPqGDDzNPn"
PINECONE_INDEX_NAME = "my-ai"
OPENAI_API_KEY = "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"


# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

# Get index stats
stats = index.describe_index_stats()
print("📊 Pinecone Index Stats:", stats)
