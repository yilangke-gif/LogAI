from openai import OpenAI

client = OpenAI(
    api_key="sk-256ee0141214411db3046b4361bbbabd",
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "说你好"}]
)
print(response.choices[0].message.content)