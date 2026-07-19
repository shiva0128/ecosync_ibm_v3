from pydantic import BaseModel
from typing import List
from google.antigravity import Agent, LocalAgentConfig

class NormalizedBid(BaseModel):
    vendor_name: str
    total_cost_inr: float
    warranty_years: int
    installation_included: bool
    taxes_included: bool

class NormalizedBidList(BaseModel):
    bids: List[NormalizedBid]

async def normalize_bids(raw_bids_text: str) -> List[NormalizedBid]:
    """
    Normalizes a set of raw text vendor bids into structured comparisons
    using the Antigravity Agent connection.
    """
    config = LocalAgentConfig(
        system_instructions=(
            "You are a neutral procurement parser. Extract the warranty length, "
            "installation costs, and tax inclusions from the provided bid texts. "
            "Output a list of normalized data. You must NOT rank them, "
            "summarize them subjectively, or recommend a winner."
        ),
        response_schema=NormalizedBidList
    )
    
    async with Agent(config) as agent:
        response = await agent.chat(raw_bids_text)
        
        structured_data = await response.structured_output()
        if isinstance(structured_data, dict):
            # If returned as raw dict, parse it using the wrapper Pydantic model
            parsed_list = NormalizedBidList(**structured_data)
            return parsed_list.bids
        elif hasattr(structured_data, 'bids'):
            return structured_data.bids
        return []
