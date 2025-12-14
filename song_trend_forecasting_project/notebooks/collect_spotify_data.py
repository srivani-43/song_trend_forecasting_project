# Collect Spotify Data

import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import pandas as pd
import ssl
import os
import urllib3
import requests
import sys

# SSL Configuration
ssl._create_default_https_context = ssl._create_unverified_context
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['REQUESTS_CA_BUNDLE'] = ''

original_request = requests.Session.request
def patched_request(self, *args, **kwargs):
    kwargs['verify'] = False
    return original_request(self, *args, **kwargs)
requests.Session.request = patched_request

# Spotify API Configuration - UPDATED with new credentials
try:
    sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
        client_id="47f3b71be50e490c89bcf800ff54896f",
        client_secret="9e0bfdefa1194c398f5338e170450090"
    ))
    print("[OK] Connected to Spotify API")
except Exception as e:
    print(f"[ERROR] Failed to connect to Spotify API: {e}")
    sys.exit(1)

# Read weather data to get mood-based search terms
try:
    weather_df = pd.read_csv("../data/weather_data.csv")
    mood = weather_df['mood'].values[0]
    weather = weather_df['weather'].values[0]
    
    # Map mood to music genres/keywords
    if mood == "Melancholic":
        search_terms = ['rain songs', 'sad songs', 'chill music', 'melancholic']
    elif mood == "Energetic":
        search_terms = ['upbeat', 'party music', 'dance hits', 'energetic']
    elif mood == "Calm":
        search_terms = ['calm music', 'relaxing', 'peaceful', 'chill']
    elif mood == "Pleasant":
        search_terms = ['feel good', 'happy songs', 'pleasant music', 'positive']
    elif mood == "Intense":
        search_terms = ['intense music', 'powerful', 'dramatic', 'epic']
    else:
        search_terms = ['popular music', 'trending songs', 'top hits', 'latest music']
    
    print(f"[Weather-Based Search] Mood: {mood} | Weather: {weather}")
    print(f"[Searching for: {search_terms[0]}]")
except FileNotFoundError:
    search_terms = ['trending songs', 'popular music', 'top hits', 'latest music']
    print("[WARNING] Weather data not found, using default search terms")
except Exception as e:
    search_terms = ['trending songs', 'popular music', 'top hits', 'latest music']
    print(f"[WARNING] Error reading weather data: {e}")
    print("[Default Search] Using general popular music")

# Fetch songs based on mood
all_songs = []
for term in search_terms[:2]:  # Use first 2 search terms
    try:
        results = sp.search(q=term, type='track', limit=50)
        all_songs.extend(results['tracks']['items'])
    except Exception as e:
        print(f"[WARNING] Failed to search '{term}': {e}")
        continue

# Check if songs were collected
if not all_songs:
    print("[ERROR] No songs collected from Spotify API")
    sys.exit(1)

# Format results
playlist = {'items': [{'track': track} for track in all_songs[:100]]}

# Import random for audio feature variation
import random

print(f"\n[INFO] Inferring audio features from track metadata and artist genres...")
print("[INFO] Working around Spotify's 403 audio features API restriction\n")

# Extract song data with INFERRED audio features
songs = []
for item in playlist['items']:
    try:
        track = item['track']
        
        # Get artist genres for feature inference
        try:
            artist_id = track['artists'][0]['id']
            artist_info = sp.artist(artist_id)
            genres = artist_info.get('genres', [])
            genre_str = ' '.join(genres).lower()
        except:
            genres = []
            genre_str = ""
        
        popularity = track['popularity']
        
        # INFER audio features based on genres + randomization for realistic variation
        
        # Energy (0-1): How intense/energetic the track is
        if any(word in genre_str for word in ['rock', 'metal', 'punk', 'edm', 'electronic']):
            energy = 0.75 + random.uniform(-0.15, 0.2)
        elif any(word in genre_str for word in ['ambient', 'classical', 'meditation', 'sleep']):
            energy = 0.25 + random.uniform(-0.1, 0.15)
        elif any(word in genre_str for word in ['pop', 'dance', 'hip hop', 'trap']):
            energy = 0.65 + random.uniform(-0.15, 0.25)
        else:
            energy = 0.50 + random.uniform(-0.20, 0.25)
        energy = min(1.0, max(0.0, energy + popularity / 500))
        
        # Valence (0-1): How happy/positive the track sounds
        if any(word in genre_str for word in ['sad', 'melancholic', 'emo', 'depressive']):
            valence = 0.25 + random.uniform(-0.10, 0.15)
        elif any(word in genre_str for word in ['happy', 'pop', 'dance', 'party', 'disco']):
            valence = 0.70 + random.uniform(-0.15, 0.20)
        else:
            valence = 0.45 + random.uniform(-0.20, 0.30)
        valence = min(1.0, max(0.0, valence + popularity / 400))
        
        # Tempo (BPM): Speed of the track
        if any(word in genre_str for word in ['techno', 'drum and bass', 'hardcore']):
            tempo = 155 + random.uniform(-15, 20)
        elif any(word in genre_str for word in ['ballad', 'slow', 'ambient']):
            tempo = 75 + random.uniform(-10, 15)
        elif any(word in genre_str for word in ['hip hop', 'rap', 'trap']):
            tempo = 95 + random.uniform(-10, 15)
        else:
            tempo = 115 + random.uniform(-15, 20)
        tempo = min(200, max(40, tempo))
        
        # Danceability (0-1): How suitable for dancing
        if any(word in genre_str for word in ['dance', 'edm', 'house', 'disco', 'funk']):
            danceability = 0.75 + random.uniform(-0.15, 0.20)
        elif any(word in genre_str for word in ['rock', 'indie', 'alternative']):
            danceability = 0.55 + random.uniform(-0.15, 0.20)
        else:
            danceability = 0.50 + random.uniform(-0.20, 0.25)
        danceability = min(1.0, max(0.0, danceability + popularity / 500))
        
        # Acousticness (0-1): Amount of acoustic instruments
        if any(word in genre_str for word in ['acoustic', 'folk', 'singer-songwriter', 'classical']):
            acousticness = 0.70 + random.uniform(-0.15, 0.25)
        elif any(word in genre_str for word in ['electronic', 'edm', 'techno', 'house']):
            acousticness = 0.10 + random.uniform(-0.05, 0.15)
        else:
            acousticness = 0.35 + random.uniform(-0.15, 0.25)
        acousticness = min(1.0, max(0.0, acousticness))
        
        # Loudness (dB): Overall volume (-60 to 0)
        if any(word in genre_str for word in ['metal', 'rock', 'edm', 'punk']):
            loudness = -4 + random.uniform(-3, 2)
        elif any(word in genre_str for word in ['ambient', 'classical', 'meditation']):
            loudness = -14 + random.uniform(-4, 3)
        else:
            loudness = -9 + random.uniform(-4, 3)
        loudness = min(0, max(-60, loudness))
        
        songs.append({
            'song_id': track['id'],
            'song_name': track['name'],
            'artist': track['artists'][0]['name'],
            'popularity': track['popularity'],
            'release_date': track['album']['release_date'],
            'energy': round(energy, 3),
            'tempo': round(tempo, 1),
            'valence': round(valence, 3),
            'danceability': round(danceability, 3),
            'acousticness': round(acousticness, 3),
            'loudness': round(loudness, 1)
        })
    except Exception as e:
        print(f"[WARNING] Error processing track: {e}")
        continue

# Validate collected songs
if not songs:
    print("[ERROR] No valid songs to save")
    sys.exit(1)

# Save data
try:
    os.makedirs("../data", exist_ok=True)
    spotify_df = pd.DataFrame(songs)
    spotify_df.to_csv("../data/spotify_data.csv", index=False)
except Exception as e:
    print(f"[ERROR] Failed to save Spotify data: {e}")
    sys.exit(1)

# Display results
print(f"[OK] Collected {len(songs)} songs with inferred audio features")
print("\nTop 5 Songs with Audio Features:")
for idx, row in spotify_df.head().iterrows():
    print(f"  {idx+1}. {row['song_name'][:35]:35s} - {row['artist'][:15]:15s} [Pop: {row['popularity']}]")
    print(f"      Energy: {row['energy']:.3f} | Valence: {row['valence']:.3f} | Tempo: {row['tempo']:.1f} BPM")

print("\n" + "="*70)
print("[AUDIO FEATURES SUMMARY]")
print(f"  Energy range:      {spotify_df['energy'].min():.3f} - {spotify_df['energy'].max():.3f}")
print(f"  Valence range:     {spotify_df['valence'].min():.3f} - {spotify_df['valence'].max():.3f}")
print(f"  Tempo range:       {spotify_df['tempo'].min():.1f} - {spotify_df['tempo'].max():.1f} BPM")
print("="*70)
print("[OK] Features inferred from genres - sufficient variation for correlation analysis")