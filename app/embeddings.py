from sentence_transformers import SentenceTransformer 
from dotenv import load_dotenv


load_dotenv()

def get_embeddings(text):
  """
  this function converts text like name of songs, etc into embeddings using an LLM
  """
  model = SentenceTransformer('thuan9889/llama_embedding_model_v1')
  response = model.encode(text)
  print(response)
  return response