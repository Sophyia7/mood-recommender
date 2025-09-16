import streamlit as st
from dotenv import load_dotenv
from crew import create_music_crew
from qdrant import VectorStore
import ast
import re

load_dotenv()

@st.cache_resource
def init_music_crew():
    return create_music_crew()

music_crew = init_music_crew()

st.set_page_config(
    page_title="Mood-Based Song Generator",
    page_icon="🎵",
    layout="centered"
)

st.title("🎵 Mood-Based Song Recommendation")

mood = st.text_input(
    "How are you feeling today?",
    placeholder="e.g., chill but a little sad, gym pump, romantic dinner",
    key="mood_input"
)

@st.cache_resource
def init_vector_store():
    vs = VectorStore()
    vs.init_collection()
    return vs

vector_store = init_vector_store()

if mood:
    with st.spinner(f"Finding songs that match your '{mood}' mood..."):
        try:
            input_data = {"mood_description": mood}
            crew_output = music_crew.kickoff(input_data)

            def parse_agent_output(raw):
                code_block = re.search(r"```(?:python)?\s*([\s\S]*?)\s*```", raw)
                if code_block:
                    content = code_block.group(1).strip()
                    if not content:
                        return []  
                    raw = content

                match = re.search(r'(\[.*\])', raw, re.DOTALL)
                if match:
                    raw = match.group(1)
                try:
                    parsed = ast.literal_eval(raw)
                    if isinstance(parsed, list):
                        return parsed
                except Exception as e:
                    print(f"Parsing error: {e}")
                return []

            results = []
            if crew_output and getattr(crew_output, "tasks_output", None):
                last_task = crew_output.tasks_output[-1]
                raw = getattr(last_task, "raw", None)
                if raw:
                    results = parse_agent_output(raw)

            if not results:
                st.warning("No songs found matching your mood. Try a different description!")
                st.stop()

            st.success(f"🎵 Here are some songs that match your '{mood}' mood:")

            seen = set()
            for i, song in enumerate(results, 1):
                # Deduplicate by name+artist+album
                song_id = (song.get("name"), song.get("artist"), song.get("album"))
                if song_id in seen:
                    continue
                seen.add(song_id)

                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"""
                        ### #{i} {song.get('name', 'Unknown')}
                        **Artist:** {song.get('artist', 'Unknown')}  
                        **Album:** {song.get('album', 'N/A')}
                        **Popularity:** {song.get('popularity', 0)}/100  
                        **Release Date:** {song.get('release_date', 'N/A')}
                        **Match Score:** {song.get('score', 0):.1%}
                        """)
                        genres = song.get('artist_genres')
                        if genres:
                            st.write("**Genres:**", ", ".join(genres[:3]))
                        if song.get('preview_url'):
                            st.audio(song['preview_url'])
                    with col2:
                        if song.get('external_url'):
                            st.link_button("🎵 Listen on Spotify", song['external_url'])
                    st.divider()
        except Exception as e:
            st.error(f"Error searching songs: {str(e)}")
            print(f"Debug - Full error: {str(e)}")

with st.sidebar:
    st.header("More Song Stats")
    try:
        point_count = vector_store.count_points()
        st.metric("Songs Available on Qdrant", point_count)
    except:
        st.metric("Songs Available", "Loading...")

    st.markdown("---")
    st.markdown("**How this app works:**")
    st.markdown("1. Enter your mood")
    st.markdown("2. Your mood is converted to a vector")
    st.markdown("3. The vector is queried in a vector database to find similar songs")
    st.markdown("4. Matching songs are returned for you to listen to!")

