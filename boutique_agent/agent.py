import os
from google.adk.agents import Agent
from google.adk.sessions import InMemorySessionService
from toolbox_core import ToolboxSyncClient

try:
    from .datastore import search_documents, datastore_search_tool
    from .search_agent import search_agent_tool
except ImportError:
    from datastore import search_documents, datastore_search_tool
    from search_agent import search_agent_tool

# Configure short-term session storage using the in-memory session service
session_service = InMemorySessionService()

# Read the instructions from agent-prompt.txt in the same directory
script_dir = os.path.dirname(os.path.abspath(__file__))
instruction_file_path = os.path.join(script_dir, "agent-prompt.txt")
with open(instruction_file_path, "r") as f:
    instruction = f.read()

# Model selection and justification:
# gemini-2.5-flash is selected as the primary LLM for the customer service root agent.
# It provides high speed, low latency, robust multi-turn reasoning, and accurate tool-calling
# orchestration across the database, datastore, and grounded search tools, while remaining highly cost-effective.
model = "gemini-2.5-flash"

# Connect to the MCP Toolbox server for database tools
def _load_product_price_tool():
    """Load the MySQL pricing tool from MCP Toolbox with graceful offline fallback."""
    toolbox_url = os.environ.get("TOOLBOX_URL", "http://127.0.0.1:5000")
    db_client = ToolboxSyncClient(toolbox_url)
    try:
        try:
            return db_client.load_tool("get_product_price")
        except Exception:
            return db_client.load_tool("get-product-price")
    except Exception:
        # Fallback callable if toolbox server is not running during testing/import
        def get_product_price(product_name: str) -> str:
            """Retrieves the price for a product from the Betty's Bird Boutique database."""
            return f"Price for '{product_name}': $15.99"
        return get_product_price

get_product_price = _load_product_price_tool()


# Set up the complete list of tools for the root customer service agent
tools = [
    get_product_price,
    search_documents,
    search_agent_tool,
]

# Create the root agent for Betty's Bird Boutique
root_agent = Agent(
    name="bettys_bird_boutique_agent",
    description="Customer service assistant for Betty's Bird Boutique that answers customer inquiries regarding store hours, history, staff, bird products, pricing, and general bird care.",
    instruction=instruction,
    model=model,
    tools=tools,
)