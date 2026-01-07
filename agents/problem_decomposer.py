"""
Problem Decomposer Agent - Breaks down complex biological questions into sub-problems
"""
from typing import Dict, Any, List
from agents.base import BaseAgent, AgentResponse, AgentContext


class ProblemDecomposerAgent(BaseAgent):
    """
    Agent responsible for decomposing complex biological research questions
    into manageable sub-problems using scientific reasoning.
    """
    
    def __init__(self):
        super().__init__(
            name="Problem Decomposer",
            description="Decomposes complex biological questions into sub-problems"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Decompose the research question into sub-problems.
        """
        self.log(f"Decomposing research question: {context.original_query[:100]}...")
        
        try:
            decomposition = self._decompose_question(context.original_query)
            
            # Update context with sub-problems
            context.sub_problems = decomposition.get("sub_problems", [])
            context.metadata["key_concepts"] = decomposition.get("key_concepts", [])
            context.metadata["research_domains"] = decomposition.get("research_domains", [])
            context.metadata["problem_type"] = decomposition.get("problem_type", "")
            context.metadata["complexity_level"] = decomposition.get("complexity_level", "")
            
            response = self.create_response(
                status="success",
                data=decomposition,
                message=f"Successfully decomposed into {len(context.sub_problems)} sub-problems"
            )
            context.add_log(response)
            
            self.log(f"Identified {len(context.sub_problems)} sub-problems")
            return response
            
        except Exception as e:
            self.log(f"Error during decomposition: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Failed to decompose question: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _decompose_question(self, question: str) -> Dict[str, Any]:
        """Use LLM to decompose the research question"""
        
        system_prompt = """You are an expert scientific advisor specializing in life sciences research methodology. 
Your task is to decompose complex biological research questions into structured, actionable sub-problems.

Apply the following scientific reasoning framework:
1. IDENTIFY the core biological phenomenon or question
2. DETERMINE the relevant biological scales (molecular, cellular, tissue, organism, population)
3. RECOGNIZE key entities (genes, proteins, pathways, cells, organisms)
4. MAP relationships and interactions between entities
5. IDENTIFY knowledge gaps and research opportunities
6. PRIORITIZE sub-problems by importance and feasibility

You must respond in valid JSON format with the following structure:
{
    "problem_type": "mechanistic|descriptive|predictive|therapeutic|methodological",
    "complexity_level": "low|medium|high|very_high",
    "research_domains": ["list of relevant domains like genomics, proteomics, cell biology, etc."],
    "key_concepts": [
        {
            "concept": "concept name",
            "definition": "brief definition",
            "importance": "why this is important to the question"
        }
    ],
    "sub_problems": [
        {
            "id": 1,
            "title": "sub-problem title",
            "description": "detailed description",
            "priority": "high|medium|low",
            "research_approach": "suggested approach",
            "key_terms": ["search terms for literature"]
        }
    ],
    "relationships": [
        {
            "from": "concept or sub-problem",
            "to": "concept or sub-problem",
            "relationship_type": "causes|inhibits|regulates|associated_with|etc."
        }
    ],
    "summary": "brief summary of the decomposition"
}"""

        user_prompt = f"""Please decompose the following life science research question:

RESEARCH QUESTION:
{question}

Provide a comprehensive decomposition that will guide systematic literature research and hypothesis generation."""

        return self.call_llm_json(system_prompt, user_prompt, temperature=0.5)
