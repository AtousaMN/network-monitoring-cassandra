import logging

from src.csv_reader import read_csv_records

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":

    count = 0

    for record in read_csv_records():
        count += 1

        if count <= 5:
            print(record)

    print(f"Total valid records: {count:,}")