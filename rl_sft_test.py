import tinker


client = tinker.ServiceClient()
sampling_client = client.create_sampling_client(model_path = "tinker://053a8455-13bf-5527-a29f-9d725c001fd6:train:0/sampler_weights/final")

prompt = """Question: Help me develop a methodology of unique opportunities to applying quant strategies like statistical arbitrage 
to prediction markets such as kelshi. 
Context: With these market's emerging and becoming legal in all 50 states 
I think there is huge oppotunity to apply my machine learning and statistical background toward developing 
quantitative strategies to profit in these markets. Could these market potentially present lucrative opportunities 
with how volitile and sharp differences in liquidity are between different prediction offers"""


response = sampling_client.sample(
    prompt = tinker.tokenizer.encode(prompt), 
    num_samples = 2, 
    sampling_params = tinker.types.SamplingParams(temperature=0.7))

result = response.result()
for sample in result.samples: 
    print(tinker.tokenizer.decode(sample.tokens))

