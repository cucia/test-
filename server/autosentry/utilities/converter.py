import json
import csv
import datetime;
from itertools import count

current_time = datetime.datetime.now()
print("current time:", ct)

# with open('data.json') as jf:
#     d = json.load(jf)
#
# Ed = d['emp_details']
#
# df = open('data_file.csv', 'w')
#
# cw = csv.writer(df)
#
# c = 0
#
# for emp in Ed:
#     if c == 0:
#
#         # Writing headers of CSV file
#         h = emp.keys()
#         cw.writerow(h)
#         c += 1
#
#     # Writing data of CSV file
#     cw.writerow(emp.values())
#
# df.close()

def converter(request,data):
    with open(f'{request.user.username}_{current_time}.csv') as new_csv:
        json_data = json.load(data)
        result = json_data['result']
        new_csv.write(result)
        return new_csv