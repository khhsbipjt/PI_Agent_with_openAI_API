"""
Orchestrator Agent (PI Agent) - Coordinates the multi-agent research workflow
"""
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime
import traceback
from agents.base import BaseAgent, AgentResponse, AgentContext
from agents.problem_decomposer import ProblemDecomposerAgent
from agents.literature_researcher import LiteratureResearcherAgent
from agents.knowledge_graph_builder import KnowledgeGraphBuilderAgent
from agents.hypothesis_generator import HypothesisGeneratorAgent
from agents.validation_agent import ValidationAgent
from agents.original_hypothesis_evaluator import OriginalHypothesisEvaluator


class OrchestratorAgent(BaseAgent):
    """
    Principal Investigator (PI) Agent that orchestrates the multi-agent
    research workflow, coordinating between specialized agents.
    """
    
    def __init__(self):
        super().__init__(
            name="Orchestrator (PI Agent)",
            description="Coordinates the multi-agent research workflow"
        )
        
        # Initialize specialized agents
        self.problem_decomposer = ProblemDecomposerAgent()
        self.literature_researcher = LiteratureResearcherAgent()
        self.knowledge_graph_builder = KnowledgeGraphBuilderAgent()
        self.hypothesis_generator = HypothesisGeneratorAgent()
        self.validation_agent = ValidationAgent()
        self.original_hypothesis_evaluator = OriginalHypothesisEvaluator()
        
        # Workflow stages
        self.stages = [
            ("Problem Decomposition", self.problem_decomposer),
            ("Literature Research", self.literature_researcher),
            ("Knowledge Graph Construction", self.knowledge_graph_builder),
            ("Hypothesis Generation", self.hypothesis_generator),
            ("Hypothesis Validation", self.validation_agent),
            ("Original Hypothesis Evaluation", self.original_hypothesis_evaluator)
        ]
        
        # Progress callback
        self.progress_callback: Optional[Callable[[str, int, str], None]] = None
    
    def set_progress_callback(self, callback: Callable[[str, int, str], None]):
        """Set callback for progress updates: callback(stage_name, progress_percent, message)"""
        self.progress_callback = callback
    
    def _report_progress(self, stage: str, percent: int, message: str):
        """Report progress to callback if set"""
        if self.progress_callback:
            self.progress_callback(stage, percent, message)
        self.log(f"[{percent}%] {stage}: {message}")
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Execute the complete research workflow.
        """
        self.log(f"Starting research workflow for: {context.original_query[:100]}...")
        context.metadata["start_time"] = datetime.now().isoformat()
        
        results = {
            "stages_completed": [],
            "stages_failed": [],
            "total_stages": len(self.stages)
        }
        
        try:
            for i, (stage_name, agent) in enumerate(self.stages):
                progress_percent = int((i / len(self.stages)) * 100)
                self._report_progress(stage_name, progress_percent, f"Starting {stage_name}...")
                
                try:
                    # Execute agent
                    response = agent.execute(context)
                    
                    if response.status == "success":
                        results["stages_completed"].append({
                            "stage": stage_name,
                            "agent": agent.name,
                            "message": response.message
                        })
                        self._report_progress(stage_name, progress_percent + 10, 
                                            f"Completed: {response.message}")
                    else:
                        results["stages_failed"].append({
                            "stage": stage_name,
                            "agent": agent.name,
                            "error": response.message
                        })
                        self._report_progress(stage_name, progress_percent, 
                                            f"Warning: {response.message}")
                        # Continue with workflow even if a stage partially fails
                        
                except Exception as e:
                    error_msg = f"Error in {stage_name}: {str(e)}"
                    self.log(error_msg, "error")
                    results["stages_failed"].append({
                        "stage": stage_name,
                        "agent": agent.name,
                        "error": error_msg,
                        "traceback": traceback.format_exc()
                    })
                    # Continue with remaining stages
            
            # Generate final summary
            self._report_progress("Finalization", 95, "Generating final summary...")
            final_summary = self._generate_final_summary(context)
            context.metadata["final_summary"] = final_summary
            context.metadata["end_time"] = datetime.now().isoformat()
            
            # Determine overall status
            if len(results["stages_failed"]) == 0:
                status = "success"
                message = "Research workflow completed successfully"
            elif len(results["stages_completed"]) > 0:
                status = "partial"
                message = f"Completed {len(results['stages_completed'])}/{len(self.stages)} stages"
            else:
                status = "error"
                message = "Research workflow failed"
            
            self._report_progress("Complete", 100, message)
            
            response = self.create_response(
                status=status,
                data={
                    "results": results,
                    "final_summary": final_summary,
                    "context": context.to_dict()
                },
                message=message
            )
            context.add_log(response)
            
            return response
            
        except Exception as e:
            self.log(f"Critical error in workflow: {str(e)}", "error")
            return self.create_response(
                status="error",
                data={"error": str(e), "traceback": traceback.format_exc()},
                message=f"Critical workflow error: {str(e)}"
            )
    
    def _generate_final_summary(self, context: AgentContext) -> Dict[str, Any]:
        """Generate a comprehensive final summary using LLM"""
        
        system_prompt = """You are an expert scientific writer creating an executive summary 
of a comprehensive research analysis. Your MOST IMPORTANT task is to provide a CLEAR VERDICT 
on whether the user's original hypothesis/research question is supported by evidence.

CRITICAL: You MUST provide a definitive "hypothesis_verdict" that directly answers whether 
the user's original hypothesis/question is likely to be TRUE, FALSE, or PARTIALLY SUPPORTED.

Respond in JSON format:
{
    "hypothesis_verdict": {
        "verdict": "SUPPORTED|PARTIALLY_SUPPORTED|NOT_SUPPORTED|INCONCLUSIVE",
        "confidence_percentage": 0-100,
        "verdict_summary": "One clear sentence answering: Is the user's hypothesis possible/true?",
        "detailed_explanation": "2-3 paragraphs explaining WHY this verdict was reached, citing specific evidence",
        "supporting_evidence": ["List of evidence supporting the hypothesis"],
        "contradicting_evidence": ["List of evidence against the hypothesis"],
        "key_caveats": ["Important limitations or conditions that affect this verdict"],
        "recommendation": "What the user should do based on this verdict"
    },
    "executive_summary": "2-3 paragraph executive summary",
    "key_findings": [
        {
            "finding": "key finding",
            "significance": "why it matters",
            "evidence_strength": "strong|moderate|preliminary"
        }
    ],
    "top_hypotheses": [
        {
            "hypothesis": "hypothesis statement",
            "validation_status": "status",
            "recommended_priority": "high|medium|low"
        }
    ],
    "knowledge_gaps": ["identified gaps in current knowledge"],
    "recommended_next_steps": [
        {
            "step": "recommended action",
            "rationale": "why this is recommended",
            "timeline": "suggested timeline"
        }
    ],
    "limitations": ["limitations of this analysis"],
    "conclusions": "final conclusions paragraph"
}

VERDICT GUIDELINES:
- SUPPORTED (70-100% confidence): Strong evidence supports the hypothesis
- PARTIALLY_SUPPORTED (40-69% confidence): Mixed evidence, some support exists
- NOT_SUPPORTED (0-39% confidence): Evidence contradicts or doesn't support the hypothesis
- INCONCLUSIVE: Insufficient evidence to make a determination"""

        # Prepare context summary with safe access
        synthesis = context.metadata.get("literature_synthesis", {}) or {}
        validation_summary = context.metadata.get("validation_summary", "") or ""
        
        # Safe access to literature findings
        literature_findings = context.literature_findings or []
        total_sources = sum(
            len(f.get('pubmed_articles', []) if f else []) + 
            len(f.get('semantic_scholar_articles', []) if f else [])
            for f in literature_findings
        )
        
        # Safe access to knowledge graph
        kg = context.knowledge_graph or {}
        kg_stats = kg.get('statistics', {}) or {}
        
        # Safe access to hypotheses
        hypotheses = context.hypotheses or []
        validation_results = context.validation_results or []
        
        user_prompt = f"""Create an executive summary for the following research analysis:

RESEARCH QUESTION:
{context.original_query}

SUB-PROBLEMS ANALYZED:
{len(context.sub_problems or [])} sub-problems identified and researched

LITERATURE FINDINGS:
- Total sources reviewed: {total_sources}
- Key themes: {[t.get('theme', '') for t in (synthesis.get('key_themes', []) or [])]}

KNOWLEDGE GRAPH:
- Entities identified: {kg_stats.get('total_nodes', 0)}
- Relationships mapped: {kg_stats.get('total_edges', 0)}

HYPOTHESES GENERATED:
{len(hypotheses)} hypotheses generated

TOP HYPOTHESES:
{self._format_top_hypotheses(hypotheses, validation_results)}

VALIDATION SUMMARY:
{validation_summary}

Create a comprehensive executive summary of this research analysis."""

        try:
            # Get the original hypothesis evaluation if available
            orig_eval = context.metadata.get("original_hypothesis_evaluation", {}) or {}
            
            # Use the evaluation from the dedicated evaluator
            result = self.call_llm_json(system_prompt, user_prompt, temperature=0.5)
            
            # Override hypothesis_verdict with the detailed evaluation if available
            if orig_eval and orig_eval.get("verdict"):
                result["hypothesis_verdict"] = {
                    "verdict": orig_eval.get("verdict", "INCONCLUSIVE"),
                    "possibility_score": orig_eval.get("possibility_score", 50),
                    "verdict_summary": orig_eval.get("verdict_summary", ""),
                    "detailed_explanation": orig_eval.get("detailed_explanation", ""),
                    "supporting_evidence": [
                        e.get("evidence", "") for e in 
                        (orig_eval.get("evidence_breakdown", {}).get("supporting_evidence", []) or [])
                    ],
                    "contradicting_evidence": [
                        e.get("evidence", "") for e in 
                        (orig_eval.get("evidence_breakdown", {}).get("contradicting_evidence", []) or [])
                    ],
                    "key_caveats": orig_eval.get("logical_analysis", {}).get("assumptions_required", []),
                    "recommendation": orig_eval.get("recommendation", ""),
                    "evidence_breakdown": orig_eval.get("evidence_breakdown", {}),
                    "if_hypothesis_is_unlikely": orig_eval.get("if_hypothesis_is_unlikely", {}),
                    "scientific_consensus": orig_eval.get("scientific_consensus", {}),
                    "possibility_factors": orig_eval.get("possibility_factors", {})
                }
            
            return result
        except Exception as e:
            self.log(f"Error generating summary: {str(e)}", "warning")
            return {
                "executive_summary": "Summary generation encountered an error.",
                "key_findings": [],
                "top_hypotheses": [],
                "knowledge_gaps": [],
                "recommended_next_steps": [],
                "limitations": [],
                "conclusions": ""
            }
    
    def _format_top_hypotheses(self, hypotheses: List[Dict], 
                               validations: List[Dict]) -> str:
        """Format top hypotheses with validation results"""
        formatted = []
        
        # Safe handling of None inputs
        if not hypotheses:
            return "No hypotheses generated."
        if not validations:
            validations = []
        
        # Create validation lookup - handle both dict and non-dict validations
        validation_map = {}
        for v in (validations or []):
            if isinstance(v, dict) and v.get("hypothesis_id"):
                validation_map[v.get("hypothesis_id")] = v
        
        for i, h in enumerate(hypotheses[:5], 1):  # Top 5
            if not h:
                continue
            
            # Handle both dict and string hypotheses
            if isinstance(h, dict):
                h_id = h.get("id", i)
                h_title = h.get('title', 'Untitled')
                h_statement = h.get('statement', '')
            else:
                h_id = i
                h_title = str(h)[:50]
                h_statement = str(h)
            
            validation = validation_map.get(h_id, {}) or {}
            v_score = validation.get('overall_score', 'N/A') if isinstance(validation, dict) else 'N/A'
            v_assessment = validation.get('overall_assessment', 'N/A') if isinstance(validation, dict) else 'N/A'
            
            formatted.append(f"""
Hypothesis {h_id}: {h_title}
- Statement: {h_statement}
- Validation Score: {v_score}/10
- Assessment: {v_assessment}
""")
        
        return "\n".join(formatted) if formatted else "No hypotheses to display."


def run_research(query: str, progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
    """
    Main entry point to run the complete research workflow.
    
    Args:
        query: The research question to investigate
        progress_callback: Optional callback for progress updates
        
    Returns:
        Complete research results as a dictionary
    """
    # Create context
    context = AgentContext(original_query=query)
    
    # Create and configure orchestrator
    orchestrator = OrchestratorAgent()
    if progress_callback:
        orchestrator.set_progress_callback(progress_callback)
    
    # Execute workflow
    response = orchestrator.execute(context)
    
    return response.data
