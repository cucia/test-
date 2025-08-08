import json
import csv
import datetime
import sys
from itertools import count
import dotenv
import os
from django.http import HttpResponse
from dotenv import load_dotenv
import tempfile

load_dotenv()

import os
import csv
import datetime
import sys
from collections.abc import MutableMapping

def flatten_dict(d, parent_key='', sep='.'):
    """Recursively flattens nested dictionaries."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, MutableMapping):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            # Store list as JSON string
            items.append((new_key, json.dumps(v)))
        else:
            items.append((new_key, v))
    return dict(items)

def json_to_csv(request, data):
    print('in json_to_csv')

    current_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f'{request.user.username}_{current_time}.csv'

    if not data:
        print("No data provided.")
        return False

    # Flatten each dictionary in the list
    flattened_data = [flatten_dict(item) for item in data]

    # Collect all possible keys for CSV header
    all_keys = set()
    for fd in flattened_data:
        all_keys.update(fd.keys())
    all_keys = sorted(all_keys)  # Optional: sort for consistency

    # Write CSV with all keys as columns
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=all_keys)
        writer.writeheader()
        for row in flattened_data:
            writer.writerow({key: row.get(key, '') for key in all_keys})

    print(f"CSV saved successfully at {filename}")
    return filename



# def store_in_temp_file(data):
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", dir="/secure/storage") as tmp:
#         tmp.write(data)
#         file_path = tmp.name

# def json_to_csv(request,data):
#     print('in json_to_csv')
#     file_path = os.getenv('SCAN_REPORT_FILE_PATH')
#     current_time = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
#     filename=f'{request.user.username}_{current_time}.csv'
#     # Get the result list from the data
#     print(f'filename {filename}')
#     print(type(data))
#
#     # with open(filename, "w", newline="") as f:
#     #     my_dict = data[0]
#     #     w = csv.DictWriter(f, my_dict.keys())
#     #     print(w)
#     #     w.writeheader()
#     #     w.writerow(my_dict)
#
#     with open(filename, 'w') as f:
#         my_dict = data[0]
#         w = csv.writer(sys.stderr)  # for testing logic
#         # w = csv.writer(f) # final implementation after logic is verified
#         # print(my_dict.keys())
#         # print(my_dict.values())
#         # for item in my_dict.values():
#         #     print(f'----------{item}*************')
#         w.writerow(my_dict.keys())
#         w.writerow(my_dict.values())
#
#     return True