"""
Hypothesis Generator Agent - Generates scientific hypotheses based on research findings
"""
from typing import Dict, Any, List
from agents.base import BaseAgent, AgentResponse, AgentContext


class HypothesisGeneratorAgent(BaseAgent):
    """
    Agent responsible for generating novel scientific hypotheses
    based on literature findings, knowledge graphs, and identified gaps.
    """
    
    def __init__(self):
        super().__init__(
            name="Hypothesis Generator",
            description="Generates scientific hypotheses from research findings"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Generate scientific hypotheses based on accumulated research context.
        """
        self.log("Generating scientific hypotheses...")
        
        try:
            # Generate hypotheses using LLM
            hypotheses = self._generate_hypotheses(context)
            
            # Update context
            context.hypotheses = hypotheses.get("hypotheses", [])
            context.metadata["hypothesis_summary"] = hypotheses.get("summary", "")
            context.metadata["research_directions"] = hypotheses.get("research_directions", [])
            
            response = self.create_response(
                status="success",
                data=hypotheses,
                message=f"Generated {len(context.hypotheses)} scientific hypotheses"
            )
            context.add_log(response)
            
            self.log(f"Generated {len(context.hypotheses)} hypotheses")
            return response
            
        except Exception as e:
            self.log(f"Error generating hypotheses: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Failed to generate hypotheses: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _generate_hypotheses(self, context: AgentContext) -> Dict[str, Any]:
        """Use LLM to generate scientific hypotheses"""
        
        system_prompt = """You are an expert scientific researcher with deep expertise in hypothesis generation 
and experimental design. Your task is to generate novel, testable scientific hypotheses based on 
research findings and knowledge gaps.

Apply the following principles for hypothesis generation:
1. NOVELTY: Hypotheses should propose new ideas not directly stated in the literature
2. TESTABILITY: Hypotheses must be experimentally testable with available methods
3. FALSIFIABILITY: Hypotheses should be able to be proven false
4. MECHANISM: When possible, propose mechanistic explanations
5. SPECIFICITY: Hypotheses should be specific and measurable
6. RELEVANCE: Hypotheses should address the original research question
7. GROUNDING: Hypotheses should be grounded in existing evidence

For each hypothesis, use the format:
"If [condition/intervention], then [predicted outcome], because [mechanism/rationale]"

IMPORTANT: Calculate a CONFIDENCE SCORE (0-100%) for each hypothesis:
- Evidence strength (0-30 points): How much existing literature supports this hypothesis
- Logical consistency (0-25 points): How well the hypothesis fits established scientific principles
- Reproducibility potential (0-25 points): How likely experiments would yield consistent results
- Expert consensus alignment (0-20 points): How well this aligns with current scientific consensus

Provide a confidence_interpretation:
- 80-100%: HIGH CONFIDENCE - Strong evidence, highly producible
- 60-79%: MODERATE CONFIDENCE - Reasonable support, worth pursuing
- 40-59%: LOW CONFIDENCE - Limited evidence, speculative but interesting
- 0-39%: EXPLORATORY - Highly speculative, needs significant validation

Respond in JSON format:
{
    "hypotheses": [
        {
            "id": 1,
            "title": "brief title",
            "statement": "formal hypothesis statement",
            "type": "mechanistic|correlational|causal|predictive|descriptive",
            "confidence_score": 0-100,
            "confidence_breakdown": {
                "evidence_strength": 0-30,
                "logical_consistency": 0-25,
                "reproducibility_potential": 0-25,
                "expert_consensus_alignment": 0-20
            },
            "confidence_interpretation": "HIGH|MODERATE|LOW|EXPLORATORY",
            "producibility_assessment": "detailed explanation of how producible/actionable this hypothesis is",
            "novelty_score": 1-10,
            "testability_score": 1-10,
            "impact_score": 1-10,
            "rationale": "detailed scientific rationale",
            "supporting_evidence": ["evidence from literature"],
            "potential_experiments": [
                {
                    "experiment": "experiment description",
                    "method": "experimental method",
                    "expected_outcome": "what would confirm/refute the hypothesis",
                    "feasibility": "high|medium|low"
                }
            ],
            "knowledge_graph_connections": ["relevant entities from knowledge graph"],
            "limitations": ["potential limitations or caveats"],
            "alternative_hypotheses": ["alternative explanations to consider"]
        }
    ],
    "research_directions": [
        {
            "direction": "research direction title",
            "description": "detailed description",
            "potential_impact": "expected impact if pursued",
            "required_resources": ["resources needed"],
            "timeline": "estimated timeline"
        }
    ],
    "summary": "executive summary of generated hypotheses and their significance"
}"""

        # Prepare context for hypothesis generation
        synthesis = context.metadata.get("literature_synthesis", {})
        kg_analysis = context.knowledge_graph.get("analysis", {})
        
        user_prompt = f"""Based on the following research context, generate novel scientific hypotheses:

ORIGINAL RESEARCH QUESTION:
{context.original_query}

SUB-PROBLEMS IDENTIFIED:
{self._format_sub_problems(context.sub_problems)}

LITERATURE SYNTHESIS - KEY THEMES:
{synthesis.get('key_themes', [])}

RESEARCH GAPS IDENTIFIED:
{synthesis.get('research_gaps', [])}

KNOWLEDGE GRAPH - CENTRAL ENTITIES:
{kg_analysis.get('central_entities', [])}

KNOWLEDGE GRAPH - RELATIONSHIPS:
{self._summarize_relationships(context.knowledge_graph)}

CONFLICTING FINDINGS:
{synthesis.get('conflicting_findings', [])}

Generate 3-5 novel, testable hypotheses that address the research question and leverage the 
identified knowledge gaps. Prioritize hypotheses that could lead to significant scientific advances."""

        return self.call_llm_json(system_prompt, user_prompt, temperature=0.7)
    
    def _format_sub_problems(self, sub_problems: List) -> str:
        """Format sub-problems for prompt"""
        formatted = []
        for i, sp in enumerate(sub_problems, 1):
            if isinstance(sp, dict):
                formatted.append(f"{i}. {sp.get('title', 'Unknown')}: {sp.get('description', '')}")
            else:
                formatted.append(f"{i}. {sp}")
        return "\n".join(formatted)
    
    def _summarize_relationships(self, knowledge_graph: Dict) -> str:
        """Summarize key relationships from knowledge graph"""
        edges = knowledge_graph.get("edges", [])
        if not edges:
            return "No relationships extracted"
        
        summaries = []
        for edge in edges[:15]:  # Limit to top 15
            summaries.append(
                f"- {edge.get('source', '')} --[{edge.get('relationship', '')}]--> {edge.get('target', '')}"
            )
        return "\n".join(summaries)
