from pydantic import BaseModel
from google.antigravity import Agent, LocalAgentConfig
from fpdf import FPDF
from datetime import datetime


class HazardousWeightEstimate(BaseModel):
    estimated_weight_kg: float


async def estimate_hazardous_weight(equipment_type: str, quantity: int) -> float:
    """
    Uses an Antigravity Agent to estimate the hazardous material weight
    (mercury, glass, etc.) for legacy equipment being replaced.
    Returns the estimated weight in kilograms.
    """
    config = LocalAgentConfig(
        system_instructions=(
            "Calculate the estimated hazardous material weight (specifically mercury "
            "and glass) based on the provided count of legacy equipment being replaced. "
            "Return the estimated weight in kilograms as a simple number."
        ),
        response_schema=HazardousWeightEstimate
    )

    prompt = (
        f"Equipment type: {equipment_type}\n"
        f"Quantity being replaced: {quantity}\n"
        f"Estimate the total hazardous material weight in kilograms."
    )

    async with Agent(config) as agent:
        response = await agent.chat(prompt)

        structured_data = await response.structured_output()
        if isinstance(structured_data, dict):
            parsed = HazardousWeightEstimate(**structured_data)
            return parsed.estimated_weight_kg
        elif hasattr(structured_data, 'estimated_weight_kg'):
            return structured_data.estimated_weight_kg
        return 0.0


def generate_manifest_pdf(
    manifest_id: str,
    institution_name: str,
    vendor_name: str,
    equipment_type: str,
    quantity: int,
    recycler_name: str,
    estimated_weight_kg: float,
) -> bytes:
    """
    Generates a formatted E-Waste Disposal Manifest PDF using fpdf2.
    Returns the PDF content as bytes for st.download_button.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # --- Header ---
    pdf.set_fill_color(16, 185, 129)  # EcoSync green
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(255, 255, 255)
    pdf.set_y(8)
    pdf.cell(0, 12, "E-Waste Disposal Manifest", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, "EcoSync Circular Economy Compliance Document", align="C", new_x="LMARGIN", new_y="NEXT")

    # --- Date and Manifest ID ---
    pdf.set_y(48)
    pdf.set_text_color(60, 60, 60)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(95, 8, f"Manifest Reference: {manifest_id[:8]}...", new_x="RIGHT")
    pdf.cell(95, 8, f"Date Issued: {datetime.now().strftime('%d %B %Y')}", align="R", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)

    # --- Section helper ---
    def section_header(title):
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(16, 185, 129)
        pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(16, 185, 129)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)

    def field_row(label, value):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(60, 7, label, new_x="RIGHT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 7, str(value), new_x="LMARGIN", new_y="NEXT")

    # --- Institution Details ---
    section_header("1. Institution Details")
    field_row("Institution Name:", institution_name)
    pdf.ln(2)

    # --- Vendor Details ---
    section_header("2. Upgrade Vendor Details")
    field_row("Vendor Company:", vendor_name)
    pdf.ln(2)

    # --- Equipment Replacement Summary ---
    section_header("3. Equipment Replacement Summary")
    field_row("Legacy Equipment Type:", equipment_type)
    field_row("Units Being Replaced:", f"{quantity:,}")
    pdf.ln(2)

    # --- Hazardous Weight Estimate ---
    section_header("4. AI-Estimated Hazardous Material Weight")
    field_row("Estimated Weight:", f"{estimated_weight_kg:,.2f} kg")
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 6, "* Weight estimated by EcoSync AI Agent (mercury + glass composition analysis)", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # --- Assigned Recycler ---
    section_header("5. Assigned CPCB-Certified Recycler")
    field_row("Recycler Company:", recycler_name)
    field_row("Compliance Status:", "PENDING PICKUP")
    pdf.ln(4)

    # --- Footer ---
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(140, 140, 140)
    pdf.cell(0, 5, "This document is generated automatically by EcoSync for CPCB regulatory compliance.", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, "Retain this manifest for audit and legal records.", align="C", new_x="LMARGIN", new_y="NEXT")

    return pdf.output()
