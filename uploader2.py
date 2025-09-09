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

# 🔹 Check if the index exists, create if needed
if PINECONE_INDEX_NAME not in pc.list_indexes().names():
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=1536,
        metric="cosine"
    )

# 🔹 Connect to the existing index
index = pc.Index(PINECONE_INDEX_NAME)

# 🔹 Tokenizer for chunking text efficiently
tokenizer = tiktoken.get_encoding("cl100k_base")

# 🔹 Initialize OpenAI client
client = openai.OpenAI(api_key=OPENAI_API_KEY)

def chunk_text(text, max_tokens=500):
    """Splits text into chunks for better retrieval."""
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
    """Generate embeddings using OpenAI API."""
    response = client.embeddings.create(
        model="text-embedding-ada-002",
        input=text
    )
    return response.data[0].embedding

def upload_sitreps():
    """Reads SitReps2SteerCos markdown files, processes them, and uploads to Pinecone with metadata."""
    input_dir = "sitreps"  # Directory containing the markdown files
    files = [f for f in os.listdir(input_dir) if f.endswith(".md")]

    for file in files:
        file_path = os.path.join(input_dir, file)
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        chunks = chunk_text(content)

        for i, chunk in enumerate(chunks):
            embedding = embed_text(chunk)
            doc_id = f"{file}-{i}"

            # Define pre_context and post_context
            pre_context = chunks[i - 1] if i > 0 else ""
            post_context = chunks[i + 1] if i < len(chunks) - 1 else ""

            # Upload to Pinecone with metadata
            index.upsert(vectors=[(
                doc_id,
                embedding,
                {
                    "text": chunk,
                    "order": i,
                    "source_url": f"https://www.sitreps2steercos.com/{file.replace('_', '/')}",
                    "pre_context": pre_context,
                    "post_context": post_context,
                    "source_description": "SitReps2SteerCos article"
                }
            )])

        print(f"✅ Uploaded {len(chunks)} chunks from {file} with correct metadata.")

if __name__ == "__main__":
    upload_sitreps()
    print("🎉 All SitReps2SteerCos articles uploaded successfully with metadata!")