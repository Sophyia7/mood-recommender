from dotenv import load_dotenv
from app.spotify import get_spotify_client
from app.qdrant import VectorStore
from app.embeddings import get_embeddings
import time

load_dotenv()

def create_enhanced_song_payload(track):
    """Create song payload using rich metadata instead of audio features"""
    return {
        'spotify_id': track['id'],
        'name': track['name'],
        'artist': track['artists'][0]['name'],
        'album': track['album']['name'],
        'preview_url': track['preview_url'],
        'external_url': track['external_urls']['spotify'],
        'popularity': track['popularity'],
        'duration_ms': track['duration_ms'],
        'explicit': track['explicit'],
        'release_date': track['album'].get('release_date', ''),
        'artist_genres': track.get('artist_genres', []),
        'artist_popularity': track.get('artist_popularity', 0),
        'artist_followers': track.get('artist_followers', 0),
        'album_type': track['album'].get('album_type', ''),
        'total_tracks': track['album'].get('total_tracks', 0)
    }


def create_embedding_text(track):
    """Create rich text for embeddings using available metadata"""
    
    # Basic track info
    text_parts = [
        track['name'],
        track['artists'][0]['name'],
        track['album']['name']
    ]
    
    # Add genre information (this is the key replacement for audio features)
    genres = track.get('artist_genres', [])
    if genres:
        text_parts.extend(genres)
    
    # Add descriptive terms based on metadata
    if track['popularity'] > 70:
        text_parts.append('popular mainstream hit')
    elif track['popularity'] < 30:
        text_parts.append('underground indie alternative')
    else:
        text_parts.append('mid-tier rising')
    
    if track['explicit']:
        text_parts.append('explicit lyrics')
    
    # Add album type context
    album_type = track['album'].get('album_type', '')
    if album_type == 'single':
        text_parts.append('single release')
    elif album_type == 'album':
        text_parts.append('full album')
    elif album_type == 'compilation':
        text_parts.append('compilation greatest hits')
    
    # Add era context based on release date
    release_date = track['album'].get('release_date', '')
    if release_date:
        year = release_date[:4] if len(release_date) >= 4 else ''
        if year:
            try:
                year_int = int(year)
                if year_int < 1980:
                    text_parts.append('vintage classic retro')
                elif year_int < 1990:
                    text_parts.append('80s eighties retro')
                elif year_int < 2000:
                    text_parts.append('90s nineties nostalgia')
                elif year_int < 2010:
                    text_parts.append('2000s millennium')
                elif year_int < 2020:
                    text_parts.append('2010s decade')
                else:
                    text_parts.append('modern contemporary current')
            except ValueError:
                pass
    
    # Add popularity context
    artist_popularity = track.get('artist_popularity', 0)
    if artist_popularity > 80:
        text_parts.append('superstar mega famous')
    elif artist_popularity > 60:
        text_parts.append('well-known established')
    elif artist_popularity > 40:
        text_parts.append('emerging rising')
    else:
        text_parts.append('indie underground')
    
    return ' '.join(text_parts)

def main():
    spotify = get_spotify_client()
    vector_store = VectorStore()
    
    # Initialize Qdrant collection
    print("Initializing Qdrant collection...")
    if not vector_store.init_collection():
        print("Failed to initialize collection. Exiting.")
        return

    # New: List of genres to search for actual songs
    genres_to_search = [
        # Original genres
        "pop", "rock", "hip hop", "r&b", "electronic", "dance", "indie", "alternative",
        "jazz", "blues", "classical", "country", "folk", "reggae", "latin", "afrobeats",
        "k-pop", "bollywood", "metal", "punk", "gospel", "soul", "funk", "disco",
        "synthwave", "lo-fi", "dubstep", "acoustic", "prog rock", "trap", "house", "techno",
        "ambient", "soundtrack", "world music", "new age", "children's music", "holiday",
        "punk rock", "hard rock", "soft rock", "emo", "grunge", "ska", "bluegrass", "celtic",
        "post-rock", "shoegaze", "math rock", "noise rock", "industrial", "goth", "new wave",
        
        # Additional contemporary genres
        "indie pop", "indie folk", "bedroom pop", "art pop", "hyperpop", "dream pop",
        "drill", "uk drill", "phonk", "cloud rap", "melodic rap", "mumble rap",
        "alt r&b", "neo soul", "future bass", "tropical house", "deep house",
        "drum and bass", "jungle", "breakbeat", "garage", "grime",
        
        # Additional rock subgenres
        "psychedelic rock", "garage rock", "blues rock", "folk rock", "indie rock",
        "metal core", "death metal", "black metal", "doom metal", "symphonic metal",
        "progressive metal", "nu metal", "alternative metal", "stoner rock", "desert rock",
        
        # Additional electronic/dance genres
        "trance", "psytrance", "hardstyle", "eurodance", "breakcore", "IDM",
        "electroswing", "vaporwave", "chillwave", "witch house", "glitch", "footwork",
        "minimal techno", "tech house", "acid house", "electro pop",
        
        # World/Regional genres
        "j-pop", "j-rock", "mandopop", "cantopop", "turkish pop", "russian pop",
        "reggaeton", "bachata", "salsa", "merengue", "cumbia", "tango",
        "african pop", "highlife", "soukous", "amapiano", "arabesque", "raï",
        
        # Traditional/Folk genres
        "americana", "traditional folk", "irish folk", "scottish folk",
        "flamenco", "fado", "klezmer", "balkan", "nordic folk", "aboriginal",
        "native american", "gamelan", "indian classical", "persian classical",
        
        # Jazz and related genres
        "bebop", "swing", "big band", "fusion", "smooth jazz", "acid jazz",
        "latin jazz", "modal jazz", "free jazz", "contemporary jazz", "jazz funk",
        
        # Experimental/Avant-garde
        "avant-garde", "experimental", "musique concrete", "minimalism",
        "contemporary classical", "microtonal", "spectral music", "noise music",
        "free improvisation", "sound art"
    ]

    songs_data = []
    batch_size = 25  # Process in smaller batches
    seen_spotify_ids = set() # To track unique songs and avoid duplicates

    for genre in genres_to_search: # Loop through genres instead of moods
        print(f"\nSearching for top {genre} songs...")
        try:
            # Search for popular tracks within the genre
            results = spotify.search(q=f"top {genre} songs", type='track', limit=10) # Increased limit per genre
            
            for track in results['tracks']['items']:
                try:
                    if track['id'] in seen_spotify_ids:
                        print(f"Skipping duplicate: {track['name']}")
                        continue

                    # Get enhanced track data with artist genres
                    print(f"Processing: {track['name']} by {track['artists'][0]['name']}")
                    enhanced_track = spotify.get_track_with_artist_info(track['id'])
                    
                    # Create rich embedding text (removed 'mood' parameter)
                    text_for_embeds = create_embedding_text(enhanced_track)
                    embeds = get_embeddings(text_for_embeds)
                    
                    # Create song data
                    song_data = {
                        'vector': embeds,
                        'payload': create_enhanced_song_payload(enhanced_track) # spotify_id is now inside payload
                    }
                    songs_data.append(song_data)
                    seen_spotify_ids.add(enhanced_track['id']) # Add to seen IDs

                    print(f"✓ Added: {enhanced_track['name']} (Genres: {enhanced_track.get('artist_genres', [])[:3]})")
                    
                    # Upload in batches to avoid memory issues
                    if len(songs_data) >= batch_size:
                        print(f"\n📤 Uploading batch of {len(songs_data)} songs to Qdrant...")
                        vector_store.add_songs(songs_data)
                        print("✅ Batch uploaded successfully!")
                        songs_data = []  # Reset for next batch
                    
                    # Rate limiting to respect Spotify API
                    time.sleep(0.2)
                    
                except Exception as e:
                    print(f"❌ Error processing track {track['name']}: {e}")
                    continue
                    
        except Exception as e:
            print(f"❌ Error processing genre {genre}: {e}")
            continue

    # Upload any remaining songs
    if songs_data:
        print(f"\n📤 Uploading final batch of {len(songs_data)} songs...")
        vector_store.add_songs(songs_data)
        print("✅ Final batch uploaded!")

    print("\n🎉 ALL DONE! Qdrant has been populated with enhanced Spotify data!")
    print(f"Total unique songs added: {len(seen_spotify_ids)}")

if __name__ == "__main__":
    main()