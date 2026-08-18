import pandas as pd
from google.genai import types

def preview_data_file(filepath: str) -> str:
    """Reads the first 5 rows and column names of a CSV file."""
    try:
        df = pd.read_csv(filepath)
        summary = f"Columns: {list(df.columns)}\n\nFirst 5 rows:\n{df.head().to_string()}"
        return summary
    except Exception as e:
        return f"Error reading file: {str(e)}"

preview_tool = types.FunctionDeclaration(
    name="preview_data_file",
    description="Reads the first 5 rows and column names of a CSV file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(type=types.Type.STRING, description="The path to the CSV file.")
        },
        required=["filepath"]
    )
)
