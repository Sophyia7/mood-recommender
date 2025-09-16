# 🎵 Qdrant Spotify Mood-Based Song Recommender

A hackathon project for the [Qdrant Hackathon](https://try.qdrant.tech/hackathon-2025) that recommends Spotify songs based on your mood using vector similarity search!

---

## 🚀 What is this?

This is a Streamlit web app that lets you enter your mood in plain text (e.g., "chill but a little sad", "gym pump", "romantic dinner") and instantly get a list of Spotify tracks that match your vibe.

- **Vector Search:** Uses [Qdrant](https://qdrant.tech/) as a vector database to find similar songs.
- **Embeddings:** Converts your mood description into an embedding and finds the closest songs.
- **CrewAI:** Orchestrates the workflow using [CrewAI](https://www.crewai.com/open-source) agents and tools.
- **Spotify Data:** All song metadata comes from Spotify.

---

## 🛠️ How does it work?

1. **You enter your mood** in the app.
2. **CrewAI agents** analyze your mood and trigger a vector search.
3. **Your mood is embedded** and compared to song embeddings in Qdrant.
4. **The most similar songs** are returned, with Spotify links for easy access.

---

## 🧩 Tech Stack

- [Streamlit](https://streamlit.io/) – UI
- [CrewAI](https://www.crewai.com/open-source) – Agent orchestration
- [Qdrant](https://qdrant.tech/) – Vector database
- [Spotify Web API](https://developer.spotify.com/documentation/web-api/) – Song data
- [Gemini](https://ai.google.dev/gemini-api/docs) – LLM 
- Python 3.10+

---

## ⚡ Quickstart

1. **Clone this repo**
2. **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```
3. **Set up your environment**
    - Add your Spotify API credentials, Qdrant cluster ID and API key and Gemini LLM or you can use models from Ollama to a `.env` file.
4. **Run the app**
    ```bash
    streamlit run app/app.py
    ```

---

## 📝 Notes

- This project was built in a short time for the Qdrant Hackathon!
- The code uses CrewAI for agent-based orchestration and Qdrant for fast similarity search.
- All song data is from Spotify and is for demo purposes only.

---

## 🙏 Credits

- [Qdrant](https://qdrant.tech/)
- [CrewAI](https://www.crewai.com)
- [Spotify](https://spotify.com)
- [Streamlit](https://streamlit.io/)

---

## 💡 Hackathon Spirit

Built with 💚 for the Qdrant Hackathon.  
Feel free to fork, remix, and build on! 