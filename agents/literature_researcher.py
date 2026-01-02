"""
Literature Researcher Agent - Conducts comprehensive literature research
"""
from typing import Dict, Any, List, Optional
import requests
import xml.etree.ElementTree as ET
import time
from agents.base import BaseAgent, AgentResponse, AgentContext
from config import config


class LiteratureResearcherAgent(BaseAgent):
    """
    Agent responsible for conducting comprehensive literature research
    using PubMed, Semantic Scholar, and other scientific databases.
    """
    
    def __init__(self):
        super().__init__(
            name="Literature Researcher",
            description="Conducts comprehensive literature research across scientific databases"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Conduct literature research based on sub-problems and key concepts.
        """
        self.log("Starting comprehensive literature research...")
        
        try:
            all_findings = []
            
            # Research each sub-problem
            for sub_problem in context.sub_problems:
                if isinstance(sub_problem, dict):
                    key_terms = sub_problem.get("key_terms", [])
                    title = sub_problem.get("title", "")
                else:
                    key_terms = [str(sub_problem)]
                    title = str(sub_problem)
                
                self.log(f"Researching: {title}")
                
                # Search PubMed
                pubmed_results = self._search_pubmed(key_terms)
                
                # Search Semantic Scholar
                semantic_results = self._search_semantic_scholar(key_terms)
                
                # Combine and analyze results
                findings = {
                    "sub_problem": title,
                    "pubmed_articles": pubmed_results,
                    "semantic_scholar_articles": semantic_results,
                    "total_articles": len(pubmed_results) + len(semantic_results)
                }
                all_findings.append(findings)
                
                # Rate limiting
                time.sleep(0.5)
            
            # Synthesize findings using LLM
            synthesis = self._synthesize_findings(context.original_query, all_findings)
            
            # Update context
            context.literature_findings = all_findings
            context.metadata["literature_synthesis"] = synthesis
            
            response = self.create_response(
                status="success",
                data={
                    "findings": all_findings,
                    "synthesis": synthesis,
                    "total_sources": sum(f["total_articles"] for f in all_findings)
                },
                message=f"Found {sum(f['total_articles'] for f in all_findings)} relevant articles"
            )
            context.add_log(response)
            
            return response
            
        except Exception as e:
            self.log(f"Error during literature research: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Literature research failed: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _search_pubmed(self, terms: List[str], max_results: int = None) -> List[Dict[str, Any]]:
        """Search PubMed for relevant articles"""
        max_results = max_results or config.pubmed.max_results
        
        try:
            # Build query
            query = " AND ".join([f'"{term}"' if " " in term else term for term in terms[:5]])
            
            # Search for IDs
            search_url = f"{config.pubmed.base_url}esearch.fcgi"
            search_params = {
                "db": "pubmed",
                "term": query,
                "retmax": max_results,
                "retmode": "json",
                "sort": "relevance",
                "email": config.pubmed.email
            }
            if config.pubmed.api_key:
                search_params["api_key"] = config.pubmed.api_key
            
            search_response = requests.get(search_url, params=search_params, timeout=30)
            search_data = search_response.json()
            
            id_list = search_data.get("esearchresult", {}).get("idlist", [])
            
            if not id_list:
                return []
            
            # Fetch article details
            fetch_url = f"{config.pubmed.base_url}efetch.fcgi"
            fetch_params = {
                "db": "pubmed",
                "id": ",".join(id_list),
                "retmode": "xml",
                "email": config.pubmed.email
            }
            if config.pubmed.api_key:
                fetch_params["api_key"] = config.pubmed.api_key
            
            fetch_response = requests.get(fetch_url, params=fetch_params, timeout=30)
            
            # Parse XML response
            articles = self._parse_pubmed_xml(fetch_response.text)
            return articles
            
        except Exception as e:
            self.log(f"PubMed search error: {str(e)}", "warning")
            return []
    
    def _parse_pubmed_xml(self, xml_text: str) -> List[Dict[str, Any]]:
        """Parse PubMed XML response into structured data"""
        articles = []
        
        try:
            root = ET.fromstring(xml_text)
            
            for article in root.findall(".//PubmedArticle"):
                try:
                    # Extract article info
                    medline = article.find(".//MedlineCitation")
                    article_data = medline.find(".//Article") if medline is not None else None
                    
                    if article_data is None:
                        continue
                    
                    pmid_elem = medline.find(".//PMID")
                    title_elem = article_data.find(".//ArticleTitle")
                    abstract_elem = article_data.find(".//Abstract/AbstractText")
                    
                    # Get authors
                    authors = []
                    author_list = article_data.find(".//AuthorList")
                    if author_list is not None:
                        for author in author_list.findall(".//Author"):
                            last = author.find("LastName")
                            first = author.find("ForeName")
                            if last is not None:
                                name = last.text or ""
                                if first is not None and first.text:
                                    name = f"{first.text} {name}"
                                authors.append(name)
                    
                    # Get journal and date
                    journal_elem = article_data.find(".//Journal/Title")
                    year_elem = article_data.find(".//Journal/JournalIssue/PubDate/Year")
                    
                    articles.append({
                        "pmid": pmid_elem.text if pmid_elem is not None else "",
                        "title": title_elem.text if title_elem is not None else "No title",
                        "abstract": abstract_elem.text if abstract_elem is not None else "No abstract available",
                        "authors": authors[:5],  # First 5 authors
                        "journal": journal_elem.text if journal_elem is not None else "",
                        "year": year_elem.text if year_elem is not None else "",
                        "source": "PubMed",
                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid_elem.text}/" if pmid_elem is not None else ""
                    })
                except Exception:
                    continue
                    
        except ET.ParseError as e:
            self.log(f"XML parsing error: {str(e)}", "warning")
        
        return articles
    
    def _search_semantic_scholar(self, terms: List[str], max_results: int = None) -> List[Dict[str, Any]]:
        """Search Semantic Scholar for relevant articles"""
        max_results = max_results or config.semantic_scholar.max_results
        
        try:
            query = " ".join(terms[:5])
            
            url = f"{config.semantic_scholar.base_url}/paper/search"
            params = {
                "query": query,
                "limit": max_results,
                "fields": "paperId,title,abstract,authors,year,venue,citationCount,url"
            }
            
            headers = {}
            if config.semantic_scholar.api_key:
                headers["x-api-key"] = config.semantic_scholar.api_key
            
            response = requests.get(url, params=params, headers=headers, timeout=30)
            data = response.json()
            
            articles = []
            for paper in data.get("data", []):
                authors = [a.get("name", "") for a in paper.get("authors", [])[:5]]
                articles.append({
                    "paper_id": paper.get("paperId", ""),
                    "title": paper.get("title", "No title"),
                    "abstract": paper.get("abstract") or "No abstract available",
                    "authors": authors,
                    "year": str(paper.get("year", "")),
                    "venue": paper.get("venue", ""),
                    "citation_count": paper.get("citationCount", 0),
                    "source": "Semantic Scholar",
                    "url": paper.get("url", "")
                })
            
            return articles
            
        except Exception as e:
            self.log(f"Semantic Scholar search error: {str(e)}", "warning")
            return []
    
    def _synthesize_findings(self, original_query: str, 
                            findings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use LLM to synthesize literature findings"""
        
        # Prepare findings summary for LLM
        findings_text = ""
        for finding in findings:
            findings_text += f"\n\n### {finding['sub_problem']}\n"
            all_articles = finding['pubmed_articles'] + finding['semantic_scholar_articles']
            for article in all_articles[:10]:  # Limit to top 10 per sub-problem
                findings_text += f"\n**{article.get('title', 'No title')}** ({article.get('year', 'N/A')})\n"
                abstract = article.get('abstract', '')[:500]
                if abstract:
                    findings_text += f"Abstract: {abstract}...\n"
        
        system_prompt = """You are an expert scientific literature analyst. Your task is to synthesize 
research findings from multiple sources into a coherent summary.

Provide your analysis in JSON format with the following structure:
{
    "executive_summary": "2-3 paragraph summary of key findings",
    "key_themes": [
        {
            "theme": "theme name",
            "description": "description of the theme",
            "supporting_evidence": ["list of key findings supporting this theme"],
            "relevance": "how this relates to the research question"
        }
    ],
    "research_gaps": [
        {
            "gap": "description of the gap",
            "importance": "why this gap matters",
            "potential_research_direction": "suggested approach to address"
        }
    ],
    "conflicting_findings": [
        {
            "topic": "topic with conflicting findings",
            "perspectives": ["different viewpoints"],
            "possible_resolution": "how to resolve or investigate"
        }
    ],
    "methodological_insights": ["key methodological approaches found"],
    "key_papers": [
        {
            "title": "paper title",
            "significance": "why this paper is important"
        }
    ]
}"""

        user_prompt = f"""Please synthesize the following literature findings for the research question:

RESEARCH QUESTION:
{original_query}

LITERATURE FINDINGS:
{findings_text}

Provide a comprehensive synthesis that identifies key themes, research gaps, and important insights."""

        try:
            return self.call_llm_json(system_prompt, user_prompt, temperature=0.3)
        except Exception as e:
            self.log(f"Synthesis error: {str(e)}", "warning")
            return {
                "executive_summary": "Unable to generate synthesis due to an error.",
                "key_themes": [],
                "research_gaps": [],
                "conflicting_findings": [],
                "methodological_insights": [],
                "key_papers": []
            }
