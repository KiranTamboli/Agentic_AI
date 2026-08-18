import os
from PyPDF2 import PdfReader
from google.genai import types

def read_document(filepath: str) -> str:
    """Extracts text from a PDF, TXT, or Markdown file."""
    try:
        if not os.path.exists(filepath):
            return f"Error: File {filepath} not found."
            
        ext = os.path.splitext(filepath)[1].lower()
        
        if ext == '.pdf':
            reader = PdfReader(filepath)
            text = ""
            for i, page in enumerate(reader.pages):
                text += f"\n--- Page {i+1} ---\n"
                text += page.extract_text() or ""
            return text.strip() or "No readable text found in PDF."
            
        elif ext in ['.txt', '.md', '.csv', '.json']:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            # If it's too long, truncate to avoid massive context bloating
            if len(content) > 20000:
                return content[:20000] + "\n...[Content truncated due to length]..."
            return content
            
        else:
            return f"Error: Unsupported file format {ext}. Supported formats are .pdf, .txt, .md, .csv, .json."
            
    except Exception as e:
        return f"Error reading document: {str(e)}"

read_document_tool = types.FunctionDeclaration(
    name="read_document",
    description="Extracts and reads the text content from a PDF, TXT, or Markdown file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(type=types.Type.STRING, description="The path to the document file.")
        },
        required=["filepath"]
    )
)
