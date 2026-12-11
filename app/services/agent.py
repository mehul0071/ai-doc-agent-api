import json
from typing import Any, Callable, Dict, List
from app.config import Settings
from app.models.schemas import AgentResponse, ToolCallTrace
from app.services.database import DatabaseService
from app.services.vector_store import VectorStore
from app.tools.calculator import calculate
from app.tools.db_tools import make_db_tools
from app.tools.doc_search import make_doc_search_tool
from app.tools.python_executor import execute_python

SYSTEM_PROMPT = (
    "You are an AI assistant with access to tools for math calculations, "
    "sandboxed Python execution, searching uploaded documents, and database CRUD operations. "
    "Use tools whenever accurate computation, code execution, document retrieval, or data persistence is needed. "
    "When citing document search results, include the document name and page number or chunk ID."
)

TOOL_SCHEMAS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a mathematical expression safely (supports arithmetic and basic math functions).",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Math expression, e.g. 'sqrt(144) + 2**5'"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "execute_python",
            "description": "Execute Python code in an isolated sandbox and return stdout/stderr.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "Python code to execute. Use print() to output results."}
                },
                "required": ["code"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Search the uploaded document collection and return matching chunks with source references.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "top_k": {"type": "integer", "description": "Number of chunks to retrieve (1-10)", "default": 5},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_record",
            "description": "Create a new record in the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "category": {"type": "string", "default": "general"},
                },
                "required": ["title", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_records",
            "description": "Retrieve records from the database, optionally filtered by id, category, or search term.",
            "parameters": {
                "type": "object",
                "properties": {
                    "record_id": {"type": "integer"},
                    "category": {"type": "string"},
                    "search_term": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_record",
            "description": "Update an existing database record by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "record_id": {"type": "integer"},
                    "title": {"type": "string"},
                    "content": {"type": "string"},
                    "category": {"type": "string"},
                },
                "required": ["record_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_record",
            "description": "Delete a database record by ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "record_id": {"type": "integer"},
                },
                "required": ["record_id"],
            },
        },
    },
]


class AgentService:
    def __init__(self, vector_store: VectorStore, db: DatabaseService):
        self.client = Settings.model_api_key
        self.tools: Dict[str, Callable[..., str]] = {
            "calculator": calculate,
            "execute_python": execute_python,
            "search_documents": make_doc_search_tool(vector_store),
            **make_db_tools(db),
        }

    def run(self, query: str) -> AgentResponse:
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ]
        traces: List[ToolCallTrace] = []

        for _ in range(Settings.MAX_AGENT_ITERATIONS):
            response = self.client.chat.completions.create(
                model=Settings.LLM_MODEL,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
            )
            msg = response.choices[0].message
            messages.append(msg.model_dump(exclude_none=True))

            if not msg.tool_calls:
                return AgentResponse(
                    answer=msg.content or "",
                    tool_calls=traces,
                )

            for call in msg.tool_calls:
                tool_name = call.function.name
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {}

                tool_fn = self.tools.get(tool_name)
                if not tool_fn:
                    result = f"Error: Unknown tool '{tool_name}'."
                else:
                    try:
                        result = str(tool_fn(**args))
                    except Exception as exc:
                        result = f"Error executing '{tool_name}': {exc}"

                traces.append(
                    ToolCallTrace(
                        tool_name=tool_name,
                        arguments=args,
                        results=result,
                    )
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": result,
                    }
                )

        return AgentResponse(
            answer="Reached the maximum number of tool-calling steps without a final answer.",
            tool_calls=traces,
        )