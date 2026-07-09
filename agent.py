import os
import json
from pydantic import BaseModel, Field
from typing import List, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from duckduckgo_search import DDGS
from composio_langchain import Action, ComposioToolSet

class AppResearchResult(BaseModel):
    app_name: str = Field(description="Name of the application")
    category: str = Field(description="Category of the app")
    one_line_description: str = Field(description="One-line description of what it does")
    official_website: str = Field(description="URL to the official website")
    developer_docs_url: str = Field(description="URL to developer documentation")
    auth_method: str = Field(description="Authentication Method (e.g. OAuth2, API Key, Basic Auth, Bearer Token, JWT, Session Cookie, Multiple)")
    self_serve_or_gated: str = Field(description="Self Serve / Trial / Paid Plan / Enterprise Only / Partner Approval / Contact Sales")
    credential_requirements: str = Field(description="Requirements to get credentials")
    api_type: str = Field(description="API Type (REST / GraphQL / gRPC / Webhooks / SDK / None)")
    api_surface: str = Field(description="Small / Medium / Large")
    important_apis: str = Field(description="Important APIs available")
    rate_limits: str = Field(description="Rate Limits if documented")
    webhook_support: str = Field(description="Yes / No")
    sdks_available: str = Field(description="SDKs Available (e.g. Python, JS, Go, Java, etc.)")
    mcp_server_available: str = Field(description="Official MCP / Community MCP / No MCP Found")
    composio_integration: str = Field(description="Yes / No")
    buildability_verdict: str = Field(description="Easy / Medium / Difficult / Impossible")
    main_blocker: str = Field(description="Main Blocker if any")
    confidence_score: int = Field(description="Confidence Score 0-100")
    evidence_urls: List[str] = Field(description="List of every source used")

class ResearchAgent:
    def __init__(self, openai_api_key=None):
        api_key = openai_api_key or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required")
        
        self.llm = ChatOpenAI(model="gpt-4o", api_key=api_key, temperature=0)
        self.toolset = ComposioToolSet()
        self.parser = JsonOutputParser(pydantic_object=AppResearchResult)
        
    def search_docs(self, query: str) -> str:
        """Helper to use DuckDuckGo search to find docs."""
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=3))
                return "\n".join([f"[{r['title']}]({r['href']}): {r['body']}" for r in results])
        except Exception as e:
            return f"Search failed: {e}"

    def research_app(self, app_name: str, hint: str) -> dict:
        """Research a single app and return the structured JSON."""
        print(f"Researching {app_name}...")
        
        # 1. Search for Official Docs
        docs_search = self.search_docs(f"{app_name} {hint} official developer API documentation")
        # 2. Search for Auth
        auth_search = self.search_docs(f"{app_name} API authentication oauth api key")
        # 3. Search for MCP
        mcp_search = self.search_docs(f"{app_name} MCP server model context protocol")
        
        context = f"Docs Search:\n{docs_search}\n\nAuth Search:\n{auth_search}\n\nMCP Search:\n{mcp_search}"
        
        prompt = PromptTemplate(
            template='''You are an expert AI Product Operations Research Agent.
Your goal is to research a SaaS application and generate a dataset for AI toolkits.
Do NOT guess. If unknown, say 'Unknown'.

App Name: {app_name}
Hint/Website: {hint}

Gathered Search Context:
{context}

Based on the context, extract the following fields. If information cannot be confirmed from the context, state "Unknown". 
Buildability Rules:
Easy: Public API, Public Auth, Stable Docs, Self-Serve
Medium: Minor limits, Paid API, Partial API
Difficult: Enterprise-only, Partner approval, Missing APIs
Impossible: No public API

Provide the output in the exact JSON format requested.
{format_instructions}
''',
            input_variables=["app_name", "hint", "context"],
            partial_variables={"format_instructions": self.parser.get_format_instructions()},
        )
        
        chain = prompt | self.llm | self.parser
        
        try:
            result = chain.invoke({"app_name": app_name, "hint": hint, "context": context})
            return result
        except Exception as e:
            print(f"Error researching {app_name}: {e}")
            return None
