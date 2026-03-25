import os
import logging
import google.cloud.logging
from dotenv import load_dotenv

from google.adk import Agent
from google.adk.tools.tool_context import ToolContext

# --- Setup Logging and Environment ---
cloud_logging_client = google.cloud.logging.Client()
cloud_logging_client.setup_logging()

load_dotenv()

model_name = os.getenv("MODEL")

# --- Tool: Save input text to state ---
def save_text_to_state(tool_context: ToolContext, text: str) -> dict:
    """Saves the user's input text to agent state for summarization."""
    tool_context.state["INPUT_TEXT"] = text
    logging.info(f"[State updated] INPUT_TEXT saved.")
    return {"status": "success"}

# --- Agent 1: Summarizer ---
summarizer_agent = Agent(
    name="summarizer_agent",
    model=model_name,
    description="Summarizes the provided text into a concise output.",
    instruction="""
    You are an expert text summarizer.
    Your job is to read the INPUT_TEXT from state and produce a clear,
    concise summary that captures the key points.

    Guidelines:
    - Keep the summary to 3-5 sentences max
    - Use simple, clear language
    - Preserve the most important information
    - Do not add opinions or external information

    INPUT_TEXT:
    { INPUT_TEXT }
    """
)

# --- Root Agent: Entry point ---
root_agent = Agent(
    name="summarizer_entry",
    model=model_name,
    description="Entry point for the text summarization agent.",
    instruction="""
    You are a helpful text summarization assistant.
    - Greet the user and ask them to provide the text they want summarized.
    - When they provide text, use the 'save_text_to_state' tool to save it.
    - After saving, transfer control to the 'summarizer_agent'.
    """,
    tools=[save_text_to_state],
    sub_agents=[summarizer_agent]
)
