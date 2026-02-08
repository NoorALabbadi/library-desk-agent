from pathlib import Path
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

from .llm import get_llm
from .langchain_tools import build_tools
from .storage import load_messages

BASE_DIR = Path(__file__).resolve().parent.parent
SYSTEM_PROMPT_PATH = BASE_DIR / "prompts" / "system.txt"

def _read_system_prompt() -> str:
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")

def agent_reply(session_id: str, user_msg: str) -> str:
    llm = get_llm()
    tools = build_tools(session_id)

    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessage(content=_read_system_prompt()),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
    )

    history_rows = load_messages(session_id)
    chat_history = []
    for r in history_rows:
        if r["role"] == "user":
            chat_history.append(HumanMessage(content=r["content"]))
        elif r["role"] == "assistant":
            chat_history.append(AIMessage(content=r["content"]))

    result = executor.invoke({"input": user_msg, "chat_history": chat_history})
    return result["output"]
