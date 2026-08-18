from duckduckgo_search import DDGS
from google.genai import types

def search_web(query: str) -> str:
    """Searches the web using DuckDuckGo and returns the top 3 results."""
    try:
        results = DDGS().text(query, max_results=3)
        formatted_results = []
        for r in results:
            formatted_results.append(f"Title: {r.get('title', '')}\nLink: {r.get('href', '')}\nSnippet: {r.get('body', '')}\n")
        return "\n".join(formatted_results) if formatted_results else "No results found."
    except Exception as e:
        return f"Error searching the web: {str(e)}"

search_web_tool = types.FunctionDeclaration(
    name="search_web",
    description="Searches the web for current information, news, or general knowledge.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "query": types.Schema(type=types.Type.STRING, description="The search query.")
        },
        required=["query"]
    )
)
