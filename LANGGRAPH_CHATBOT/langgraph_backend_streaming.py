from langgraph.graph import START,END,StateGraph
from langchain_openai import ChatOpenAI
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage,HumanMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()
llm= ChatOpenAI()

class ChatState(TypedDict):
    messages : Annotated[list[BaseMessage], add_messages]
    
def chat_node(state:ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages': [response]}

#checkpointer
checkpointer = InMemorySaver()

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)

for message_chunk,metadata in chatbot.stream(
    {'messages': [HumanMessage(content="what is the recipe for pasta?")]},
    config = {'configurable': {'thread_id': 'thread-1'}},
    stream_mode = 'messages'
):
    if message_chunk.content:
        print(message_chunk.content,end=' ',flush=True)

print(type(chatbot))

