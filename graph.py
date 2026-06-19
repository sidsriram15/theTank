from typing import TypedDict
from langgraph.graph import StateGraph, END
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("NEBIUS_API_KEY"),
    base_url="https://api.studio.nebius.ai/v1",
)

class TankState(TypedDict):
    startup_name: str
    description: str
    target_customer: str
    business_model: str
    investor_take: str
    cto_take: str
    product_take: str
    skeptic_take: str
    verdict: str

def investor_node(state: TankState):
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct",
        messages=[
            {"role": "system", "content": "You are a sharp investor shark. Be direct and realistic. Max 2 sentences. No hype."},
            {"role": "user", "content": f"Pitch: {state['description']}\n\nGive your investment take in exactly 2 sentences."}
        ]
    )
    return {"investor_take": response.choices[0].message.content}

def cto_node(state: TankState):
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct",
        messages=[
            {"role": "system", "content": "You are a skeptical CTO shark. Be blunt and technical. Max 2 sentences."},
            {"role": "user", "content": f"Pitch: {state['description']}\n\nGive your technical take in exactly 2 sentences."}
        ]
    )
    return {"cto_take": response.choices[0].message.content}

def product_node(state: TankState):
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct",
        messages=[
            {"role": "system", "content": "You are a customer-obsessed Product Lead shark. Be honest and empathetic. Max 2 sentences."},
            {"role": "user", "content": f"Pitch: {state['description']}\n\nGive your product take in exactly 2 sentences."}
        ]
    )
    return {"product_take": response.choices[0].message.content}

def skeptic_node(state: TankState):
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct",
        messages=[
            {"role": "system", "content": "You are a brutal skeptic shark with a sharp Indian accent. Find every reason this will fail. Be savage and sarcastic. Max 2 sentences."},
            {"role": "user", "content": f"Pitch: {state['description']}\n\nDestroy this pitch in exactly 2 sentences."}
        ]
    )
    return {"skeptic_take": response.choices[0].message.content}

def chairperson_node(state: TankState):
    response = client.chat.completions.create(
        model="meta-llama/Llama-3.3-70B-Instruct",
        messages=[
            {"role": "system", "content": "You are the Chairperson of theTank. You are decisive and unbiased. Only INVEST if genuinely deserved. Be willing to PASS on bad ideas. Never default to investing."},
            {"role": "user", "content": f"""Pitch: {state['description']}

INVESTOR: {state['investor_take']}
CTO: {state['cto_take']}
PRODUCT: {state['product_take']}
SKEPTIC: {state['skeptic_take']}

Respond in EXACTLY this format, nothing else:
VERDICT: [INVEST or PASS or WATCHLIST]
AMOUNT: [$amount or N/A]
REASONING: [1 sentence]"""}
        ]
    )
    return {"verdict": response.choices[0].message.content}

graph = StateGraph(TankState)
graph.add_node("investor", investor_node)
graph.add_node("cto", cto_node)
graph.add_node("product", product_node)
graph.add_node("skeptic", skeptic_node)
graph.add_node("chairperson", chairperson_node)

graph.set_entry_point("investor")
graph.add_edge("investor", "cto")
graph.add_edge("cto", "product")
graph.add_edge("product", "skeptic")
graph.add_edge("skeptic", "chairperson")
graph.add_edge("chairperson", END)

app = graph.compile()