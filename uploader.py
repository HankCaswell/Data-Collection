import os
from pinecone import Pinecone
import openai
import tiktoken
# 🔹 Set your API keys
PINECONE_API_KEY = "pcsk_6WnFDr_HKxH2prWTKnzZwezQuYYaA38YZjxTK1UVt57iSafNCRfLiSMEMHftMPqGDDzNPn"
PINECONE_INDEX_NAME = "my-ai"
OPENAI_API_KEY = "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"

# 🔹 Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

# 🔹 Check if the index exists, create it if needed
if PINECONE_INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=1536,  # Adjust based on embedding model (1536 for OpenAI ada-002)
        metric="cosine"
    )

# 🔹 Connect to the existing index
index = pc.Index(PINECONE_INDEX_NAME)

# 🔹 Tokenizer for chunking text efficiently
tokenizer = tiktoken.get_encoding("cl100k_base")  # GPT-4 tokenizer

# 🔹 Initialize OpenAI client
client = openai.OpenAI(api_key=OPENAI_API_KEY)

def chunk_text(text, max_tokens=500):
    """Splits large text into chunks within token limits."""
    words = text.split()
    chunks = []
    current_chunk = []
    current_token_count = 0

    for word in words:
        token_count = len(tokenizer.encode(word))
        if current_token_count + token_count > max_tokens:
            chunks.append(" ".join(current_chunk))
            current_chunk = [word]
            current_token_count = token_count
        else:
            current_chunk.append(word)
            current_token_count += token_count

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

def embed_text(text):
    """Generate embeddings using OpenAI API (New SDK)."""
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    return response.data[0].embedding

def upload_to_pinecone():
    """Reads Markdown files, splits them into chunks, embeds them, and uploads them to Pinecone."""
    input_dir = "sitreps"
    files = [f for f in os.listdir(input_dir) if f.endswith(".md")]

    for file in files:
        file_path = os.path.join(input_dir, file)
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        chunks = chunk_text(content)

        for i, chunk in enumerate(chunks):
            embedding = embed_text(chunk)
            doc_id = f"{file}-{i}"

            # Upload to Pinecone
            index.upsert(vectors=[(doc_id, embedding, {"source": file})])

        print(f"✅ Uploaded {len(chunks)} chunks from {file}")

if __name__ == "__main__":
    upload_to_pinecone()
    print("🎉 All documents uploaded successfully to Pinecone!")