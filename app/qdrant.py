from qdrant_client import QdrantClient
from qdrant_client.http import models
import numpy as np
import os

class VectorStore:
    def __init__(self, collection_name="spotify_songs_collection"):
        self.client = QdrantClient(
            url=os.getenv('QDRANT_CLUSTER_URL'),
            api_key=os.getenv('QDRANT_API_KEY')
        )
        #  self.client = QdrantClient(
        #    "localhost",
        #    vector_size=1536
        #  )
        self.collection_name = collection_name
        self.id_counter = 1 # This is to track auto-increment IDs

    def init_collection(self, vector_size=384):
        """
        This function initializes the Qdrant collection.
        """
        try:
            collections = self.client.get_collections()
            collection_exists = any(
                collection.name == self.collection_name 
                for collection in collections.collections
            )

            if not collection_exists:
                print(f"Creating new collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=vector_size,
                        distance=models.Distance.COSINE
                    )
                )
                print("Collection created!")
                return True
            else:
                print(f"Collection {self.collection_name} already exists")
                try:
                    results = self.client.scroll(
                        collection_name=self.collection_name,
                        limit=1000,
                        with_payload=False,
                        with_vectors=False
                    )
                    if results[0]:
                        max_id = max(point.id for point in results[0])
                        self.id_counter = max_id + 1
                        print(f"Continuing from ID: {self.id_counter}")
                except:
                    self.id_counter = 1
                return True

        except Exception as e:
            print(f"Error initializing collection: {e}")
            return False
        
    def add_songs(self, songs_data):
        """
        This function adds songs to the Qdrant collection
        """
        try:
            points = []

            for song in songs_data:
                point = models.PointStruct(
                    id=self.id_counter,
                    vector=song['vector'],
                    payload=song['payload'],
                    # payload={
                    #     **song['payload'],
                    #     'original_spotify_id': song['id']
                    # }
                )
                points.append(point)
                self.id_counter += 1

            self.client.upsert(
               collection_name=self.collection_name,
               points=points
         )
            return True 
        except Exception as e:
            print(f"Error adding songs to Qdrant: {e}")
            return False
    
    def search_songs(self, query_vector, limit=5):
        """
        This function searches for songs (but a limit of 5 songs per search)
        """
        try:
            search_result = self.client.search(
                collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
            )
            return search_result
        except Exception as e:
            print(f"Error searching songs in Qdrant: {e}")
            return []
        
    def find_by_spotify_id(self, spotify_id):
        """
        This function finds spotify tracks/songs by IDs
        """
        try:
            result = self.client.scroll(
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="original_spotify_id",
                            match=models.MatchValue(value=spotify_id)
                        )
                    ]
                ),
                limit=1
            )
            return result[0][0] if result[0] else None
        except Exception as e:
            print(f"Error finding song by Spotify ID: {e}")
            return None
        
    def get_collection_info(self):
        """
        This function gets info about Qdrant collection 
        """
        try:
            info = self.client.get_collection(self.collection_name)
            return info
        except Exception as e:
            print(f"Error getting collection info: {e}")
            return None
        
    def count_points(self):
        """
        This function counts total points in the Qdrant collection
        """
        try:
            info = self.client.get_collection(self.collection_name)
            return info.points_count
        except Exception as e:
            print(f"Error counting points: {e}")
            return 0
        

    def remove_duplicates(self):
        """
        This function removes duplicate songs from the Qdrant collection
        based on the 'spotify_id' field in the payload.
        """
        try:
            print("Fetching all points from the Qdrant collection...")
            seen_spotify_ids = set()
            duplicate_ids = []

            # Paginate through all points
            offset = None
            while True:
                result = self.client.scroll(
                    collection_name=self.collection_name,
                    limit=100,  # Fetch points in smaller batches
                    with_payload=True,
                    with_vectors=False,
                    offset=offset  # Use offset for pagination
                )

                points = result[0]
                offset = result[1]  # Update offset for the next batch

                if not points:
                    break  # Exit loop if no more points

                for point in points:
                    spotify_id = point.payload.get('spotify_id')
                    if spotify_id in seen_spotify_ids:
                        duplicate_ids.append(point.id)  # Mark duplicate for deletion
                    else:
                        seen_spotify_ids.add(spotify_id)

            if duplicate_ids:
                print(f"Found {len(duplicate_ids)} duplicate songs. Deleting...")
                self.client.delete(
                    collection_name=self.collection_name,
                    points_selector=models.PointIdsList(ids=duplicate_ids)
                )
                print(f"✅ Deleted {len(duplicate_ids)} duplicate songs.")
            else:
                print("No duplicates found in the collection.")

        except Exception as e:
            print(f"Error removing duplicates: {e}")


    def delete_collection(self):
        """
        Deletes the entire collection from the Qdrant database.
        """
        try:
            self.client.delete_collection(self.collection_name)
            print(f"✅ Collection '{self.collection_name}' deleted successfully.")
        except Exception as e:
            print(f"❌ Error deleting collection '{self.collection_name}': {e}")