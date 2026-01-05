"""
Validation Agent - Validates and cross-references generated hypotheses
"""
from typing import Dict, Any, List
from agents.base import BaseAgent, AgentResponse, AgentContext


class ValidationAgent(BaseAgent):
    """
    Agent responsible for validating generated hypotheses by cross-referencing
    with existing literature and evaluating scientific rigor.
    """
    
    def __init__(self):
        super().__init__(
            name="Validation Agent",
            description="Validates hypotheses and cross-references with existing evidence"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Validate generated hypotheses against existing evidence.
        """
        self.log("Validating generated hypotheses...")
        
        try:
            # Validate each hypothesis
            validation_results = self._validate_hypotheses(context)
            
            # Update context
            context.validation_results = validation_results.get("validations", [])
            context.metadata["validation_summary"] = validation_results.get("summary", "")
            context.metadata["recommendations"] = validation_results.get("recommendations", [])
            
            # Calculate overall metrics with safe type checking
            valid_count = sum(1 for v in (context.validation_results or [])
                            if isinstance(v, dict) and v.get("overall_assessment") in ["strong", "moderate"])
            
            response = self.create_response(
                status="success",
                data=validation_results,
                message=f"Validated {len(context.validation_results)} hypotheses, {valid_count} show strong/moderate support"
            )
            context.add_log(response)
            
            self.log(f"Validation complete: {valid_count}/{len(context.validation_results)} hypotheses supported")
            return response
            
        except Exception as e:
            self.log(f"Error during validation: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Validation failed: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _validate_hypotheses(self, context: AgentContext) -> Dict[str, Any]:
        """Use LLM to validate hypotheses against evidence"""
        
        system_prompt = """You are an expert scientific reviewer with extensive experience in peer review 
and critical analysis of scientific hypotheses. Your task is to rigorously evaluate each hypothesis 
for scientific validity, feasibility, and evidence support.

For each hypothesis, evaluate:
1. LOGICAL CONSISTENCY: Is the hypothesis internally consistent?
2. EVIDENCE SUPPORT: Is there evidence supporting the hypothesis?
3. CONTRADICTIONS: Does any evidence contradict the hypothesis?
4. NOVELTY: Is this a genuinely novel hypothesis?
5. FEASIBILITY: Can this hypothesis be tested with current technology?
6. IMPACT: What would be the impact if the hypothesis is confirmed?
7. ALTERNATIVE EXPLANATIONS: Are there simpler alternative explanations?

Respond in JSON format:
{
    "validations": [
        {
            "hypothesis_id": 1,
            "hypothesis_title": "title",
            "evaluation": {
                "logical_consistency": {
                    "score": 1-10,
                    "assessment": "detailed assessment",
                    "issues": ["any logical issues"]
                },
                "evidence_support": {
                    "score": 1-10,
                    "supporting_evidence": ["evidence that supports"],
                    "contradicting_evidence": ["evidence that contradicts"],
                    "evidence_gaps": ["missing evidence"]
                },
                "novelty_assessment": {
                    "score": 1-10,
                    "similar_hypotheses": ["related existing hypotheses"],
                    "novel_aspects": ["what makes it novel"]
                },
                "feasibility_assessment": {
                    "score": 1-10,
                    "experimental_challenges": ["challenges to testing"],
                    "required_technologies": ["technologies needed"],
                    "estimated_timeline": "time to test"
                },
                "impact_assessment": {
                    "score": 1-10,
                    "potential_applications": ["applications if confirmed"],
                    "field_advancement": "how it advances the field"
                }
            },
            "overall_score": 1-10,
            "overall_assessment": "strong|moderate|weak|insufficient",
            "trust_score": 0-100,
            "trust_breakdown": {
                "evidence_quality": 0-30,
                "methodology_soundness": 0-25,
                "reproducibility_likelihood": 0-25,
                "peer_support": 0-20
            },
            "trust_interpretation": "HIGHLY TRUSTWORTHY|TRUSTWORTHY|USE WITH CAUTION|SPECULATIVE",
            "actionability": "immediately actionable|requires further validation|exploratory only",
            "strengths": ["key strengths"],
            "weaknesses": ["key weaknesses"],
            "recommendations": ["specific recommendations for improvement"],
            "priority_ranking": 1-5
        }
    ],
    "summary": "executive summary of validation results",
    "recommendations": [
        {
            "recommendation": "recommendation text",
            "rationale": "why this is recommended",
            "priority": "high|medium|low"
        }
    ],
    "research_priority_ranking": [
        {
            "rank": 1,
            "hypothesis_id": 1,
            "rationale": "why this should be prioritized"
        }
    ]
}"""

        # Prepare hypotheses for validation
        hypotheses_text = self._format_hypotheses(context.hypotheses)
        synthesis = context.metadata.get("literature_synthesis", {}) or {}
        
        # Safe access to knowledge graph
        kg = context.knowledge_graph if isinstance(context.knowledge_graph, dict) else {}
        kg_analysis = kg.get('analysis', {}) if isinstance(kg, dict) else {}
        central_entities = kg_analysis.get('central_entities', []) if isinstance(kg_analysis, dict) else []
        
        user_prompt = f"""Validate the following scientific hypotheses against the research context:

ORIGINAL RESEARCH QUESTION:
{context.original_query}

HYPOTHESES TO VALIDATE:
{hypotheses_text}

LITERATURE EVIDENCE:
Key Themes: {synthesis.get('key_themes', []) if isinstance(synthesis, dict) else []}
Research Gaps: {synthesis.get('research_gaps', []) if isinstance(synthesis, dict) else []}
Conflicting Findings: {synthesis.get('conflicting_findings', []) if isinstance(synthesis, dict) else []}

KNOWLEDGE GRAPH CONTEXT:
Central Entities: {central_entities}

Provide a rigorous scientific evaluation of each hypothesis."""

        return self.call_llm_json(system_prompt, user_prompt, temperature=0.3)
    
    def _format_hypotheses(self, hypotheses: List[Dict]) -> str:
        """Format hypotheses for validation prompt"""
        formatted = []
        for i, h in enumerate(hypotheses or [], 1):
            # Handle both dict and string hypotheses
            if isinstance(h, dict):
                h_id = h.get('id', i)
                h_title = h.get('title', 'Untitled')
                h_statement = h.get('statement', '')
                h_type = h.get('type', '')
                h_rationale = h.get('rationale', '')
                h_evidence = h.get('supporting_evidence', [])
                h_experiments = h.get('potential_experiments', [])
                exp_list = [e.get('experiment', '') if isinstance(e, dict) else str(e) for e in (h_experiments or [])]
            else:
                # String hypothesis
                h_id = i
                h_title = str(h)[:50]
                h_statement = str(h)
                h_type = 'general'
                h_rationale = ''
                h_evidence = []
                exp_list = []
            
            formatted.append(f"""
HYPOTHESIS {h_id}: {h_title}
Statement: {h_statement}
Type: {h_type}
Rationale: {h_rationale}
Supporting Evidence: {h_evidence}
Proposed Experiments: {exp_list}
""")
        return "\n---\n".join(formatted)
