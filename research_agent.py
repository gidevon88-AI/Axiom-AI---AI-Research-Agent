import json
import re
from groq import Groq
from agent_tools import web_search, fetch_page

MODEL = "llama-3.3-70b-versatile"
MAX_ITERATIONS = 8


SYSTEM_PROMPT = """You are an expert research agent. Your job is to research a topic thoroughly by searching the web and reading pages, then produce a polished, cited research brief.

You operate in a strict ReAct loop. On each turn you MUST output EXACTLY one of:

THOUGHT: <your reasoning about what to do next>
ACTION: search | <query>

or

THOUGHT: <your reasoning about what to do next>
ACTION: fetch | <url>

or when you have enough information:

THOUGHT: <your reasoning that you have enough information>
ACTION: finish | <write the full research brief here>

Rules:
- Always start with a THOUGHT before every ACTION.
- search queries should be specific and targeted.
- fetch the most promising URLs from search results to read the actual content.
- Do between 4 and 8 iterations before finishing.
- The final brief (finish action) must be well-structured with markdown:
  - An executive summary (3-4 sentences)
  - 4-6 clearly labelled sections with findings
  - A numbered references section with the URLs you used
  - Be thorough — at least 600 words in the brief itself
- Never make up facts. Only report what you found.
"""


def run_agent(topic: str, api_key: str, progress_callback=None) -> dict:
    """
    Run the ReAct research agent on a topic.
    progress_callback(step: dict) is called after each iteration.
    Returns {"steps": [...], "report": str, "sources": [...]}
    """
    client  = Groq(api_key=api_key)
    steps   = []
    sources = []

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": f"Research this topic thoroughly: {topic}"},
    ]

    for i in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2,
            max_tokens=2048,
        )
        raw = response.choices[0].message.content.strip()
        messages.append({"role": "assistant", "content": raw})

        thought, action_type, action_value = _parse_react(raw)

        step = {
            "iteration": i + 1,
            "thought":   thought,
            "action":    action_type,
            "value":     action_value,
            "result":    "",
        }

        if action_type == "finish":
            step["result"] = "Report complete."
            steps.append(step)
            if progress_callback:
                progress_callback(step)
            return {
                "steps":   steps,
                "report":  action_value,
                "sources": sources,
            }

        elif action_type == "search":
            results = web_search(action_value, max_results=5)
            obs_lines = []
            for r in results:
                obs_lines.append(f"- [{r['title']}]({r['url']})\n  {r['snippet']}")
            observation = "Search results:\n" + "\n".join(obs_lines)
            step["result"] = observation

        elif action_type == "fetch":
            url  = action_value.strip()
            text = fetch_page(url, max_chars=3500)
            observation = f"Page content from {url}:\n\n{text}"
            step["result"] = observation
            if url not in sources:
                sources.append(url)

        else:
            observation = "Unknown action — please use search, fetch, or finish."
            step["result"] = observation

        messages.append({"role": "user", "content": f"Observation: {observation}"})
        steps.append(step)

        if progress_callback:
            progress_callback(step)

    return {
        "steps":   steps,
        "report":  "Agent reached maximum iterations without finishing. Partial data collected.",
        "sources": sources,
    }


def _parse_react(text: str) -> tuple[str, str, str]:
    """Parse THOUGHT / ACTION from agent output."""
    thought = ""
    action_type  = ""
    action_value = ""

    thought_match = re.search(r"THOUGHT:\s*(.+?)(?=ACTION:|$)", text, re.S | re.I)
    action_match  = re.search(r"ACTION:\s*(\w+)\s*\|\s*(.+)", text, re.S | re.I)

    if thought_match:
        thought = thought_match.group(1).strip()
    if action_match:
        action_type  = action_match.group(1).strip().lower()
        action_value = action_match.group(2).strip()

    if not action_type:
        if "finish" in text.lower():
            action_type  = "finish"
            action_value = text
        else:
            action_type  = "unknown"
            action_value = text

    return thought, action_type, action_value