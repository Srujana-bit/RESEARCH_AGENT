import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from tools import web_search, read_page

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_STEPS = 6

SYSTEM = (
    "You are a research assistant. Follow this process: "
    "1) Call web_search ONCE or TWICE at most. Never repeat a similar search. "
    "2) Then call read_page on the 1-2 most relevant URLs. "
    "3) Then write your answer. "
    "Answer in 5-8 sentences using only what you found. End with a 'Sources:' list "
    "of the URLs you used. If you cannot find a reliable answer, say so instead of "
    "guessing. For follow-up questions, use the earlier conversation for context."
)

TOOLS = {"web_search": web_search, "read_page": read_page}


def call_model(history, config, retries=4):
    """Call Gemini and retry with growing waits if it is busy (503) or rate-limited (429)."""
    for attempt in range(retries):
        try:
            return client.models.generate_content(
                model=MODEL, contents=history, config=config
            )
        except errors.APIError as e:
            if e.code in (429, 500, 503) and attempt < retries - 1:
                wait = 2 ** attempt
                print(f"  (model busy, error {e.code}. Retrying in {wait}s...)")
                time.sleep(wait)
            else:
                raise


def run_agent(question, history=None, on_step=None):
    """Returns (answer, history). Pass the history back in to give the agent memory."""
    history = history if history is not None else []
    start = len(history)  # where this turn began, so we can undo it on failure
    history.append(types.Content(role="user", parts=[types.Part(text=question)]))

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        tools=[web_search, read_page],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    # On the last step, tool calling is switched off so the model MUST answer
    final_config = types.GenerateContentConfig(
        system_instruction=SYSTEM + " You have no steps left. Answer now using what you found.",
        tools=[web_search, read_page],
        tool_config=types.ToolConfig(
            function_calling_config=types.FunctionCallingConfig(mode="NONE")
        ),
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    for step in range(1, MAX_STEPS + 1):
        cfg = final_config if step == MAX_STEPS else config
        try:
            response = call_model(history, cfg)
        except Exception as e:
            del history[start:]  # undo this turn so memory stays clean
            return f"Sorry, the model failed: {str(e)[:150]}", history

        history.append(response.candidates[0].content)
        calls = response.function_calls
        if not calls:  # no tool requested -> final answer
            return response.text or "No answer was produced.", history

        result_parts = []
        for call in calls:
            args = dict(call.args or {})
            print(f"Step {step}: {call.name}({args})")
            if on_step:  # lets the Streamlit page show live progress
                on_step(call.name, args)
            tool = TOOLS.get(call.name)
            try:
                result = tool(**args) if tool else f"Unknown tool: {call.name}"
            except Exception as e:
                result = f"Tool error: {e}"
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name, response={"result": result}
                )
            )
        history.append(types.Content(role="user", parts=result_parts))

    del history[start:]
    return "I couldn't finish within the step limit. Try a more specific question.", history


if __name__ == "__main__":
    memory = []
    print("Research agent ready. Type 'quit' to exit.")
    while True:
        q = input("\nAsk a question: ").strip()
        if q.lower() in ("quit", "exit", ""):
            break
        answer, memory = run_agent(q, memory)
        print("\nANSWER:\n" + answer)