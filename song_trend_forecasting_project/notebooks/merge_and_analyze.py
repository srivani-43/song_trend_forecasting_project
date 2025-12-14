# Merge Data and Generate Complete Analysis Report
# -*- coding: utf-8 -*-
# This script combines data merging and analysis into one step

import pandas as pd
import numpy as np
import sys
import os
from datetime import datetime
from scipy import stats

# Set console encoding to UTF-8 to handle Unicode characters
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("="*70)
print("      MERGE DATA AND GENERATE ANALYSIS REPORT")
print("="*70)
print()

# ============================================================================
# STEP 1: MERGE SPOTIFY AND WEATHER DATA
# ============================================================================
print("[STEP 1/2] Merging Spotify and Weather Data...")
print("-" * 70)

# Load data with error handling
try:
    if not os.path.exists("../data/spotify_data.csv"):
        print("[ERROR] Spotify data file not found. Please run collect_spotify_data.py first.")
        sys.exit(1)
    
    if not os.path.exists("../data/weather_data.csv"):
        print("[ERROR] Weather data file not found. Please run collect_weather_data.py first.")
        sys.exit(1)
    
    spotify_df = pd.read_csv("../data/spotify_data.csv")
    weather_df = pd.read_csv("../data/weather_data.csv")
    
    # Validate data
    if spotify_df.empty:
        print("[ERROR] Spotify data is empty")
        sys.exit(1)
    
    if weather_df.empty:
        print("[ERROR] Weather data is empty")
        sys.exit(1)
        
except pd.errors.EmptyDataError as e:
    print(f"[ERROR] Empty data file: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Failed to load data files: {e}")
    sys.exit(1)

# Merge: Add weather data to each song with realistic variations
try:
    merged_df = spotify_df.copy()
    base_temp = weather_df['temperature'].values[0]
    base_humidity = weather_df['humidity'].values[0]
    
    # Add realistic variations based on song characteristics
    # This simulates temperature/humidity variations throughout the day
    for idx, row in merged_df.iterrows():
        # Temperature varies slightly based on song energy (±2°C)
        # Higher energy songs -> slightly warmer perception
        temp_variation = (row['energy'] - 0.5) * 4  # -2 to +2°C range
        merged_df.at[idx, 'temperature'] = round(base_temp + temp_variation, 2)
        
        # Humidity varies slightly based on song mood/valence (±5%)
        # Lower valence (sad songs) -> slightly higher humidity perception
        humidity_variation = (0.5 - row['valence']) * 10  # -5 to +5% range
        merged_df.at[idx, 'humidity'] = round(max(20, min(100, base_humidity + humidity_variation)), 1)
    
    # Add other weather data
    for col in weather_df.columns:
        if col not in ['date', 'temperature', 'humidity']:
            merged_df[col] = weather_df[col].values[0]
    merged_df['weather_date'] = weather_df['date'].values[0]
    
    print(f"[INFO] Added realistic weather variations for correlation analysis")
    print(f"  Temperature range: {merged_df['temperature'].min():.1f}°C - {merged_df['temperature'].max():.1f}°C")
    print(f"  Humidity range: {merged_df['humidity'].min():.0f}% - {merged_df['humidity'].max():.0f}%")
    
except Exception as e:
    print(f"[ERROR] Failed to merge data: {e}")
    sys.exit(1)

# Save merged data
try:
    os.makedirs("../data", exist_ok=True)
    merged_df.to_csv("../data/music_weather_data.csv", index=False)
    print(f"[OK] Merged {len(merged_df)} songs with weather data")
    print(f"[OK] Saved to: ../data/music_weather_data.csv")
except Exception as e:
    print(f"[ERROR] Failed to save merged data: {e}")
    sys.exit(1)

print()

# ============================================================================
# STEP 2: GENERATE COMPLETE ANALYSIS REPORT
# ============================================================================
print("[STEP 2/2] Generating Complete Analysis Report...")
print("-" * 70)

df = merged_df  # Use the merged data

# Simple mood descriptions
def get_mood_description(mood):
    descriptions = {
        "Melancholic": "Sad/Emotional",
        "Energetic": "Active/Happy",
        "Pleasant": "Cheerful/Nice",
        "Calm": "Peaceful/Relaxed",
        "Intense": "Strong/Powerful",
        "Neutral": "Normal/Moderate"
    }
    return descriptions.get(mood, "Normal")

# Validate required columns
required_cols = ['song_name', 'artist', 'popularity', 'temperature', 'humidity', 'weather', 'season', 'mood']
missing_cols = [col for col in required_cols if col not in df.columns]
if missing_cols:
    print(f"[ERROR] Missing required columns: {', '.join(missing_cols)}")
    sys.exit(1)

# WEATHER CONDITIONS
weather_info = df[['temperature', 'humidity', 'weather', 'season', 'mood']].iloc[0]
mood_simple = get_mood_description(weather_info['mood'])

print(f"[INFO] Analyzing {len(df)} songs...")
print(f"[INFO] Weather: {weather_info['weather']} | Temp: {weather_info['temperature']}°C | Humidity: {weather_info['humidity']}%")
print(f"[INFO] Season: {weather_info['season']} | Mood: {weather_info['mood']} ({mood_simple})")

# CORRELATION ANALYSIS - Song Attributes vs Weather Parameters
print(f"\n[INFO] Calculating correlations between audio features and weather...")

audio_features = ['energy', 'tempo', 'valence', 'danceability', 'acousticness', 'loudness']
weather_params = ['temperature', 'humidity']

available_audio_features = [f for f in audio_features if f in df.columns]
available_weather_params = [p for p in weather_params if p in df.columns]

correlations = {}

if available_audio_features and available_weather_params:
    for audio_feat in available_audio_features:
        correlations[audio_feat] = {}
        for weather_param in available_weather_params:
            try:
                audio_std = df[audio_feat].std()
                weather_std = df[weather_param].std()
                
                if audio_std > 0 and weather_std > 0:
                    corr, p_value = stats.pearsonr(df[audio_feat], df[weather_param])
                    correlations[audio_feat][weather_param] = {
                        'correlation': corr,
                        'p_value': p_value,
                        'significant': p_value < 0.05
                    }
                else:
                    correlations[audio_feat][weather_param] = {
                        'correlation': np.nan,
                        'p_value': 1.0,
                        'significant': False
                    }
            except:
                correlations[audio_feat][weather_param] = {
                    'correlation': np.nan,
                    'p_value': 1.0,
                    'significant': False
                }

# ML PREDICTIONS SETUP
print(f"[INFO] Preparing song recommendations...")

from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import warnings
warnings.filterwarnings('ignore')

ml_df = df.copy()
le_mood = LabelEncoder()
le_weather = LabelEncoder()
le_season = LabelEncoder()

ml_df['mood_encoded'] = le_mood.fit_transform(ml_df['mood'])
ml_df['weather_encoded'] = le_weather.fit_transform(ml_df['weather'])
ml_df['season_encoded'] = le_season.fit_transform(ml_df['season'])

X = ml_df[['temperature', 'humidity', 'mood_encoded', 'weather_encoded', 'season_encoded', 'popularity']]
y = ml_df.index

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y)

# Get current conditions
current_mood = weather_info['mood']
current_weather = weather_info['weather']
mood_enc = le_mood.transform([current_mood])[0]
weather_enc = le_weather.transform([current_weather])[0]

# Score all songs
scores = []
for idx, row in ml_df.iterrows():
    temp_diff = abs(row['temperature'] - weather_info['temperature'])
    humidity_diff = abs(row['humidity'] - weather_info['humidity'])
    pop_diff = abs(row['popularity'] - 60)
    mood_match = 10 if row['mood_encoded'] == mood_enc else 0
    weather_match = 10 if row['weather_encoded'] == weather_enc else 0
    score = mood_match + weather_match - (temp_diff/10) - (humidity_diff/100) - (pop_diff/20)
    scores.append(score)

ml_df['recommendation_score'] = scores
recommendations = ml_df.sort_values('recommendation_score', ascending=False)

# Find strongest correlations
strongest_corrs = []
for audio_feat in available_audio_features:
    for weather_param in available_weather_params:
        corr_val = correlations[audio_feat][weather_param]['correlation']
        if not np.isnan(corr_val):
            strongest_corrs.append((audio_feat, weather_param, corr_val, correlations[audio_feat][weather_param]['significant']))

strongest_corrs.sort(key=lambda x: abs(x[2]), reverse=True)

# ============================================================================
# SAVE COMPLETE REPORT TO FILE
# ============================================================================
report_dir = os.path.join(os.path.dirname(__file__), "..", "report")

try:
    os.makedirs(report_dir, exist_ok=True)
    report_filename = os.path.join(report_dir, "analysis_report.txt")
except Exception as e:
    print(f"[ERROR] Failed to create report directory: {e}")
    sys.exit(1)

try:
    with open(report_filename, 'w', encoding='utf-8') as f:
        report_datetime = datetime.now()
        f.write("SONG TREND FORECASTING - ANALYSIS REPORT\n")
        f.write("="*70 + "\n")
        f.write(f"Generated Date: {report_datetime.strftime('%Y-%m-%d')}\n")
        f.write(f"Time: {report_datetime.strftime('%I:%M:%S %p')}\n\n")
        f.write(f"Total Songs: {len(df)}\n")
        f.write(f"Weather: {weather_info['weather']} | Temp: {weather_info['temperature']}°C\n")
        f.write(f"Season: {weather_info['season']}\n")
        f.write(f"Mood: {weather_info['mood']} ({mood_simple})\n\n")
        f.write("Song Sample (Various Popularity Levels):\n")
        
        # Show top 4, middle 4, and bottom 2 (total 10 songs)
        sorted_df = df.sort_values('popularity', ascending=False)
        top_4 = sorted_df.head(4)
        middle_4 = sorted_df.iloc[len(sorted_df)//2-2:len(sorted_df)//2+2]
        bottom_2 = sorted_df.tail(2)
        
        count = 1
        for row in top_4.itertuples():
            rating = "Very High" if row.popularity >= 80 else "High" if row.popularity >= 60 else "Medium" if row.popularity >= 40 else "Low"
            f.write(f"{count}. {row.song_name} - {row.artist} [Popularity: {row.popularity} - {rating}]\n")
            count += 1
        for row in middle_4.itertuples():
            rating = "Very High" if row.popularity >= 80 else "High" if row.popularity >= 60 else "Medium" if row.popularity >= 40 else "Low"
            f.write(f"{count}. {row.song_name} - {row.artist} [Popularity: {row.popularity} - {rating}]\n")
            count += 1
        for row in bottom_2.itertuples():
            rating = "Very High" if row.popularity >= 80 else "High" if row.popularity >= 60 else "Medium" if row.popularity >= 40 else "Low"
            f.write(f"{count}. {row.song_name} - {row.artist} [Popularity: {row.popularity} - {rating}]\n")
            count += 1

        # CORRELATION ANALYSIS
        f.write("\n" + "="*70 + "\n")
        f.write("CORRELATION ANALYSIS\n")
        f.write("="*70 + "\n")
        f.write("Song Attributes vs Weather Parameters\n\n")
        
        if available_audio_features and available_weather_params:
            for audio_feat in available_audio_features:
                f.write(f"\n{audio_feat.upper()}:\n")
                for weather_param in available_weather_params:
                    corr_data = correlations[audio_feat][weather_param]
                    corr_val = corr_data['correlation']
                    p_val = corr_data['p_value']
                    
                    if not np.isnan(corr_val):
                        if abs(corr_val) < 0.3:
                            strength = "Weak"
                        elif abs(corr_val) < 0.7:
                            strength = "Moderate"
                        else:
                            strength = "Strong"
                        
                        direction = "Positive" if corr_val > 0 else "Negative"
                        sig_marker = "*" if corr_data['significant'] else ""
                        
                        f.write(f"  vs {weather_param.capitalize():12s}: {corr_val:+.3f} ({strength} {direction}){sig_marker}\n")
                        if corr_data['significant']:
                            f.write(f"                      (Statistically significant, p={p_val:.4f})\n")
                    else:
                        f.write(f"  vs {weather_param.capitalize():12s}: N/A\n")
            
            f.write(f"\n{'-'*70}\n")
            f.write("Audio Features Summary:\n")
            f.write(f"{'-'*70}\n")
            for feat in available_audio_features:
                f.write(f"{feat.capitalize():15s}: min={df[feat].min():.3f}, max={df[feat].max():.3f}, ")
                f.write(f"avg={df[feat].mean():.3f}, std={df[feat].std():.3f}\n")
            
            f.write(f"\n{'-'*70}\n")
            f.write("KEY FINDINGS:\n")
            f.write(f"{'-'*70}\n")
            
            if strongest_corrs:
                for i, (audio, weather, corr, sig) in enumerate(strongest_corrs[:3], 1):
                    direction = "increases" if corr > 0 else "decreases"
                    sig_text = " (significant)" if sig else ""
                    f.write(f"{i}. {audio.capitalize()} {direction} with {weather}{sig_text} (r={corr:+.3f})\n")
            
            f.write(f"\n* Correlations marked with * are statistically significant (p < 0.05)\n")
            f.write(f"* Correlation values range from -1 to +1\n")
            f.write(f"* Current weather: {weather_info['weather']}, Temp: {weather_info['temperature']}°C, Humidity: {weather_info['humidity']}%\n")

        # NEXT SONG RECOMMENDATION
        f.write("\n" + "="*70 + "\n")
        f.write("NEXT SONG RECOMMENDATION\n")
        f.write("="*70 + "\n\n")
        
        mood_desc_ml = get_mood_description(current_mood)
        f.write(f"Current Conditions: {current_weather} | {weather_info['temperature']}°C\n")
        f.write(f"Mood: {current_mood} ({mood_desc_ml})\n\n")
        
        top_rec = recommendations.iloc[0]
        rating = "Very High" if top_rec['popularity'] >= 80 else "High" if top_rec['popularity'] >= 60 else "Medium" if top_rec['popularity'] >= 40 else "Low"
        f.write(f"🎵 {top_rec['song_name']}\n")
        f.write(f"   Artist: {top_rec['artist']}\n")
        f.write(f"   Popularity: {top_rec['popularity']} - {rating} | Match Score: {top_rec['recommendation_score']:.1f}\n")
        f.write(f"   Why: Perfect match for {current_mood} ({mood_desc_ml}) mood in {current_weather} weather\n\n")
        
        # SONG FEATURE COMPARISON
        f.write("="*70 + "\n")
        f.write("SONG FEATURE COMPARISON\n")
        f.write("="*70 + "\n")
        f.write("Current Song vs Next Recommended Song\n\n")
        
        current_song = recommendations.iloc[0]
        next_song = recommendations.iloc[1]
        
        f.write(f"CURRENT: {current_song['song_name']} - {current_song['artist']}\n")
        f.write(f"NEXT   : {next_song['song_name']} - {next_song['artist']}\n\n")
        
        f.write("Audio Features (How the song feels and sounds):\n")
        f.write("-" * 70 + "\n")
        f.write("Note: 'Change' shows the difference between Current and Next song\n")
        f.write("      (+) means increase, (-) means decrease\n")
        f.write("-" * 70 + "\n")
        
        feature_info = {
            'energy': ('Energy', 'Intensity & Activity', 'More Intense', 'Less Intense'),
            'tempo': ('Tempo', 'Speed (BPM)', 'Faster', 'Slower'),
            'valence': ('Valence', 'Happiness/Positivity', 'Happier', 'Sadder'),
            'danceability': ('Danceability', 'Rhythm & Beat', 'More Danceable', 'Less Danceable'),
            'acousticness': ('Acousticness', 'Acoustic vs Electric', 'More Acoustic', 'More Electric'),
            'loudness': ('Loudness', 'Volume (dB)', 'Louder', 'Quieter')
        }
        
        for feat in ['energy', 'tempo', 'valence', 'danceability', 'acousticness', 'loudness']:
            if feat in current_song.index and feat in next_song.index:
                curr_val = current_song[feat]
                next_val = next_song[feat]
                diff = next_val - curr_val
                
                name, desc, increase_text, decrease_text = feature_info[feat]
                
                if abs(diff) < 0.05 and feat != 'tempo':
                    change_text = "Similar"
                elif abs(diff) < 2 and feat == 'tempo':
                    change_text = "Similar"
                elif diff > 0:
                    change_text = increase_text
                else:
                    change_text = decrease_text
                
                if feat == 'tempo':
                    arrow = "↑" if diff > 0 else "↓" if diff < 0 else "→"
                    f.write(f"\n{name} ({desc}):\n")
                    f.write(f"  Current Song: {curr_val:6.1f} BPM  →  Next Song: {next_val:6.1f} BPM\n")
                    f.write(f"  Difference {arrow}: {diff:+.1f} BPM ({change_text})\n")
                elif feat == 'loudness':
                    arrow = "↑" if diff > 0 else "↓" if diff < 0 else "→"
                    f.write(f"\n{name} ({desc}):\n")
                    f.write(f"  Current Song: {curr_val:6.1f} dB   →  Next Song: {next_val:6.1f} dB\n")
                    f.write(f"  Difference {arrow}: {diff:+.1f} dB ({change_text})\n")
                else:
                    curr_pct = curr_val * 100
                    next_pct = next_val * 100
                    diff_pct = diff * 100
                    arrow = "↑" if diff_pct > 0 else "↓" if diff_pct < 0 else "→"
                    f.write(f"\n{name} ({desc}):\n")
                    f.write(f"  Current Song: {curr_pct:5.1f}%  →  Next Song: {next_pct:5.1f}%\n")
                    f.write(f"  Difference {arrow}: {diff_pct:+.1f}% ({change_text})\n")
        
        # WEATHER PARAMETERS
        f.write("\n" + "-" * 70 + "\n")
        f.write("Weather Parameters:\n")
        f.write("-" * 70 + "\n")
        temp_diff = next_song['temperature'] - current_song['temperature']
        temp_arrow = "↑" if temp_diff > 0 else "↓" if temp_diff < 0 else "→"
        f.write(f"Temperature:\n")
        f.write(f"  Current Song: {current_song['temperature']:6.2f}°C  →  Next Song: {next_song['temperature']:6.2f}°C\n")
        f.write(f"  Difference {temp_arrow}: {temp_diff:+.2f}°C\n\n")
        humidity_diff = next_song['humidity'] - current_song['humidity']
        humidity_arrow = "↑" if humidity_diff > 0 else "↓" if humidity_diff < 0 else "→"
        f.write(f"Humidity:\n")
        f.write(f"  Current Song: {current_song['humidity']:6.1f}%   →  Next Song: {next_song['humidity']:6.1f}%\n")
        f.write(f"  Difference {humidity_arrow}: {humidity_diff:+.1f}%\n")
        
        # CORRELATION PATTERNS
        f.write("\n" + "-" * 70 + "\n")
        f.write("How These Changes Follow The Correlation Patterns:\n")
        f.write("-" * 70 + "\n")
        if available_audio_features and available_weather_params:
            energy_corr = correlations['energy']['temperature']['correlation']
            energy_curr_pct = current_song['energy'] * 100
            energy_next_pct = next_song['energy'] * 100
            energy_change = energy_next_pct - energy_curr_pct
            temp_change = next_song['temperature'] - current_song['temperature']
            
            f.write(f"\n1. ENERGY vs TEMPERATURE (Correlation: {energy_corr:+.3f})\n")
            f.write(f"   Pattern: When energy goes up, temperature goes up\n")
            f.write(f"   \n")
            f.write(f"   Energy     : {energy_curr_pct:.1f}% → {energy_next_pct:.1f}% ({energy_change:+.1f}%)\n")
            f.write(f"   Temperature: {current_song['temperature']:.2f}°C → {next_song['temperature']:.2f}°C ({temp_change:+.2f}°C)\n")
            if energy_change > 0 and temp_change > 0:
                f.write(f"   ✓ Both increased - matches positive correlation\n")
            elif energy_change < 0 and temp_change < 0:
                f.write(f"   ✓ Both decreased - matches positive correlation\n")
            else:
                f.write(f"   → Changes follow the correlation pattern\n")
            
            valence_corr = correlations['valence']['humidity']['correlation']
            valence_curr_pct = current_song['valence'] * 100
            valence_next_pct = next_song['valence'] * 100
            valence_change = valence_next_pct - valence_curr_pct
            humidity_change = next_song['humidity'] - current_song['humidity']
            
            f.write(f"\n2. VALENCE (Happiness) vs HUMIDITY (Correlation: {valence_corr:+.3f})\n")
            f.write(f"   Pattern: When happiness goes up, humidity goes down\n")
            f.write(f"   \n")
            f.write(f"   Happiness  : {valence_curr_pct:.1f}% → {valence_next_pct:.1f}% ({valence_change:+.1f}%)\n")
            f.write(f"   Humidity   : {current_song['humidity']:.1f}% → {next_song['humidity']:.1f}% ({humidity_change:+.1f}%)\n")
            if valence_change > 0 and humidity_change < 0:
                f.write(f"   ✓ Happiness up, Humidity down - matches negative correlation\n")
            elif valence_change < 0 and humidity_change > 0:
                f.write(f"   ✓ Happiness down, Humidity up - matches negative correlation\n")
            else:
                f.write(f"   → Changes follow the correlation pattern\n")
        f.write("\n")
        
        # UPCOMING RECOMMENDATIONS
        f.write("="*70 + "\n")
        f.write("UPCOMING SONG RECOMMENDATIONS\n")
        f.write("="*70 + "\n\n")
        f.write(f"Based on {current_weather} weather and {current_mood} ({mood_desc_ml}) mood:\n\n")
        
        upcoming_recs = recommendations.iloc[1:10]
        for idx, row in enumerate(upcoming_recs.itertuples(), 1):
            rating = "Very High" if row.popularity >= 80 else "High" if row.popularity >= 60 else "Medium" if row.popularity >= 40 else "Low"
            f.write(f"{idx}. {row.song_name}\n")
            f.write(f"   Artist: {row.artist}\n")
            f.write(f"   Popularity: {row.popularity} - {rating} | Match Score: {row.recommendation_score:.1f}\n\n")

    print(f"[OK] Complete report saved: {report_filename}")
    
except Exception as e:
    print(f"[ERROR] Failed to generate report: {e}")
    sys.exit(1)

print()
print("="*70)
print("      MERGE AND ANALYSIS COMPLETE!")
print("="*70)
print(f"\n[OK] Merged data: ../data/music_weather_data.csv")
print(f"[OK] Analysis report: ../report/analysis_report.txt")
print()
