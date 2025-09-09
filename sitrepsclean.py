import os
from pinecone import Pinecone

# 🔹 Set API Keys
PINECONE_API_KEY = "pcsk_6WnFDr_HKxH2prWTKnzZwezQuYYaA38YZjxTK1UVt57iSafNCRfLiSMEMHftMPqGDDzNPn"
PINECONE_INDEX_NAME = "my-ai"

# 🔹 Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

def get_sitreps_vectors():
    """Retrieve all SitReps2SteerCos vectors from Pinecone (those missing metadata)."""
    response = index.describe_index_stats()
    vector_count = response['total_vector_count']
    
    print(f"📊 Total vectors in index: {vector_count}")

    # Retrieve all vectors (limiting to a high number for large batches)
    vectors = index.query(
        vector=[0] * 1536,  # Placeholder query vector
        top_k=min(10_000, vector_count),  # Fetch as many as possible
    )

    # Filter only vectors related to SitReps2SteerCos
    sitreps_vectors = [v["id"] for v in vectors["matches"] if "sitreps" in v["id"].lower()]
    
    print(f"📌 Found {len(sitreps_vectors)} SitReps2SteerCos vectors needing metadata updates.")
    return sitreps_vectors

def update_sitreps_metadata():
    """Updates metadata for SitReps2SteerCos vectors."""
    sitreps_vectors = get_sitreps_vectors()

    for i, vector_id in enumerate(sitreps_vectors):
        # Define pre_context and post_context
        pre_context = sitreps_vectors[i - 1] if i > 0 else ""
        post_context = sitreps_vectors[i + 1] if i < len(sitreps_vectors) - 1 else ""

        # Update metadata for each vector
        index.update(id=vector_id, set_metadata={
            "source_url": f"https://www.sitreps2steercos.com/{vector_id.replace('_', '/')}",
            "source_description": "SitReps2SteerCos article",
            "order": i,
            "pre_context": pre_context,
            "post_context": post_context
        })

        print(f"✅ Updated metadata for {vector_id}")

if __name__ == "__main__":
    update_sitreps_metadata()
    print("🎉 Metadata updated for all SitReps2SteerCos articles in Pinecone!")
