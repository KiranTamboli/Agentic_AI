from google import genai
from google.genai import types
from dotenv import load_dotenv
from tools.web_search import search_web_tool, search_web
from tools.document_reader import read_document_tool, read_document
from tools.report_generator import generate_pdf_report_tool, generate_pdf_report
from tools.code_executor import write_tool, execute_tool, write_python_script, execute_script
from tools.data_previewer import preview_tool, preview_data_file

load_dotenv()

client = genai.Client()

agent_tools = [types.Tool(function_declarations=[
    preview_tool, 
    write_tool, 
    execute_tool,
    search_web_tool,
    read_document_tool,
    generate_pdf_report_tool
])]

def get_agent_response(prompt: str, workspace_dir: str, file_paths: list, chat=None):
    """Initializes the chat and sends a message, handling tool calls."""
    if chat is None:
        chat = client.chats.create(
            model="gemini-flash-lite-latest",
            config=types.GenerateContentConfig(
                tools=agent_tools,
                temperature=0
            )
        )
        
    files_context = "\n".join([f"- {fp}" for fp in file_paths])
    
    full_prompt = f"""You are an advanced Data Processing & Analysis Agent.
Your workspace directory is: '{workspace_dir}'

Currently uploaded files in your workspace:
{files_context if files_context else "- None"}

Capabilities:
1. Preview CSV files.
2. Read text from PDFs and TXTs.
3. Search the web for live data or context.
4. Write and execute Python scripts to analyze data.
5. Generate interactive charts using Plotly. IMPORTANT: Save Plotly charts as interactive HTML files (.html) in your workspace using `fig.write_html('workspace/.../chart.html')`. Do NOT use `.show()`.
6. Compile final findings into formal PDF reports.

CRITICAL RULES:
- INSIGHTS FIRST: Before you generate ANY chart, you MUST output analytical insights about the data to the user. Explain what the data means.
- NO RAW LINKS: Never output raw file paths, HTML links, or markdown file links (e.g., `[chart](chart.html)`) in your text responses. The Streamlit UI automatically detects and renders your saved files, so printing the paths is ugly and unnecessary.

Always save any output files (scripts, HTML charts, PDFs) EXCLUSIVELY inside your workspace directory.

User Request: {prompt}"""
    
    import time
    for i in range(3):
        try:
            response = chat.send_message(full_prompt)
            return response, chat
        except Exception as e:
            if "429" in str(e) and i < 2:
                time.sleep(30)
            else:
                raise e

# Export the functions so app.py can call them
tool_functions = {
    "preview_data_file": preview_data_file,
    "write_python_script": write_python_script,
    "execute_script": execute_script,
    "search_web": search_web,
    "read_document": read_document,
    "generate_pdf_report": generate_pdf_report
}
