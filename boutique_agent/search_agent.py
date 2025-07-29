import os
from google.adk.agents import Agent
from google.adk.tools import AgentTool, google_search

# Definition of an agent tool that accesses Grounding with Google Search

# Read the instructions from search-prompt.txt in the same directory
script_dir = os.path.dirname(os.path.abspath(__file__))
instruction_file_path = os.path.join(script_dir, "search-prompt.txt")
with open(instruction_file_path, "r") as f:
    instruction = f.read()

# Model selection and justification:
# gemini-2.5-flash is selected as the search agent model because it provides exceptional
# reasoning speed, minimal latency, strong tool-calling precision for Google Search grounding,
# and high cost efficiency for interactive real-time general knowledge queries.
model = "gemini-2.5-flash"

# Define the sub-agent configured with Google Search grounding tool
search_agent = Agent(
    name="search_agent",
    description="Answers general knowledge questions using Google Search grounding",
    instruction=instruction,
    model=model,
    tools=[google_search],
)
_search_agent = search_agent

# Create an AgentTool wrapper around search_agent so it can be invoked as a tool by the root agent
search_agent_tool = AgentTool(agent=search_agent)

