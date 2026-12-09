from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()   # finds ANTHROPIC_API_KEY on its own

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=100,
    messages=[{"role": "user", "content": "Reply with one word: ready"}],
)
print(response.content[0].text)
print(response.usage)            # tokens in and out, which is what you pay for