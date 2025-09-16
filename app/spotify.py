import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from dotenv import load_dotenv

load_dotenv()

class SpotifyClient:
    def __init__(self):
        self.client_id = os.getenv('SPOTIPY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIPY_CLIENT_SECRET')
        
        auth_manager = SpotifyClientCredentials(
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        self.spotify = spotipy.Spotify(auth_manager=auth_manager)
        
    def search(self, q, type='track', limit=10, market=None):
        """Search for tracks"""
        return self.spotify.search(q=q, type=type, limit=limit, market=market)
    
    def get_track_with_artist_info(self, track_id):
        """Get track details with artist information including genres"""
        track = self.spotify.track(track_id)
        
        # Get artist details for genre information
        artist_id = track['artists'][0]['id']
        artist = self.spotify.artist(artist_id)
        
        # Combine track and artist data
        enhanced_track = {
            **track,
            'artist_genres': artist.get('genres', []),
            'artist_popularity': artist.get('popularity', 0),
            'artist_followers': artist.get('followers', {}).get('total', 0)
        }
        
        return enhanced_track
    
    def get_enhanced_tracks(self, track_ids):
        """Get multiple tracks with enhanced artist information"""
        enhanced_tracks = []
        for track_id in track_ids:
            try:
                enhanced_track = self.get_track_with_artist_info(track_id)
                enhanced_tracks.append(enhanced_track)
            except Exception as e:
                print(f"Error getting enhanced track {track_id}: {e}")
                continue
        return enhanced_tracks

def get_spotify_client():
    """Factory function to get Spotify client instance"""
    return SpotifyClient()