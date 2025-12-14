# Collect Weather Data

import requests
import pandas as pd
import sys
import os

# Configuration
API_KEY = "80fa09c08dbd2321c84446e6d9839e5d"
city = "Chennai"

# Fetch weather data
try:
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    
    # Check if API returned valid data
    if 'weather' not in data or 'main' not in data:
        print(f"[ERROR] Invalid weather data received from API")
        sys.exit(1)
        
except requests.exceptions.Timeout:
    print(f"[ERROR] Weather API request timed out")
    sys.exit(1)
except requests.exceptions.ConnectionError:
    print(f"[ERROR] Failed to connect to Weather API")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Failed to fetch weather data: {e}")
    sys.exit(1)

# Season mapping for India
def get_season(month):
    if month in [12, 1, 2]: return "Winter"
    elif month in [3, 4, 5]: return "Summer"
    elif month in [6, 7, 8, 9]: return "Monsoon"
    else: return "Post-Monsoon"

# Mood mapping based on weather
def get_mood(weather_desc, temp):
    w = weather_desc.lower()
    if "rain" in w or "drizzle" in w: return "Melancholic"
    elif "clear" in w and temp > 25: return "Energetic"
    elif "clear" in w and temp <= 25: return "Pleasant"
    elif "cloud" in w: return "Calm"
    elif "thunder" in w or "storm" in w: return "Intense"
    else: return "Neutral"

# Simple mood descriptions for easy understanding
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

# Extract weather data
try:
    current_date = pd.Timestamp.now()
    weather_description = data["weather"][0]["main"]
    temperature = data["main"]["temp"]
    mood_value = get_mood(weather_description, temperature)
    mood_desc = get_mood_description(mood_value)

    weather = {
        "date": current_date.date(),
        "temperature": temperature,
        "humidity": data["main"]["humidity"],
        "weather": weather_description,
        "season": get_season(current_date.month),
        "mood": mood_value,
        "mood_simple": mood_desc  # Simple description for easy understanding
    }
except KeyError as e:
    print(f"[ERROR] Missing expected field in weather data: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Failed to process weather data: {e}")
    sys.exit(1)

# Save and display
try:
    os.makedirs("../data", exist_ok=True)
    weather_df = pd.DataFrame([weather])
    weather_df.to_csv("../data/weather_data.csv", index=False)
except Exception as e:
    print(f"[ERROR] Failed to save weather data: {e}")
    sys.exit(1)

print(f"[OK] Collected weather data for {city}")
print("="*60)
print(f"Date: {weather['date']}")
print(f"Temperature: {weather['temperature']}°C | Humidity: {weather['humidity']}%")
print(f"Weather: {weather['weather']} | Season: {weather['season']}")
print(f"Mood: {weather['mood']} ({weather['mood_simple']})")
print("="*60)