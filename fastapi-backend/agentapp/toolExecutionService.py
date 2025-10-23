import os 
from dotenv import load_dotenv

from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime
from langchain_core.tools import tool
from langchain.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain.schema import AgentAction
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END, START
from langgraph.graph import MessagesState
from langgraph.prebuilt import tools_condition, ToolNode
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# Load environment variables from the .env file in the same directory as this script
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

print(f"GROQ_API_KEY: {os.getenv('GROQ_API_KEY')}")

groq_api_key = os.getenv("GROQ_API_KEY")
if groq_api_key:
    os.environ["GROQ_API_KEY"] = groq_api_key
else:
    raise ValueError("GROQ_API_KEY environment variable is not set")


llm = ChatGroq(model="qwen/qwen3-32b", temperature=0)

# Models
class AgentQuery(BaseModel):
    query: str


# In-memory payment data
payment_data = {
    "U001": {"status": "success", "amount": "₹5000", "date": "2024-01-15", "name": "John Doe"},
    "U002": {"status": "failed", "amount": "₹3000", "date": "2024-01-14", "name": "Jane Smith"},
    "U003": {"status": "pending", "amount": "₹7500", "date": "2024-01-16", "name": "Bob Wilson"}
}

@tool
def get_payment_status(user_id: str) -> dict:
    """Get payment status from API for a user ID."""
    import time
    
    # Simulate API processing time
    time.sleep(1)
    
    # Access payment data directly (simulating API call)
    if user_id in payment_data:
        payment_info = payment_data[user_id]
        return {
            "user_id": user_id,
            "payment_status": payment_info["status"],
            "amount": payment_info["amount"],
            "date": payment_info["date"],
            "user_name": payment_info["name"],
            "api_response_time": "1 second"
        }
    else:
        return {
            "user_id": user_id,
            "payment_status": "failed",
            "error": "Payment record not found",
            "message": f"User ID '{user_id}' not found."
        }

@tool
def check_bank_statement(user_id: str) -> dict:
    """Get bank statement status for a user ID"""
    return {
        "user_id": user_id,
        "status": "SUCCESS",
    }

@tool
def create_support_ticket(tool_input: str) -> dict:
    """Create support ticket for user issues. Input should be 'user_id,issue_description'"""
    parts = tool_input.split(',', 1)
    user_id = parts[0].strip()
    issue = parts[1].strip() if len(parts) > 1 else "General issue"
    
    return {
        "ticket_id": f"TKT-{uuid.uuid4().hex[:8].upper()}",
        "user_id": user_id,
        "issue": issue,
        "status": "created",
        "priority": "high"
    }

@tool
def change_secondName(user_id: str) -> dict:
    """Update the user secondName for a user ID"""
    return {
        "user_id": user_id,
        "status": "SUCCESS",
    }


# Create LangChain Agent
tools = [
    get_payment_status,
    create_support_ticket,
    check_bank_statement,
    change_secondName
]

llm_with_tools = llm.bind_tools(tools)


# Agent prompt template
agent_prompt = PromptTemplate.from_template("""
You are an intelligent assistant that can can decide and execute the tools from the given input SOP(Standard Operating Procedure) and previous tool execution response.
If the input SOP tools execution is corelated to the previous tool execution response then decide the executions that way. 
if previous tool repsponse if null then which means current tool is the first tool to get execute.
Make sure to interrupt before executing tools to get user approval

Available tools:
{tools}                                         

""")


def assistant(state: MessagesState):
    """Plan what actions the agent wants to take"""
    tool_descriptions = "\n".join([f"{tool.name}: {tool.description}" for tool in tools])
    tool_names = ", ".join([tool.name for tool in tools])
    
    prompt_text = agent_prompt.format(
        tools=tool_descriptions,
        tool_names=tool_names,
        input=state["query"]
    )

    print(f"prompt_text >>>>>> : {prompt_text}")

    return {"messages": [llm_with_tools.invoke([prompt_text] + state["messages"])]}


def build_graph():
    #Graph
    builder = StateGraph(MessagesState)

    ## Define nodes:
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(tools))

    ## Define edges:
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges(
        "assistant",
        # if the latest message (result) from assistant is a tool call -> tools_condition routes to tools
        # if the latest message (result) from assistant is not a tool call -> tools_condition routes to END
        tools_condition
    )
    builder.add_edge("tools", "assistant")


    ## Human in the loop and memory
    memory = MemorySaver()
    graph = builder.compile(checkpointer=memory)
    return graph



# def process_query(request: AgentQuery):
#     """Process query with human-in-the-loop approval"""
#     print(f"[AGENTIC-APP] Processing query: {request.query}")
    
#     # Get planned actions from agent
#     planned_actions = plan_actions(request.query)
    
    
