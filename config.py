"""
Configuration settings for the Life Science Research Agent System
"""
import os
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class OpenAIConfig:
    """OpenAI API Configuration"""
    api_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", ""))
    model: str = "gpt-4o"
    temperature: float = 0.7
    max_tokens: int = 4096

@dataclass
class PubMedConfig:
    """PubMed API Configuration"""
    base_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    email: str = field(default_factory=lambda: os.environ.get("PUBMED_EMAIL", "research@example.com"))
    api_key: Optional[str] = field(default_factory=lambda: os.environ.get("PUBMED_API_KEY"))
    max_results: int = 20

@dataclass
class SemanticScholarConfig:
    """Semantic Scholar API Configuration"""
    base_url: str = "https://api.semanticscholar.org/graph/v1"
    api_key: Optional[str] = field(default_factory=lambda: os.environ.get("SEMANTIC_SCHOLAR_API_KEY"))
    max_results: int = 20

@dataclass
class AppConfig:
    """Main Application Configuration"""
    openai: OpenAIConfig = field(default_factory=OpenAIConfig)
    pubmed: PubMedConfig = field(default_factory=PubMedConfig)
    semantic_scholar: SemanticScholarConfig = field(default_factory=SemanticScholarConfig)
    
    # Report settings
    report_output_dir: str = "reports"
    max_literature_results: int = 30
    
    # Knowledge graph settings
    kg_max_nodes: int = 100
    kg_max_edges: int = 200
    
    # Web app settings
    host: str = "0.0.0.0"
    port: int = 5000
    debug: bool = False

# Global config instance
config = AppConfig()

def update_api_key(api_key: str):
    """Update OpenAI API key at runtime"""
    config.openai.api_key = api_key
    os.environ["OPENAI_API_KEY"] = api_key
