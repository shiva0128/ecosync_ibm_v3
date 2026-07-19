import os
from pydantic import BaseModel
from google.antigravity import Agent, LocalAgentConfig, from_file

class FacilityDataExtraction(BaseModel):
    legacy_t8_count: int
    daily_runtime_hours: float
    local_tariff_inr: float

async def extract_facility_data(file_path: str) -> FacilityDataExtraction:
    """
    Initializes an Antigravity Agent with LocalAgentConfig and extracts structured
    facility metrics from the provided file path using Gemini.
    """
    # Enforce response_schema to get structured JSON matching the Pydantic model
    config = LocalAgentConfig(
        system_instructions=(
            "You are an expert data auditor. Extract the fixture counts, daily runtimes, "
            "and energy tariffs from the provided utility bill or blueprint. "
            "Return strictly structured JSON matching the provided schema."
        ),
        response_schema=FacilityDataExtraction
    )
    
    # Run the Agent session using the async context manager
    async with Agent(config) as agent:
        # Ingest the file using from_file
        doc_primitive = from_file(file_path)
        
        # Pass the ingested document alongside the prompt to agent.chat
        response = await agent.chat([
            "Extract the facility data details from this file.",
            doc_primitive
        ])
        
        # Return the parsed structured output as Pydantic model
        structured_data = await response.structured_output()
        if isinstance(structured_data, dict):
            return FacilityDataExtraction(**structured_data)
        return structured_data
