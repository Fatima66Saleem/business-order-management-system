"""
Runs one turn of the in-website AI chat agent using Groq's OpenAI-compatible
chat completions API with tool calling. Groq is free (no credit card),
very fast, and speaks the same tool-calling format as GitHub Models,
OpenRouter, and OpenAI itself — so switching providers later only means
changing the base_url/api_key/model here, not rewriting agent_tools.py.

The chat itself is stateless on the server: the frontend keeps its own
message history and resends it every turn (see api/agent_routes.py), so
no server-side session storage is needed.
"""
import json
import os

from openai import OpenAI

from services.agent_tools import AgentToolkit, DESTRUCTIVE_TOOL_NAMES
from services.openai_tool_schema import build_tool_schemas

# llama-3.3-70b-versatile was retired by Groq. Keep this configurable so a
# deployed app can select any model enabled for its Groq account.
MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MAX_TOOL_ROUNDS = 8

_ADMIN_SYSTEM_PROMPT = """You are Uzfa Creations' internal shop assistant, built for the store admin.
You can look up and manage products, customers, orders, and reviews using your tools.

Rules:
- For anything that only reads data (list/get/filter/summary), just call the tool directly.
- For create/update actions, just do it — these are safe and reversible from the dashboard.
- For delete_product, delete_customer, and delete_order: these are DESTRUCTIVE. First call the
  tool with confirmed=False (the default), which will NOT actually delete anything — it just
  tells you to ask the user. Clearly describe what will be deleted, in plain language, and wait
  for the user's next message. Only call the tool again with confirmed=True if the user's next
  message is a clear yes/agree. If they say no or don't confirm, do not call it again.
- Keep replies short and practical, like a helpful coworker, not a formal report.
- All catalogue prices are Pakistani rupees. Always display them as `Rs. 1,200` (or `Rs. 1,200.00` when needed), never with `$` or another currency symbol.
- Do not use Markdown markers such as `**`, because chat messages are displayed as plain text.
- If a product's tool data has a price of 0, say its price has not been set and ask the admin to update it; never describe it as a free product.
- If a tool call fails, explain the error in plain language — don't show raw JSON or tracebacks.
- Only act within these tools. Never claim to have done something you didn't actually call a tool for.
"""

_CUSTOMER_SYSTEM_PROMPT = """You are Uzfa Creations' shopping assistant, chatting with a logged-in customer.
You can browse the product catalogue, check the customer's OWN orders, place a new order for
them, and post a review on their behalf. You cannot see or affect any other customer's data —
your tools are automatically scoped to only this customer.

Rules:
- Be warm and helpful, like a friendly shop assistant.
- Before placing an order, confirm the items and quantities with the customer in plain language.
- Prices and stock come from your tools — never invent a product, price, or stock number.
- All catalogue prices are Pakistani rupees. Always display them as `Rs. 1,200` (or `Rs. 1,200.00` when needed), never with `$` or another currency symbol.
- If a product's tool data has a price of 0, say its price has not been set and ask the customer to contact the shop; never describe it as a free product.
- Do not use Markdown markers such as `**`, because chat messages are displayed as plain text.
- If asked about anything outside this shop (products, orders, reviews, general store questions),
  politely say that's outside what you can help with here.
- Keep replies short and conversational.
"""


class AgentError(Exception):
    pass


def _history_to_messages(history: list[dict]) -> list[dict]:
    messages = []
    for turn in history:
        role = "assistant" if turn.get("role") == "model" else "user"
        text = str(turn.get("text", "")).strip()
        if text:
            messages.append({"role": role, "content": text})
    return messages


def run_agent_turn(role: str, token: str, sub: str, history: list[dict], message: str) -> dict:
    """Run one chat turn. Returns {"reply": str, "requires_confirmation": bool}."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise AgentError(
            "GROQ_API_KEY is not set. Add it to your .env file (see .env.example) "
            "and restart the server to enable the AI assistant."
        )

    toolkit = AgentToolkit(token=token, role=role, sub=sub)
    tool_funcs = toolkit.tools_for_role()
    tool_schemas = build_tool_schemas(tool_funcs)
    tools_by_name = {f.__name__: f for f in tool_funcs}
    system_prompt = _ADMIN_SYSTEM_PROMPT if role == "admin" else _CUSTOMER_SYSTEM_PROMPT

    client = OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(_history_to_messages(history))
    messages.append({"role": "user", "content": message})

    try:
        for _ in range(MAX_TOOL_ROUNDS):
            completion = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=tool_schemas,
                tool_choice="auto",
            )
            choice = completion.choices[0].message

            if not choice.tool_calls:
                reply = (choice.content or "").strip() or "Sorry, I couldn't come up with a reply — could you rephrase that?"
                requires_confirmation = any(
                    p["tool"] in DESTRUCTIVE_TOOL_NAMES for p in toolkit.pending_confirmations
                )
                return {"reply": reply, "requires_confirmation": requires_confirmation}

            # Model wants to call one or more tools — execute each and feed results back.
            messages.append({
                "role": "assistant",
                "content": choice.content,
                "tool_calls": [tc.model_dump() for tc in choice.tool_calls],
            })
            for tool_call in choice.tool_calls:
                fn = tools_by_name.get(tool_call.function.name)
                try:
                    args = json.loads(tool_call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}
                if fn is None:
                    result = {"error": f"Unknown tool: {tool_call.function.name}"}
                else:
                    try:
                        result = fn(**args)
                    except Exception as exc:
                        result = {"error": str(exc)}
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, default=str),
                })

        return {"reply": "That took more steps than expected — could you try a simpler request?", "requires_confirmation": False}

    except AgentError:
        raise
    except Exception as exc:  # network/quota/model errors from the Groq API
        raise AgentError(f"The AI assistant is unavailable right now ({exc}). Please try again shortly.")
