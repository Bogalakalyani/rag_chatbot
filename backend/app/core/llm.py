import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
from typing import List, Dict, Any
from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableLambda 
from langchain_core.prompt_values import ChatPromptValue

from config import settings

load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = settings.LANGCHAIN_TRACING_V2
os.environ["LANGCHAIN_ENDPOINT"] = settings.LANGCHAIN_ENDPOINT
os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT

class InferenceClientWithFallback:
    def __init__(self):
        self.primary_client = InferenceClient(
                                    provider=settings.PROVIDER,
                                    api_key=settings.HUGGINGFACEHUB_API_TOKEN,  
                                )
        self.ROLE_MAP = {
            "human": "user",
            "ai": "assistant",
            "system": "system",
            "tool": "tool"
        }
        
    def chat_completions_with_fallback(
        self,
        messages: List[Dict[str, str]],
        **kwargs: Any,
    ):
        try:
            completion = self.primary_client.chat.completions.create(
                model=settings.PRIMARY_MODEL,
                messages=messages,
                **kwargs,
            )
            return completion
        except Exception as e:
            try:
                completion = self.primary_client.chat.completions.create(
                    model=settings.FALLBACK_MODEL,
                    messages=messages,
                    **kwargs,
                )
                return completion
            except Exception as fallback_e:
                raise Exception("All clients failed to generate a response.")
            
    def call_hf_chat_completions(self,prompt_value: ChatPromptValue) -> str:
        """Calls the Hugging Face Inference Client chat completions."""
        messages = prompt_value.messages
        if not isinstance(messages, list):
            raise TypeError(f"Expected messages attribute to be a list, but received {type(messages)}")

        if messages and not all(isinstance(msg, BaseMessage) for msg in messages):
            pass
        try:
            formatted_messages = [{"role": self.ROLE_MAP.get(msg.type, msg.type), "content": msg.content} for msg in messages]
            response = self.chat_completions_with_fallback(
                messages=formatted_messages,
            )
            if response.choices and response.choices[0].message:
                return response.choices[0].message.content
            else:
                return ""
        except AttributeError as e:
 
            raise e 
        except Exception as e:
            raise

client = InferenceClientWithFallback()
hf_chat_runnable = RunnableLambda(client.call_hf_chat_completions)

def llm():
    """
    Return the LLM runnable for use in chains.
    """
    return hf_chat_runnable
