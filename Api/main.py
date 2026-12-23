import os
from functools import lru_cache
from fastapi import FastAPI, HTTPException

from Pipeline.pipeline import WeatherPipeline

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FOLDER = os.path.join(PROJECT_DIR, "Cities", "cities_json")

app = FastAPI(title="Weather API")
pipeline = WeatherPipeline(DATA_FOLDER)

# loads and processes the JSON files only once, later requests use the cached result
@lru_cache
def get_weather_data():
    raw_data = pipeline.load_data()
    if not raw_data:
        raise HTTPException(status_code=500, detail="No weather data available")
    return pipeline.process_data(raw_data)

# all cities, hottest first
@app.get("/cities")
def get_cities():
    df = get_weather_data()
    return df.to_dict(orient="records")

# one city, not case-sensitive (e.g. /cities/zurich)
@app.get("/cities/{name}")
def get_city(name: str):
    df = get_weather_data()
    result = df[df["city"].str.lower() == name.lower()]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"City '{name}' not found")
    return result.to_dict(orient="records")[0]

# hottest city, coldest city and average temperature
@app.get("/summary")
def get_summary():
    df = get_weather_data()
    return pipeline.get_summary(df)