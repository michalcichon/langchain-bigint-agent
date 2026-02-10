from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import ToolMessage

from agent.tools import bigint_python
from agent.prompt import SYSTEM_PROMPT


class BigIntAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4.1-mini",
            temperature=0
        ).bind_tools([bigint_python])

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", "{input}")
        ])

    def invoke(self, input_text: str) -> str:
        # 1. Ask the LLM
        messages = self.prompt.format_messages(input=input_text)
        response = self.llm.invoke(messages)

        # 2. If LLM calls a tool, execute it
        if response.tool_calls:
            tool_call = response.tool_calls[0]

            if tool_call["name"] != "bigint_python":
                raise RuntimeError("Unexpected tool call")

            tool_result = bigint_python.invoke(tool_call["args"])

            # 3. Return tool result directly (no second LLM pass needed)
            return tool_result

        # 4. If no tool was called, return the LLM's text response
        return response.content
