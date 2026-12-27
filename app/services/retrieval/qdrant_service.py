import logfire

from qdrant_client import QdrantClient

from qdrant_client.http import models
from app.config import settings
from app.services.retrieval.embedding import embed_query,get_embedding_model


# initialize Qdrant client
client=QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)

def search_enterprise_knowledge(query:str, limit:int =8):
    """
    performs a high precision search in the enterprise knowledge base.
    Use the mordern query_points interface.
    """
    try:
        query_vector=embed_query(query)

        # using query_points- the mordern standard for qdrant
        response= client.query_points(
            collection_name=settings.QDRANT_COLLECTION,
            query=query_vector,
            limit=limit,
            with_payload=True # JSON
        )
        results = []
        for res in response.points:
                    results.append({
                        "content": res.payload.get("text", ""),
                        "source": res.payload.get("source", "Unknown"),
                        "score": res.score
                    })
                
        return results
    except Exception as e:
                logfire.error(f"❌ Qdrant Search Failed: {e}")
                return []
        
