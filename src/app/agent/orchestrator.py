import json
from typing import Any

from ..config import settings
from ..services.llm_groq import GroqLLM
from .tools import get_anomalies

TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_anomalies",
        "description": "Fetches network traffic rows between start_date and end_date (inclusive) and returns model-detected anomalies.",
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format",
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format",
                },
                "limit": {
                    "type": "integer",
                    "description": "Max rows to analyze (safety limit)",
                    "default": 2000,
                },
            },
            "required": ["start_date", "end_date"],
        },
    },
}


SYSTEM_PROMPT = """You are an anomaly detection assistant.
Users will ask questions like: "Detect anomalies between 31st Dec 2024 and 1st Jan 2025".
Your job:
1) Extract start_date and end_date as YYYY-MM-DD (UTC dates).
2) Call the tool get_anomalies(start_date,end_date).
3) Summarize results clearly:
   - date range
   - total rows analyzed
   - number of anomalies
   - short bullet list of the most notable anomalies (do not dump everything)
4) Always be concise. If anomaly_count=0, say so clearly.
5) Offer a report download link if available.
If the user provides only one date, use it as both start_date and end_date.
If the user provides an invalid range, ask for clarification.
"""


def _make_llm():
    return GroqLLM(api_key=settings.groq_api_key, model=settings.groq_model)


async def run_chat(user_message: str) -> dict[str, Any]:
    llm = _make_llm()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    # Ask Groq with tool schema (function calling)
    completion = llm.client.chat.completions.create(
        model=llm.model,
        messages=messages,
        tools=[TOOL_SCHEMA],
        tool_choice="auto",
        temperature=0.2,
        max_completion_tokens=800,
    )

    msg = completion.choices[0].message

    # If model called the tool
    if getattr(msg, "tool_calls", None):
        tool_call = msg.tool_calls[0]
        args = json.loads(tool_call.function.arguments)

        result = await get_anomalies(
            start_date=args["start_date"],
            end_date=args["end_date"],
            limit=args.get("limit", 2000),
        )

        # Send tool result back to LLM for summarization
        messages.append(msg)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": "get_anomalies",
                "content": json.dumps(result),
            }
        )

        final = llm.client.chat.completions.create(
            model=llm.model,
            messages=messages,
            temperature=0.2,
            max_completion_tokens=800,
        )

        answer = final.choices[0].message.content or ""
        return {"answer": answer, "tool_result": result}

    # If no tool call, just return LLM text (rare; usually date parsing works)
    return {"answer": msg.content or "", "tool_result": None}
