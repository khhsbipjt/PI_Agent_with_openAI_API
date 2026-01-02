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
        
        # Workflow stages
        self.stages = [
            ("Problem Decomposition", self.problem_decomposer),
            ("Literature Research", self.literature_researcher),
            ("Knowledge Graph Construction", self.knowledge_graph_builder),
            ("Hypothesis Generation", self.hypothesis_generator),
            ("Hypothesis Validation", self.validation_agent)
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
of a comprehensive research analysis. Create a clear, well-structured summary that would be 
suitable for a scientific report.

Respond in JSON format:
{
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
}"""

        # Prepare context summary
        synthesis = context.metadata.get("literature_synthesis", {})
        validation_summary = context.metadata.get("validation_summary", "")
        
        user_prompt = f"""Create an executive summary for the following research analysis:

RESEARCH QUESTION:
{context.original_query}

SUB-PROBLEMS ANALYZED:
{len(context.sub_problems)} sub-problems identified and researched

LITERATURE FINDINGS:
- Total sources reviewed: {sum(len(f.get('pubmed_articles', [])) + len(f.get('semantic_scholar_articles', [])) for f in context.literature_findings)}
- Key themes: {[t.get('theme', '') for t in synthesis.get('key_themes', [])]}

KNOWLEDGE GRAPH:
- Entities identified: {context.knowledge_graph.get('statistics', {}).get('total_nodes', 0)}
- Relationships mapped: {context.knowledge_graph.get('statistics', {}).get('total_edges', 0)}

HYPOTHESES GENERATED:
{len(context.hypotheses)} hypotheses generated

TOP HYPOTHESES:
{self._format_top_hypotheses(context.hypotheses, context.validation_results)}

VALIDATION SUMMARY:
{validation_summary}

Create a comprehensive executive summary of this research analysis."""

        try:
            return self.call_llm_json(system_prompt, user_prompt, temperature=0.5)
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
        
        # Create validation lookup
        validation_map = {v.get("hypothesis_id"): v for v in validations}
        
        for h in hypotheses[:5]:  # Top 5
            h_id = h.get("id")
            validation = validation_map.get(h_id, {})
            
            formatted.append(f"""
Hypothesis {h_id}: {h.get('title', 'Untitled')}
- Statement: {h.get('statement', '')}
- Validation Score: {validation.get('overall_score', 'N/A')}/10
- Assessment: {validation.get('overall_assessment', 'N/A')}
""")
        
        return "\n".join(formatted)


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
