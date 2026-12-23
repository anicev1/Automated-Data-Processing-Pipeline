# Automated Data Processing Pipeline

![CI](https://github.com/anicev1/Automated-Data-Processing-Pipeline/actions/workflows/ci.yml/badge.svg)

This project downloads the current weather for 100 cities from weatherapi.com, processes the data with pandas and makes the results available through a small REST API built with FastAPI. The API can run in Docker, and GitHub Actions runs the tests on every push.

## How it works

1. `Cities/download_data.py` sends one request per city to weatherapi.com and saves the answer as a JSON file in `Cities/cities_json/`.
2. `Pipeline/pipeline.py` contains the class `WeatherPipeline`. It loads all JSON files, turns them into a pandas table, keeps the important columns and sorts the cities by temperature.
3. The pipeline saves the result as `processed_weather.csv` and a short summary as `weather_summary.json`.
4. `Api/main.py` uses the same `WeatherPipeline` class and returns the data through three endpoints.

## Project structure

```
Api/main.py                 REST API (FastAPI)
Cities/cities_data.csv      list of cities
Cities/cities_json/         weather data, one JSON file per city
Cities/download_data.py     downloads the data
Pipeline/pipeline.py        WeatherPipeline class
testing/                    tests for the pipeline and the API
Dockerfile                  runs the API in a container
.github/workflows/ci.yml    runs the tests and builds the Docker image
```

## Setup

You need Python 3.11. Docker is optional.

```bash
git clone https://github.com/anicev1/Automated-Data-Processing-Pipeline.git
cd Automated-Data-Processing-Pipeline

python -m venv .venv
source .venv/Scripts/activate   # Windows (Git Bash)
# source .venv/bin/activate     # macOS / Linux

python -m pip install -r requirements.txt
```

## Usage

**Download new weather data (optional).** The repository already contains data, so this step can be skipped. To download new data you need a free API key from [weatherapi.com](https://www.weatherapi.com/). Put it in a `.env` file in the project folder:

```
WEATHER_API_KEY=your_api_key
```

```bash
python Cities/download_data.py
```

**Run the pipeline:**

```bash
cd Pipeline
python pipeline.py --input ../Cities/cities_json/
```

**Start the API:**

```bash
python -m uvicorn Api.main:app --reload
```

Then open http://127.0.0.1:8000/docs in the browser.

**Run the API with Docker:**

```bash
docker build -t weather-api .
docker run -p 8000:8000 weather-api
```

**Run the tests:**

```bash
python -m pytest testing/
```

## API endpoints

| Endpoint | Description |
|---|---|
| `GET /cities` | all cities, sorted by temperature |
| `GET /cities/{name}` | one city, for example `/cities/zurich` (returns 404 if the city does not exist) |
| `GET /summary` | hottest city, coldest city and average temperature |

Example response for `/cities/zurich`:

```json
{
  "city": "Zurich",
  "country": "Switzerland",
  "temperature_c": 22.6,
  "humidity_percent": 50,
  "condition": "Overcast"
}
```

## Some decisions

- The API reuses the `WeatherPipeline` class, so the logic for loading and processing the data exists only once.
- The API loads the data only once (`lru_cache`) instead of reading all files again on every request.
- The download script stops with a clear message if the API key is missing, and every request has a timeout.
- The pipeline skips files that are not valid JSON.
- The API key is stored in `.env`, which is ignored by Git and Docker.
- Every feature was developed on its own branch and merged with a pull request.

## Ideas for the future

- Store the data in a database instead of JSON files
- Add tests for the download script with a fake API response
- Build a small frontend that shows the data
- Rewrite the API in Kotlin

## Resources

- [WeatherAPI docs](https://www.weatherapi.com/docs/) and [Requests quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/)
- [pandas json_normalize](https://pandas.pydata.org/docs/reference/api/pandas.json_normalize.html)
- [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/), including [testing](https://fastapi.tiangolo.com/tutorial/testing/) and [settings with lru_cache](https://fastapi.tiangolo.com/advanced/settings/)
- [Uvicorn settings](https://www.uvicorn.org/settings/) (`--host 0.0.0.0` for Docker)
- [pytest import mechanisms](https://docs.pytest.org/en/stable/explanation/pythonpath.html) (`pythonpath` in `pytest.ini`)
- [FastAPI in containers](https://fastapi.tiangolo.com/deployment/docker/) and [Install Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/)
- [Building and testing Python with GitHub Actions](https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-python)

## About me

I study Informatics and Mathematics at the University of Zurich. Besides Python, I have worked with C and Java in my studies.