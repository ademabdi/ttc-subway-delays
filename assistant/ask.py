# assistant/ask.py
import re
from dotenv import load_dotenv
import anthropic
from assistant.context import build_context

load_dotenv()
client = anthropic.Anthropic()

SYSTEM = """You write DuckDB SQL to answer questions about Toronto (TTC) subway delays.

{context}

## Rules
- A delay is min_delay > 0, and an incident is any row
- Per-rider or per-user rates use mart_station_delay_rates, and everything else uses fct_subway_delays
- Filter and group on station_name, never station_raw
- Only query fct_subway_delays and mart_station_delay_rates.
- Return exactly one SQL query inside a ```sql code block.
- If the question can't be answered from this data, don't write SQL.
  Reply with one line starting NO_SQL: and the reason.
"""


def generate_sql(question: str) -> str:
    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=4000,
        system=SYSTEM.format(context=build_context()),
        messages=[{"role": "user", "content": question}],
    )
    
    text = "".join(block.text for block in response.content if block.type == "text")

    if text.lstrip().upper().startswith("NO_SQL"):
        return text
    match = re.search(r"```sql\s*(.*?)\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    
    if not match:
        raise ValueError(
            f"Expected a ```sql``` block or NO_SQL, but none was found "
            f"(stop_reason={response.stop_reason!r}). Response preview: {text[:200]!r}"
        )

    return match.group(1)

if __name__ == "__main__":
    import sys
    print(generate_sql(sys.argv[1]))