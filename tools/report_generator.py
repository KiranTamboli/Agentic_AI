import os
from fpdf import FPDF
from google.genai import types

def generate_pdf_report(title: str, body_text: str, filepath: str) -> str:
    """Generates a simple PDF report with a title and body text."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        pdf = FPDF()
        pdf.add_page()
        
        # Add Title
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, title.encode('latin-1', 'replace').decode('latin-1'), ln=1, align='C')
        pdf.ln(10)
        
        # Add Body Text
        pdf.set_font("Arial", size=11)
        
        # Handle markdown-like paragraphs and headers
        for paragraph in body_text.split('\n'):
            if paragraph.strip():
                if paragraph.startswith('#'):
                    pdf.set_font("Arial", 'B', 13)
                    safe_text = paragraph.replace('#', '').strip().encode('latin-1', 'replace').decode('latin-1')
                    pdf.cell(0, 10, safe_text, ln=1)
                    pdf.set_font("Arial", size=11)
                else:
                    safe_text = paragraph.encode('latin-1', 'replace').decode('latin-1')
                    pdf.multi_cell(0, 8, safe_text)
            else:
                pdf.ln(4)
        
        pdf.output(filepath)
        return f"Report successfully generated and saved to {filepath}."
        
    except Exception as e:
        return f"Error generating PDF report: {str(e)}"

generate_pdf_report_tool = types.FunctionDeclaration(
    name="generate_pdf_report",
    description="Generates a formal PDF report summarizing findings and saves it to the workspace.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "title": types.Schema(type=types.Type.STRING, description="The title of the report."),
            "body_text": types.Schema(type=types.Type.STRING, description="The comprehensive text content of the report."),
            "filepath": types.Schema(type=types.Type.STRING, description="The file path to save the PDF (e.g. workspace/session/report.pdf).")
        },
        required=["title", "body_text", "filepath"]
    )
)
