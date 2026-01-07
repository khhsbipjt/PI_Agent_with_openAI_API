"""
Original Hypothesis Evaluator - Evaluates the user's original hypothesis against all evidence
"""
from typing import Dict, Any, List
from agents.base import BaseAgent, AgentResponse, AgentContext


class OriginalHypothesisEvaluator(BaseAgent):
    """
    Agent responsible for evaluating the USER'S ORIGINAL hypothesis
    against all collected evidence, providing a clear verdict with 
    detailed breakdown of supporting and contradicting evidence.
    """
    
    def __init__(self):
        super().__init__(
            name="Original Hypothesis Evaluator",
            description="Evaluates the user's original hypothesis against all collected evidence"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Evaluate the user's original hypothesis against all evidence.
        """
        self.log("Evaluating original hypothesis against all evidence...")
        
        try:
            # Evaluate original hypothesis
            evaluation = self._evaluate_original_hypothesis(context)
            
            # Store in metadata
            context.metadata["original_hypothesis_evaluation"] = evaluation
            
            response = self.create_response(
                status="success",
                data=evaluation,
                message=f"Original hypothesis evaluation complete: {evaluation.get('verdict', 'N/A')}"
            )
            context.add_log(response)
            
            self.log(f"Evaluation complete: {evaluation.get('verdict', 'N/A')} ({evaluation.get('possibility_score', 0)}% possibility)")
            return response
            
        except Exception as e:
            self.log(f"Error during evaluation: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Evaluation failed: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _evaluate_original_hypothesis(self, context: AgentContext) -> Dict[str, Any]:
        """Evaluate the original hypothesis against all collected evidence"""
        
        system_prompt = """You are an expert scientific evaluator. Your task is to provide a DEFINITIVE 
evaluation of whether the USER'S ORIGINAL HYPOTHESIS/QUESTION is supported by scientific evidence.

CRITICAL: You must evaluate the EXACT hypothesis the user submitted, NOT the generated sub-hypotheses.

SCORING RULES - USE INTUITIVE POSSIBILITY SCORES:
- possibility_score: 0-100% where 0% = IMPOSSIBLE, 100% = HIGHLY LIKELY
  - 0-20%: Impossible or strongly contradicted by evidence
  - 20-40%: Unlikely, significant evidence against it
  - 40-60%: Uncertain, mixed or insufficient evidence
  - 60-80%: Likely, good supporting evidence
  - 80-100%: Highly likely, strong supporting evidence

For EACH sub-problem, also give a possibility_score (0-100%):
- If a sub-problem finding SUPPORTS the hypothesis → HIGH score (60-100%)
- If a sub-problem finding CONTRADICTS the hypothesis → LOW score (0-40%)
- If a sub-problem finding is NEUTRAL → MID score (40-60%)

Be HONEST and CRITICAL. If the hypothesis is impossible, give it a very LOW possibility_score (0-20%).

Respond in JSON format:
{
    "original_hypothesis": "restate the user's original hypothesis/question",
    "verdict": "HIGHLY_LIKELY|LIKELY|UNCERTAIN|UNLIKELY|IMPOSSIBLE",
    "possibility_score": 0-100,
    "verdict_summary": "One clear sentence: Is this hypothesis likely TRUE or FALSE?",
    
    "evidence_breakdown": {
        "sub_problem_analysis": [
            {
                "sub_problem": "the sub-problem analyzed",
                "finding": "what was found",
                "relevance_to_original": "SUPPORTS|CONTRADICTS|NEUTRAL",
                "possibility_score": 0-100,
                "explanation": "how this relates to the original hypothesis"
            }
        ],
        "supporting_evidence": [
            {
                "source": "where this evidence comes from",
                "evidence": "the specific evidence",
                "strength": "strong|moderate|weak",
                "explanation": "why this supports the hypothesis"
            }
        ],
        "contradicting_evidence": [
            {
                "source": "where this evidence comes from",
                "evidence": "the specific evidence",
                "strength": "strong|moderate|weak",
                "explanation": "why this contradicts the hypothesis"
            }
        ],
        "neutral_findings": [
            {
                "finding": "the finding",
                "explanation": "why this is neutral/irrelevant"
            }
        ]
    },
    
    "scientific_consensus": {
        "alignment": "ALIGNED|PARTIALLY_ALIGNED|CONTRADICTS|NO_CONSENSUS",
        "explanation": "how the hypothesis aligns with current scientific consensus",
        "key_papers": ["relevant papers that support/contradict"]
    },
    
    "logical_analysis": {
        "is_falsifiable": true/false,
        "is_testable": true/false,
        "logical_flaws": ["any logical issues with the hypothesis"],
        "assumptions_required": ["assumptions the hypothesis requires"]
    },
    
    "detailed_explanation": "2-3 paragraphs explaining WHY this verdict was reached, citing specific evidence",
    
    "if_hypothesis_is_unlikely": {
        "why_it_fails": "clear explanation of why the hypothesis has low possibility",
        "key_contradictions": ["main pieces of evidence that contradict it"],
        "what_evidence_shows_instead": "what the evidence actually suggests"
    },
    
    "recommendation": "specific advice for the user based on this evaluation",
    
    "possibility_factors": {
        "evidence_support": {"score": 0-25, "explanation": "how much evidence supports the hypothesis"},
        "evidence_quality": {"score": 0-25, "explanation": "quality of the evidence"},
        "scientific_feasibility": {"score": 0-25, "explanation": "is it scientifically possible"},
        "consensus_alignment": {"score": 0-25, "explanation": "alignment with scientific consensus"}
    }
}

CRITICAL SCORING GUIDELINES:
- If published papers DIRECTLY support the hypothesis with experimental evidence → 80-100%
- If the hypothesis describes a well-established scientific fact → 85-100%
- If there are multiple peer-reviewed papers confirming the mechanism → 75-95%
- If evidence is mixed but leans positive → 60-75%
- If evidence is truly uncertain/insufficient → 40-60%
- If evidence contradicts but with some support → 25-40%
- If evidence strongly contradicts → 0-25%

DO NOT default to "uncertain" - make a definitive judgment based on the evidence provided."""

        # Prepare comprehensive evidence summary
        literature_findings = context.literature_findings or []
        sub_problems = context.sub_problems or []
        kg = context.knowledge_graph or {}
        hypotheses = context.hypotheses or []
        validations = context.validation_results or []
        synthesis = context.metadata.get("literature_synthesis", {}) or {}
        
        # Format sub-problems with their findings
        sub_problem_text = ""
        for i, sp in enumerate(sub_problems[:10], 1):
            if isinstance(sp, dict):
                sp_title = sp.get("title", f"Sub-problem {i}")
                sp_desc = sp.get("description", "")
            else:
                sp_title = str(sp)
                sp_desc = ""
            sub_problem_text += f"\n{i}. {sp_title}\n   {sp_desc}\n"
        
        # Format literature findings with ACTUAL PAPER DATA
        lit_text = ""
        total_papers = 0
        for finding in literature_findings[:10]:
            if not finding:
                continue
            sub_prob = finding.get("sub_problem", "Unknown topic")
            lit_text += f"\n--- Research on: {sub_prob} ---\n"
            
            # Include actual PubMed articles
            pubmed_articles = finding.get("pubmed_articles", [])
            if pubmed_articles:
                lit_text += f"  PubMed papers found: {len(pubmed_articles)}\n"
                for article in pubmed_articles[:5]:
                    if isinstance(article, dict):
                        title = article.get("title", "")
                        abstract = article.get("abstract", "")[:300]
                        year = article.get("year", "")
                        journal = article.get("journal", "")
                        lit_text += f"  • [{year}] {title}\n"
                        if abstract:
                            lit_text += f"    Abstract: {abstract}...\n"
                        total_papers += 1
            
            # Include Semantic Scholar articles
            semantic_articles = finding.get("semantic_scholar_articles", [])
            if semantic_articles:
                lit_text += f"  Semantic Scholar papers found: {len(semantic_articles)}\n"
                for article in semantic_articles[:5]:
                    if isinstance(article, dict):
                        title = article.get("title", "")
                        abstract = article.get("abstract", "")[:300]
                        year = article.get("year", "")
                        citations = article.get("citations", 0)
                        lit_text += f"  • [{year}] {title} (cited {citations} times)\n"
                        if abstract:
                            lit_text += f"    Abstract: {abstract}...\n"
                        total_papers += 1
        
        # Format key themes
        themes_text = ""
        for theme in (synthesis.get("key_themes", []) or [])[:5]:
            if isinstance(theme, dict):
                themes_text += f"\n- {theme.get('theme', '')}: {theme.get('description', '')}"
        
        # Format validation results
        validation_text = ""
        for val in (validations or [])[:5]:
            if isinstance(val, dict):
                hyp = val.get("hypothesis", "")[:100]
                status = val.get("validation_status", "")
                support = val.get("evidence_support", "")
                validation_text += f"\n- Hypothesis: {hyp}\n  Status: {status}\n  Evidence: {support}\n"
        
        # Format conflicts/gaps
        gaps_text = ""
        for gap in (synthesis.get("research_gaps", []) or [])[:5]:
            if isinstance(gap, dict):
                gaps_text += f"\n- {gap.get('gap', '')}"
            else:
                gaps_text += f"\n- {gap}"
        
        user_prompt = f"""Evaluate the following hypothesis against ALL collected evidence:

=== USER'S ORIGINAL HYPOTHESIS/QUESTION ===
{context.original_query}

=== TOTAL SCIENTIFIC PAPERS FOUND: {total_papers} ===

=== SUB-PROBLEMS IDENTIFIED ===
{sub_problem_text if sub_problem_text else "No sub-problems identified"}

=== LITERATURE FINDINGS (ACTUAL PAPERS) ===
{lit_text if lit_text else "No literature findings"}

=== KEY THEMES FROM LITERATURE ===
{themes_text if themes_text else "No themes identified"}

=== HYPOTHESIS VALIDATION RESULTS ===
{validation_text if validation_text else "No validation results"}

=== RESEARCH GAPS IDENTIFIED ===
{gaps_text if gaps_text else "No gaps identified"}

=== KNOWLEDGE GRAPH ===
- Total entities: {kg.get('statistics', {}).get('total_nodes', 0)}
- Total relationships: {kg.get('statistics', {}).get('total_edges', 0)}

=== CONFLICTING FINDINGS ===
{synthesis.get('conflicting_findings', 'None identified')}

IMPORTANT: If the papers found SUPPORT the hypothesis with experimental evidence, give a HIGH possibility_score (70-100%).
If the hypothesis describes an established scientific fact confirmed by multiple papers, score it 85-100%.
DO NOT default to "uncertain" unless evidence is truly mixed.

Now provide a thorough evaluation of whether the USER'S ORIGINAL HYPOTHESIS is supported by this evidence."""

        try:
            return self.call_llm_json(system_prompt, user_prompt, temperature=0.3)
        except Exception as e:
            self.log(f"Error in evaluation: {str(e)}", "warning")
            return {
                "original_hypothesis": context.original_query,
                "verdict": "UNCERTAIN",
                "possibility_score": 50,
                "verdict_summary": "Evaluation could not be completed.",
                "detailed_explanation": f"Error during evaluation: {str(e)}",
                "recommendation": "Please try again."
            }
