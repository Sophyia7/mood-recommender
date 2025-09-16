from crewai import Crew, Task, Agent, LLM, Process
from crewai.tools import tool
from embeddings import get_embeddings
from qdrant import VectorStore

def create_music_crew():
    # model = LLM(
    #     model="ollama/llama3.1:8b",
    #     base_url="http://localhost:11434"
    # )

    model = LLM(
        model="gemini/gemini-2.0-flash",
        temperature=0.1,
    )

    @tool("Search Vector Store")
    def search_vector_store(query: str) -> list:
        """
        Search the vector store for similar songs using the query text.
        Args:
            query (str): The query text to search for similar songs
        Returns:
            list: List of matching songs with metadata
        """
        try:
            print(f"Searching for: {query}")  # Debug logging
            vector_store = VectorStore()
            embedding = get_embeddings(query)
            results = vector_store.search_songs(embedding, limit=15)
            # Convert ScoredPoint objects to dicts
            song_list = []
            for point in results:
                song_list.append({
                    "name": point.payload.get("name"),
                    "artist": point.payload.get("artist"),
                    "album": point.payload.get("album"),
                    "external_url": point.payload.get("external_url"),
                    "preview_url": point.payload.get("preview_url"),
                    "popularity": point.payload.get("popularity"),
                    "release_date": point.payload.get("release_date"),
                    "explicit": point.payload.get("explicit"),
                    "score": point.score,
                })
            return song_list
        except Exception as e:
            print(f"Search error: {str(e)}")
            return []

    mood_agent = Agent(
        role="Mood Analyzer",
        goal="Understand the user's mood based on their input and provide appropriate responses.",
        backstory="You are a friendly and empathetic assistant who can analyze the user's mood from their messages.",
        llm=model,
        verbose=True
    )

    search_agent = Agent(
        role="Song Searcher",
        goal="Search the Qdrant vector database using embeddings and filters to find songs that match the user's mood.",
        backstory="You are an expert in searching and retrieving songs based on user preferences and moods.",
        llm=model,
        tools=[search_vector_store],
        verbose=True
    )

    mood_task = Task(
        description=(
            "Analyze the input mood_description: '{mood_description}'\n"
            "Return a structured JSON with mood analysis including:\n"
            "- primary_mood: main emotional state\n"
            "- genres: suggested music genres\n"
            "- intensity: how intense the mood is (low/medium/high)"
        ),
        agent=mood_agent,
        expected_output="JSON with mood analysis"
    )

    search_task = Task(
        description=(
            "Using the mood_description '{mood_description}', "
            "call the search_vector_store tool with the mood description directly. "
            "Return ONLY the raw output from the tool, as a valid Python list string. "
            "Do NOT add any explanation, commentary, or extra formatting."
            "Do NOT wrap the output in any other structure."
            "After calling the tool, output ONLY the tool's result. Do NOT add any text, explanation, formatting, or commentary before or after the result. "
            "Output ONLY the Python list string returned by the tool."
        ),
        agent=search_agent,
        expected_output="A valid Python list of song dicts, as returned by the tool."
    )

    crew = Crew(
        agents=[mood_agent, search_agent],
        tasks=[mood_task, search_task],
        verbose=True,
        process=Process.sequential
    )

    return crew