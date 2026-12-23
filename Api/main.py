import os, sys
from fastapi import FastAPI, HTTPException

# make the project folder importable, so we can reuse WeatherPipeline
API_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(API_DIR)
sys.path.insert(0, PROJECT_DIR)

from Pipeline.pipeline import WeatherPipeline

DATA_FOLDER = os.path.join(PROJECT_DIR, "Cities", "cities_json")

app = FastAPI(title="Weather API")
pipeline = WeatherPipeline(DATA_FOLDER)


def get_weather_data():
    # load and process the JSON files with the existing pipeline
    raw_data = pipeline.load_data()
    if not raw_data:
        raise HTTPException(status_code=500, detail="No weather data available")
    return pipeline.process_data(raw_data)


@app.get("/cities")
def get_cities():
    df = get_weather_data()
    return df.to_dict(orient="records")


@app.get("/cities/{name}")
def get_city(name: str):
    df = get_weather_data()
    result = df[df["city"].str.lower() == name.lower()]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"City '{name}' not found")
    return result.to_dict(orient="records")[0]


@app.get("/summary")
def get_summary():
    df = get_weather_data()
    return pipeline.get_summary(df)