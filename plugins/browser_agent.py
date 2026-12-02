import asyncio
import os
from dotenv import load_dotenv
from browser_use import Agent, Browser, ChatOpenAI
import tools

load_dotenv()

async def _run_browser_task(task: str) -> str:
    """Run a bounded local browser task using your existing free Groq key."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "Browser agent needs GROQ_API_KEY in .env to run online tasks."

    llm = ChatOpenAI(
        model="openai/gpt-oss-120b",
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )
    agent = Agent(
        task=task,
        llm=llm,
        browser=Browser("chromium"),  # Local Chrome/Chromium ($0, no cloud key)
        use_vision=False,
    )
    history = await agent.run(max_steps=8)
    return history.final_result() or "Browser task finished."

def handle(text: str):
    """Plugin: triggered by 'browse ...' (protected by Tier-3 Safety Gate)."""
    if not text.lower().startswith("browse "):
        return None

    task = text[7:].strip()
    if not task:
        return "Tell me what to browse, for example: browse open python.org and tell me the page title."

    if not tools._confirm_tier3(f"launch autonomous browser for: '{task}'"):
        return "Browser task cancelled by safety gate."

    print(f"  [Browser Use running locally: {task}]")
    try:
        return asyncio.run(_run_browser_task(task))
    except Exception as e:
        return f"Browser agent error: {e}"