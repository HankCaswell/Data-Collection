import os
from pinecone import Pinecone

# 🔹 Set API Keys
PINECONE_API_KEY = "pcsk_6WnFDr_HKxH2prWTKnzZwezQuYYaA38YZjxTK1UVt57iSafNCRfLiSMEMHftMPqGDDzNPn"
PINECONE_INDEX_NAME = "my-ai"

# 🔹 Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

def update_metadata():
    """Updates metadata for existing vectors without re-uploading embeddings."""
    input_dir = "VASources2/merged"
    files = [f for f in os.listdir(input_dir) if f.endswith(".md")]

    for file in files:
        file_path = os.path.join(input_dir, file)

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        chunks = content.split("\n\n")  # Assuming chunks are separated by blank lines

        for i, chunk in enumerate(chunks):
            doc_id = f"{file}-{i}"

            # Define pre_context and post_context
            pre_context = chunks[i - 1] if i > 0 else ""
            post_context = chunks[i + 1] if i < len(chunks) - 1 else ""

            # Update metadata only
            index.update(id=doc_id, set_metadata={
                "text": chunk,
                "order": i,
                "source_url": f"https://www.va.gov/{file.replace('_', '/')}",  # Placeholder URL
                "pre_context": pre_context,
                "post_context": post_context,
                "source_description": f"VA Document: {file}"
            })

        print(f"✅ Updated metadata for {len(chunks)} chunks from {file}")

if __name__ == "__main__":
    update_metadata()
    print("🎉 Metadata updated successfully in Pinecone!")
