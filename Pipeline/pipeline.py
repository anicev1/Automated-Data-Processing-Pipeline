import json, os, sys, argparse, logging
import pandas as pd

"""
Create processed_weather.csv and weather_summary.json on the terminal:
python pipeline.py --input ../Cities/cities_json/
"""

# using logging to track what the script is doing
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

# loads, processes and saves the weather data of all cities
class WeatherPipeline:
    def __init__(self, input_folder):
        self.input_folder = input_folder

    def load_data(self):
        data = [] # weather data of all cities in the folder

        # open each JSON file in the folder and add its data to the list
        try:
            for filename in os.listdir(self.input_folder):
                if not filename.endswith(".json"):
                    continue # ignore files that are not JSON

                file_path = os.path.join(self.input_folder, filename)

                try:
                    with open(file_path, "r", encoding="utf-8") as file:
                        data.append(json.load(file))
                except json.JSONDecodeError:
                    logging.warning(f"Skipping invalid JSON file: {filename}")

            logging.info(f"Loaded {len(data)} files.")
            return data
        except FileNotFoundError:
            logging.error(f"The folder '{self.input_folder}' does not exist!")
            return []

    def process_data(self, data):
        df = pd.json_normalize(data) # turns the nested JSON into a flat table

        columns = [
            "location.name",
            "location.country",
            "current.temp_c",
            "current.humidity",
            "current.condition.text",
        ]

        df_filtered = df[columns] # keep only the columns above
        df_clean = df_filtered.rename(columns={ # shorter column names
            "location.name": "city",
            "location.country": "country",
            "current.temp_c": "temperature_c",
            "current.humidity": "humidity_percent",
            "current.condition.text": "condition"
        })

        # sort by temperature, hottest city first
        return df_clean.sort_values(by="temperature_c", ascending=False)

    def get_summary(self, df_sorted):
        # df is sorted, so the first row is the hottest and the last row the coldest city
        return {
            "hottest_city": df_sorted.iloc[0]["city"],
            "coldest_city": df_sorted.iloc[-1]["city"],
            "average_temp_c": float(round(df_sorted["temperature_c"].mean(), 2))
        }

    def save_results(self, df_sorted):
        df_sorted.to_csv("processed_weather.csv", index=False) # create a CSV file with the sorted data

        stats = self.get_summary(df_sorted)

        # create a JSON file with the summary
        with open("weather_summary.json", "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=4)
        logging.info("Results saved successfully")

if __name__ == "__main__":

    # the folder is passed as an argument, e.g. --input ../Cities/cities_json/
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str, required=True)
    args = parser.parse_args()

    folder = args.input
    logging.info(f"Starting pipeline for folder: {folder}")

    pipeline = WeatherPipeline(folder)
    raw_data = pipeline.load_data()

    # stop if no data was loaded (e.g. empty or missing folder)
    if not raw_data:
        logging.error("No data loaded. Stopping pipeline.")
        sys.exit(1)

    clean_df = pipeline.process_data(raw_data)
    pipeline.save_results(clean_df)