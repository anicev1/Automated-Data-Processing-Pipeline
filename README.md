# Automated Data Processing Pipeline

![CI](https://github.com/anicev1/Automated-Data-Processing-Pipeline/actions/workflows/ci.yml/badge.svg)

A small data project that downloads current weather data for 100 cities from a REST API, processes it with pandas and makes the results available through its own REST API. It is tested automatically and runs in a Docker container.

## Features

- **Data download:** fetches current weather data for 100 cities from [weatherapi.com](https://www.weatherapi.com/) and saves one JSON file per city
- **Pipeline:** loads all JSON files, turns the nested JSON into a table, cleans and sorts it, and saves a CSV file and a JSON summary
- **REST API:** makes the processed data available through three endpoints (FastAPI)
- **Tests:** unit tests for the pipeline and the API (pytest)
- **Docker:** the API runs in a container
- **CI:** GitHub Actions runs all tests and builds the Docker image on every push and pull request

## How it works

```
weatherapi.com
      │  download_data.py (HTTP GET, one request per city)
      ▼
Cities/cities_json/*.json
      │  WeatherPipeline.load_data()
      ▼
list of JSON objects
      │  WeatherPipeline.process_data()  (json_normalize, filter, rename, sort)
      ▼
pandas DataFrame
      ├──► WeatherPipeline.save_results()  →  processed_weather.csv + weather_summary.json
      └──► FastAPI (Api/main.py)           →  /cities, /cities/{name}, /summary
```

The API does not duplicate any logic: it reuses the `WeatherPipeline` class to load and process the data.

## Project structure

```
Automated-Data-Processing-Pipeline/
├── .github/workflows/ci.yml   # GitHub Actions: tests + Docker build
├── Api/
│   └── main.py                # REST API (FastAPI)
├── Cities/
│   ├── cities_data.csv        # list of 100 cities
│   ├── cities_json/           # weather data, one JSON file per city
│   └── download_data.py       # downloads the data from weatherapi.com
├── Pipeline/
│   ├── pipeline.py            # WeatherPipeline class (load, process, save)
│   ├── processed_weather.csv  # output: all cities sorted by temperature
│   └── weather_summary.json   # output: hottest city, coldest city, average
├── testing/
│   ├── test_pipeline.py       # tests for the pipeline
│   └── test_api.py            # tests for the API endpoints
├── Dockerfile
├── requirements.txt
└── pytest.ini
```

## Getting started

### Requirements

- Python 3.11
- Docker (optional, only to run the API in a container)

### Installation

```bash
git clone https://github.com/anicev1/Automated-Data-Processing-Pipeline.git
cd Automated-Data-Processing-Pipeline

python -m venv .venv
source .venv/Scripts/activate   # Windows (Git Bash)
# source .venv/bin/activate     # macOS / Linux

python -m pip install -r requirements.txt
```

### 1. Download the weather data (optional)

The repository already contains sample data in `Cities/cities_json/`, so this step can be skipped.

To download current data, create a free API key on [weatherapi.com](https://www.weatherapi.com/) and add it to a file called `.env` in the project folder:

```
WEATHER_API_KEY=your_api_key
```

Then run:

```bash
python Cities/download_data.py
```

### 2. Run the pipeline

```bash
cd Pipeline
python pipeline.py --input ../Cities/cities_json/
```

This creates `processed_weather.csv` and `weather_summary.json`.

### 3. Start the API

```bash
python -m uvicorn Api.main:app --reload
```

Open **http://127.0.0.1:8000/docs** to see and try all endpoints in the browser.

### 4. Run the API with Docker

```bash
docker build -t weather-api .
docker run -p 8000:8000 weather-api
```

The API is then available at **http://127.0.0.1:8000/docs**.

### 5. Run the tests

```bash
python -m pytest testing/
```

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/cities` | all cities, sorted by temperature (highest first) |
| GET | `/cities/{name}` | weather data for one city (not case-sensitive), `404` if the city does not exist |
| GET | `/summary` | hottest city, coldest city and average temperature |

Example: `GET /cities/zurich`

```json
{
  "city": "Zurich",
  "country": "Switzerland",
  "temperature_c": 22.6,
  "humidity_percent": 50,
  "condition": "Overcast"
}
```

## Design decisions

- **Class instead of a script:** `WeatherPipeline` keeps the folder path and the steps (load, process, save) together. This made it easy to reuse the same class in the API.
- **Caching:** the API loads and processes the JSON files only once and reuses the result for all later requests.
- **No duplicated code:** the summary is calculated in one method (`get_summary()`) that is used by both the pipeline and the API.
- **Error handling:** the download script stops with a clear message if the API key is missing, and requests have a timeout. The pipeline skips files that are not valid JSON and stops if no data was loaded.
- **Paths relative to the script:** `download_data.py` works no matter from which folder it is started.
- **Secrets stay private:** the API key is stored in `.env`, which is excluded by `.gitignore` and `.dockerignore`.
- **Docker caching:** `requirements.txt` is copied and installed before the rest of the code, so the packages do not have to be reinstalled after every code change.

## What I would do next

- Make the output folder of the pipeline configurable
- Store the data in a database instead of JSON files
- Add tests for `download_data.py` with a mocked API response
- Build a small frontend that shows the data in a table
- Rewrite the API in Kotlin to learn the language

## Development process

- **Step by step:** I started with a simple script for one city and extended it into a pipeline for 100 cities, then refactored it into a class, added tests, a REST API, Docker and CI.
- **Git workflow:** every feature was developed on its own branch and merged into `main` through a pull request.
- **Learning new technologies:** building my own REST API with FastAPI, Docker and GitHub Actions were new to me. I learned them during this project and applied them directly.
- **Problem solving:** I set up and debugged the whole environment on my Windows machine myself, including Python virtual environments, updating WSL and enabling hardware virtualization in the BIOS so that Docker could run.
- **Quality:** I improved my own code after reviewing it (error handling, timeouts, relative paths) and made sure that all tests pass automatically on every push.

## Resources

Official documentation I used to learn and implement the different parts:

**Weather data and HTTP requests**
- [WeatherAPI documentation](https://www.weatherapi.com/docs/): current weather endpoint and API key
- [Requests quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/): `requests.get()`, `raise_for_status()` and timeouts
- [python-dotenv](https://pypi.org/project/python-dotenv/): loading the API key from a `.env` file

**Python standard library**
- [os.path](https://docs.python.org/3/library/os.path.html): `abspath`, `dirname` and `join` for paths relative to the script
- [sys.exit](https://docs.python.org/3/library/sys.html#sys.exit): stopping the script with an error code
- [json](https://docs.python.org/3/library/json.html): reading and writing JSON files, `JSONDecodeError`
- [argparse](https://docs.python.org/3/library/argparse.html): command line arguments
- [logging](https://docs.python.org/3/library/logging.html): log messages instead of print
- [functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache): caching the result of a function
- [venv](https://docs.python.org/3/library/venv.html): virtual environments (including the `Scripts` folder on Windows)

**pandas**
- [json_normalize](https://pandas.pydata.org/docs/reference/api/pandas.json_normalize.html): turning nested JSON into a table
- [DataFrame.rename](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rename.html) and [DataFrame.sort_values](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html): renaming and sorting columns
- [DataFrame.iloc](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html): selecting the first and last row
- [Boolean indexing](https://pandas.pydata.org/docs/user_guide/indexing.html#boolean-indexing) and [Series.str.lower](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.lower.html): finding a city independent of upper/lower case
- [DataFrame.to_dict](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_dict.html): converting the table to JSON-ready data (`orient="records"`)

**FastAPI and Uvicorn**
- [First steps](https://fastapi.tiangolo.com/tutorial/first-steps/): creating an app and running it with uvicorn
- [Path parameters](https://fastapi.tiangolo.com/tutorial/path-params/): the endpoint `/cities/{name}`
- [Handling errors](https://fastapi.tiangolo.com/tutorial/handling-errors/): `HTTPException` with status 404
- [Settings and environment variables](https://fastapi.tiangolo.com/advanced/settings/): using `@lru_cache` to create something only once
- [Testing](https://fastapi.tiangolo.com/tutorial/testing/): `TestClient`
- [Uvicorn settings](https://www.uvicorn.org/settings/): `--host 0.0.0.0` so the API is reachable from outside the container

**pytest**
- [Getting started](https://docs.pytest.org/en/stable/getting-started.html): writing and running tests
- [Import mechanisms and sys.path](https://docs.pytest.org/en/stable/explanation/pythonpath.html): the `pythonpath` setting in `pytest.ini`
- [How to capture warnings](https://docs.pytest.org/en/stable/how-to/capture-warnings.html): `filterwarnings` in `pytest.ini`

**Docker**
- [Install Docker Desktop on Windows](https://docs.docker.com/desktop/setup/install/windows-install/): WSL 2 and enabling hardware virtualization in the BIOS
- [FastAPI in containers](https://fastapi.tiangolo.com/deployment/docker/): Dockerfile for a FastAPI app, copying `requirements.txt` first for caching
- [Dockerfile reference](https://docs.docker.com/reference/dockerfile/): `FROM`, `WORKDIR`, `COPY`, `RUN`, `EXPOSE`, `CMD`
- [Build context and .dockerignore](https://docs.docker.com/build/concepts/context/): excluding files from the image

**CI**
- [Building and testing Python with GitHub Actions](https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-python): workflow with `actions/setup-python` and pytest

## About me

I study Informatics and Mathematics at the University of Zurich. Besides Python, I have worked with C and Java during my studies.