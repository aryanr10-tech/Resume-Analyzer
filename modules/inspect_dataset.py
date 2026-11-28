
import json
import os
import glob


DATASET_PATH = os.path.join("data", "resume-score-details")


def inspect_dataset():
    json_files = glob.glob(
        os.path.join(DATASET_PATH, "**", "*.json"),
        recursive=True
    )

    print("\n========== DATASET INSPECTION ==========")
    print("Dataset folder:", DATASET_PATH)
    print("Total JSON files:", len(json_files))

    if not json_files:
        print("No JSON files found. Check your dataset path.")
        return

    total_records = 0

    for file_path in json_files:
        print("\nFile:", file_path)

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                details = data.get("details")
                if isinstance(details, list):
                    records = details
                elif isinstance(details, dict):
                    records = [details]
                else:
                    records = [data]
            else:
                records = []

            total_records += len(records)

            print("Records:", len(records))

            if records and isinstance(records[0], dict):
                print("Top-level keys:", list(records[0].keys()))

                input_data = records[0].get("input", {})
                output_data = records[0].get("output", {})

                if isinstance(input_data, dict):
                    print("Input keys:", list(input_data.keys()))

                if isinstance(output_data, dict):
                    print("Output keys:", list(output_data.keys()))

        except Exception as error:
            print("Error reading file:", error)

    print("\nTotal records:", total_records)
    print("========================================")


if __name__ == "__main__":
    inspect_dataset()
