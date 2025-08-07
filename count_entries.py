import json 

with open("./tuples_json_0.2.json", "r") as f:
    data = json.load(f)
    print(len(data))
