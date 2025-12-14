# Song Trend Forecasting Project

## Project Overview
This project analyzes the relationship between weather conditions and music trends using real-time data from Spotify and OpenWeather APIs.

## 📁 Project Structure
```
song_trend_forecasting_project (2)/
├── data/
│   ├── music_weather_data.csv          # Merged dataset (50 songs with weather)
│   ├── spotify_data.csv                # Raw Spotify data
│   └── weather_data.csv                # Raw weather data (updated daily)
├── notebooks/
│   ├── collect_spotify_data.py         # Weather-based dynamic song collection
│   ├── collect_weather_data.py         # Real-time weather data collection
│   ├── merge_data.py                   # Dataset merging
│   ├── final_analysis.py               # Analysis + ML predictions (integrated)
│   └── run_all.py                      # Master script (runs everything)
└── report/
    └── analysis_report.txt             # Complete report (Analysis + ML Recommendations)
```

## 🎯 Project Components

### 1. Dynamic Data Collection
- **Spotify Data**: 50 songs collected based on weather mood (changes every run!)
- **Weather Data**: Real-time weather for Chennai (temperature, humidity, weather, season, mood)
- **Mood-Based Search**: Melancholic → rain songs | Energetic → party music | Calm → relaxing music

### 2. Data Integration
- Merged Spotify and weather data
- Created unified dataset with 10 columns
- All songs tagged with current weather conditions

### 3. Intelligent Analysis + ML Predictions
- Comprehensive trend analysis
- ML-based song recommendations
- Popularity ratings (Very High/High/Medium/Low)
- Weather-music pattern recognition

## � Output Files
1. **`analysis_report.txt`** - Complete report with:
   - Weather conditions and mood
   - Top 10 popular songs with ratings
   - Artist analysis
   - Key insights and statistics
   - **ML-based song recommendations** (integrated at the end)

2. **Data files**:
   - `music_weather_data.csv` - Merged dataset
   - `spotify_data.csv` - Raw Spotify data
   - `weather_data.csv` - Current weather data

## 🛠️ Technologies Used
- **Python 3.10**
- **APIs**: Spotify API, OpenWeather API
- **Libraries**: pandas, requests, spotipy, scikit-learn
- **ML Model**: RandomForest Classifier for recommendations

## 🚀 How to Run

### Option 1: Run Complete Framework (Recommended)

**From project root directory:**
```bash
python notebooks/run_all.py
```

**OR from notebooks folder:**
```bash
cd notebooks
python run_all.py
```

This runs all 4 steps automatically:
1. ✅ Collect Spotify data (weather-based dynamic selection)
2. ✅ Collect weather data (real-time)
3. ✅ Merge datasets
4. ✅ Run analysis + ML predictions (integrated)

**Result**: One complete report with everything!

### Option 2: Run Individual Steps

**From project root:**
```bash
python notebooks/collect_spotify_data.py   # Step 1: Collect Spotify data
python notebooks/collect_weather_data.py   # Step 2: Collect weather data
python notebooks/merge_data.py             # Step 3: Merge datasets
python notebooks/final_analysis.py         # Step 4: Analysis + ML predictions
```

**OR from notebooks folder:**
```bash
cd notebooks
python collect_spotify_data.py
python collect_weather_data.py
python merge_data.py
python final_analysis.py
```

## 🤖 ML Prediction Feature

### What It Does
The framework now includes **Machine Learning-based song recommendations** that predict the next song you should listen to based on:
- ☁️ Current weather conditions (Rain, Sunny, Cloudy, etc.)
- 🎭 Mood derived from weather (Melancholic, Energetic, Calm, Pleasant, Intense)
- 🌡️ Temperature and humidity
- 🎵 Song popularity patterns

### How It Works
1. **Weather Collection**: Gets real-time weather → derives mood
2. **Dynamic Song Selection**: Spotify searches change based on mood
   - Melancholic mood → rain songs, sad songs
   - Energetic mood → upbeat, party music
   - Calm mood → relaxing, peaceful music
3. **ML Analysis**: RandomForest model analyzes patterns
4. **Smart Recommendations**: Suggests 5 songs that match:
   - Current weather conditions
   - Similar popularity level
   - Mood-appropriate genres

### Example Output
```
[CURRENT CONDITIONS]
Weather: Drizzle | Temp: 23.65°C
Mood: Melancholic | Season: Post-Monsoon

[ML PREDICTIONS - RECOMMENDED NEXT SONGS]
1. Ehsaas - Sheera Jasvir
   Popularity: 59 - Medium | Match Score: 19.9
   Why: Perfect match for Melancholic mood in Drizzle weather

2. Mazhai Vara Pogudhae - Harris Jayaraj
   Popularity: 62 - High | Match Score: 19.9
   Why: Perfect match for Melancholic mood in Drizzle weather
...
```

### Single Report Generated
- `analysis_report.txt` - Complete report containing:
  - Weather analysis
  - Song trends
  - Artist statistics
  - **ML recommendations** (all in one file!)

## 📝 API Keys Required
- **Spotify**: Client ID and Client Secret from https://developer.spotify.com/dashboard
- **OpenWeather**: API Key from https://openweathermap.org/api

## 🎯 Key Features

✅ **Dynamic Song Collection** - Different songs every run based on weather  
✅ **Weather-Mood Mapping** - 6 moods: Melancholic, Energetic, Calm, Pleasant, Intense, Neutral  
✅ **Integrated ML Predictions** - Smart recommendations in the same report  
✅ **Popularity Ratings** - Clear labels (Very High/High/Medium/Low)  
✅ **Simple & Clean Code** - Only 4 scripts, easy to understand  
✅ **One Command Execution** - `run_all.py` runs everything  
✅ **Single Report File** - All results in one place  

## 📈 Future Enhancements
- Collect data over multiple days to analyze trends
- Add audio features (tempo, energy, valence)
- Improve ML model with more training data
- Create interactive visualizations
- Expand to multiple cities
- Add user preference learning

## ✅ Project Status
**COMPLETED** - All features integrated and optimized!

### What Makes This Special
- 🎵 **Dynamic, not static** - Songs change with weather every run
- 🤖 **Real ML predictions** - Pattern-based recommendations using RandomForest
- 🌦️ **Live API integration** - Real-time weather drives song selection
- 📊 **Single unified report** - All results in one easy-to-read file
- 🎯 **Practical use case** - Actually guides music listening choices
- 🧹 **Clean & simple** - Only 4 scripts, no clutter

### Latest Updates (Nov 30, 2025)
- ✅ Merged analysis and ML recommendations into one report
- ✅ Added popularity ratings (Very High/High/Medium/Low)
- ✅ Simplified from 5 scripts to 4 scripts
- ✅ Removed unnecessary files and complexity

---
*Project completed and optimized on November 30, 2025*
