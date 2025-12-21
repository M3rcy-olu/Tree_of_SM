import json 

with open("./tuples_json_0.2.json", "r") as f:
    data = json.load(f)
    
# print(data[1], type(data[1]))

def convert_to_jsonl(sample):
    if type(sample) != dict: 
        return None
    else:
        data = {"messages": [
            {"role": "user", "content": f"Question: {sample['q']}\nContext: {sample['c']}\nGiven the provided question and context, come up with a methodology and the data needed to execute the methodology to answer the question."},
            {"role": "assistant", "content": f"Methodology: {sample['m']}\nData: {sample['d']}"},
        ]}
        return data

jsonl_data = []
for item in data:
    data_jsonl = convert_to_jsonl(item)
    if data_jsonl is not None:
        jsonl_data.append(data_jsonl)


with open("./tuples_jsonl.jsonl", "w") as f:
    for item in jsonl_data:
        f.write(json.dumps(item) + "\n") 

print("done")

