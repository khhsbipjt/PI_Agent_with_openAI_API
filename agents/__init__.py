"""
Life Science Research Agent System - Agent Module
"""
from agents.base import BaseAgent, AgentResponse, AgentContext
from agents.orchestrator import OrchestratorAgent
from agents.problem_decomposer import ProblemDecomposerAgent
from agents.literature_researcher import LiteratureResearcherAgent
from agents.knowledge_graph_builder import KnowledgeGraphBuilderAgent
from agents.hypothesis_generator import HypothesisGeneratorAgent
from agents.validation_agent import ValidationAgent
from agents.original_hypothesis_evaluator import OriginalHypothesisEvaluator

__all__ = [
    'BaseAgent',
    'AgentResponse',
    'AgentContext',
    'OrchestratorAgent',
    'ProblemDecomposerAgent',
    'LiteratureResearcherAgent',
    'KnowledgeGraphBuilderAgent',
    'HypothesisGeneratorAgent',
    'ValidationAgent',
    'OriginalHypothesisEvaluator'
]
