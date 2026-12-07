"""Track actual LangChain model and tool calls for one API request."""

from langchain_core.callbacks import BaseCallbackHandler


class RequestMetrics(BaseCallbackHandler):
    def __init__(self):
        self.llm_calls = 0
        self.tools_called = []

    def on_llm_start(self, serialized, prompts, **kwargs):
        self.llm_calls += 1

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.llm_calls += 1

    def on_tool_start(self, serialized, input_str, **kwargs):
        name = serialized.get("name", "unknown_tool")
        self.tools_called.append(name)