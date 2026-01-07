"""
Base Agent class and common utilities for the Life Science Research Agent System
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
import json
import openai
from config import config


@dataclass
class AgentResponse:
    """Standard response format from agents"""
    agent_name: str
    status: str  # 'success', 'error', 'partial'
    data: Dict[str, Any]
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "status": self.status,
            "data": self.data,
            "message": self.message,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class AgentContext:
    """Shared context passed between agents"""
    original_query: str
    sub_problems: List[str] = field(default_factory=list)
    literature_findings: List[Dict[str, Any]] = field(default_factory=list)
    knowledge_graph: Dict[str, Any] = field(default_factory=dict)
    hypotheses: List[Dict[str, Any]] = field(default_factory=list)
    validation_results: List[Dict[str, Any]] = field(default_factory=list)
    agent_logs: List[AgentResponse] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_log(self, response: AgentResponse):
        """Add agent response to logs"""
        self.agent_logs.append(response)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_query": self.original_query,
            "sub_problems": self.sub_problems,
            "literature_findings": self.literature_findings,
            "knowledge_graph": self.knowledge_graph,
            "hypotheses": self.hypotheses,
            "validation_results": self.validation_results,
            "agent_logs": [log.to_dict() for log in self.agent_logs],
            "metadata": self.metadata
        }


class BaseAgent(ABC):
    """Base class for all agents in the system"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.client = None
        
    def _ensure_client(self):
        """Ensure OpenAI client is initialized"""
        if self.client is None:
            self.client = openai.OpenAI(api_key=config.openai.api_key)
    
    def call_llm(self, system_prompt: str, user_prompt: str, 
                 response_format: Optional[Dict] = None,
                 temperature: Optional[float] = None,
                 max_retries: int = 3) -> str:
        """Make a call to the OpenAI API with retry logic"""
        self._ensure_client()
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        kwargs = {
            "model": config.openai.model,
            "messages": messages,
            "temperature": temperature or config.openai.temperature,
            "max_tokens": config.openai.max_tokens
        }
        
        if response_format:
            kwargs["response_format"] = response_format
        
        import time
        last_error = None
        
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(**kwargs)
                return response.choices[0].message.content
            except openai.RateLimitError as e:
                error_msg = str(e)
                if "insufficient_quota" in error_msg or "exceeded your current quota" in error_msg:
                    raise Exception(
                        "OpenAI API quota exceeded. Please check your billing details at "
                        "https://platform.openai.com/account/billing or use a different API key."
                    )
                # Rate limit - wait and retry
                wait_time = (2 ** attempt) * 5  # 5, 10, 20 seconds
                self.log(f"Rate limited, waiting {wait_time}s before retry {attempt + 1}/{max_retries}", "warning")
                time.sleep(wait_time)
                last_error = e
            except openai.AuthenticationError as e:
                raise Exception(
                    "Invalid OpenAI API key. Please check your API key and try again."
                )
            except openai.APIConnectionError as e:
                wait_time = (2 ** attempt) * 2
                self.log(f"Connection error, waiting {wait_time}s before retry {attempt + 1}/{max_retries}", "warning")
                time.sleep(wait_time)
                last_error = e
            except Exception as e:
                last_error = e
                break
        
        raise Exception(f"LLM call failed after {max_retries} attempts: {str(last_error)}")
    
    def call_llm_json(self, system_prompt: str, user_prompt: str,
                      temperature: Optional[float] = None) -> Dict[str, Any]:
        """Make a call to OpenAI API and parse JSON response"""
        response = self.call_llm(
            system_prompt, 
            user_prompt, 
            response_format={"type": "json_object"},
            temperature=temperature
        )
        try:
            return json.loads(response)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}")
    
    @abstractmethod
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """Execute the agent's main task"""
        pass
    
    def create_response(self, status: str, data: Dict[str, Any], 
                        message: str) -> AgentResponse:
        """Create a standard agent response"""
        return AgentResponse(
            agent_name=self.name,
            status=status,
            data=data,
            message=message
        )
    
    def log(self, message: str, level: str = "info"):
        """Log a message (can be extended for proper logging)"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{self.name}] [{level.upper()}] {message}")
