from typing import TypedDict
from langgraph.graph import StateGraph

from rag.chain import rag_chain

class QAState(TypedDict):
    collection_id: str
    question: str
    answer: str

def generate(state: QAState):
    """Generate answer using RAG chain (synchronous for LangGraph)."""
    collection_id = state.get("collection_id")
    chain = rag_chain(collection_id=collection_id)
    answer = chain.invoke(state["question"])
    return {"answer": answer}

def build_graph():
    """Build the QA graph."""
    graph = StateGraph(QAState)
    graph.add_node("generate", generate)
    graph.set_entry_point("generate")
    graph.set_finish_point("generate")
    return graph.compile()
