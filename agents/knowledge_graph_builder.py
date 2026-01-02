"""
Knowledge Graph Builder Agent - Constructs knowledge graphs from research findings
"""
from typing import Dict, Any, List, Tuple
from agents.base import BaseAgent, AgentResponse, AgentContext


class KnowledgeGraphBuilderAgent(BaseAgent):
    """
    Agent responsible for constructing knowledge graphs that represent
    relationships between biological entities, concepts, and findings.
    """
    
    def __init__(self):
        super().__init__(
            name="Knowledge Graph Builder",
            description="Constructs knowledge graphs from research findings"
        )
    
    def execute(self, context: AgentContext, **kwargs) -> AgentResponse:
        """
        Build a knowledge graph from literature findings and concepts.
        """
        self.log("Building knowledge graph from research findings...")
        
        try:
            # Extract entities and relationships using LLM
            extraction = self._extract_entities_and_relations(context)
            
            # Build graph structure
            graph = self._build_graph(extraction)
            
            # Analyze graph for insights
            analysis = self._analyze_graph(graph)
            
            # Update context
            context.knowledge_graph = {
                "nodes": graph["nodes"],
                "edges": graph["edges"],
                "analysis": analysis,
                "entity_types": extraction.get("entity_types", {}),
                "statistics": {
                    "total_nodes": len(graph["nodes"]),
                    "total_edges": len(graph["edges"]),
                    "entity_types": list(set(n.get("type", "unknown") for n in graph["nodes"]))
                }
            }
            
            response = self.create_response(
                status="success",
                data=context.knowledge_graph,
                message=f"Built knowledge graph with {len(graph['nodes'])} nodes and {len(graph['edges'])} edges"
            )
            context.add_log(response)
            
            self.log(f"Knowledge graph complete: {len(graph['nodes'])} nodes, {len(graph['edges'])} edges")
            return response
            
        except Exception as e:
            self.log(f"Error building knowledge graph: {str(e)}", "error")
            response = self.create_response(
                status="error",
                data={},
                message=f"Failed to build knowledge graph: {str(e)}"
            )
            context.add_log(response)
            return response
    
    def _extract_entities_and_relations(self, context: AgentContext) -> Dict[str, Any]:
        """Use LLM to extract entities and relationships from findings"""
        
        # Prepare context for extraction
        findings_text = self._prepare_findings_text(context)
        
        system_prompt = """You are an expert in biomedical natural language processing and knowledge graph construction.
Your task is to extract biological entities and their relationships from research findings.

ENTITY TYPES to identify:
- GENE: Gene names and symbols
- PROTEIN: Protein names
- DISEASE: Disease names and conditions
- PATHWAY: Biological pathways
- DRUG: Drug and compound names
- CELL_TYPE: Cell types and cell lines
- TISSUE: Tissues and organs
- ORGANISM: Species and model organisms
- PROCESS: Biological processes
- PHENOTYPE: Observable characteristics
- MOLECULE: Small molecules, metabolites
- METHOD: Experimental methods
- CONCEPT: Abstract scientific concepts

RELATIONSHIP TYPES to identify:
- REGULATES: Entity A regulates Entity B
- INHIBITS: Entity A inhibits Entity B
- ACTIVATES: Entity A activates Entity B
- CAUSES: Entity A causes Entity B
- ASSOCIATED_WITH: Entity A is associated with Entity B
- PART_OF: Entity A is part of Entity B
- INTERACTS_WITH: Entity A interacts with Entity B
- EXPRESSED_IN: Entity A is expressed in Entity B
- TREATS: Drug/treatment treats disease
- TARGETS: Drug targets protein/gene
- INVOLVED_IN: Entity is involved in process/pathway
- PRODUCES: Entity A produces Entity B

Respond in JSON format:
{
    "entities": [
        {
            "id": "unique_id",
            "name": "entity name",
            "type": "ENTITY_TYPE",
            "aliases": ["alternative names"],
            "description": "brief description",
            "importance": "high|medium|low"
        }
    ],
    "relationships": [
        {
            "source_id": "entity_id",
            "target_id": "entity_id",
            "relationship_type": "RELATIONSHIP_TYPE",
            "description": "description of the relationship",
            "evidence": "supporting evidence",
            "confidence": "high|medium|low"
        }
    ],
    "entity_types": {
        "GENE": ["list of gene names"],
        "PROTEIN": ["list of proteins"],
        ...
    }
}"""

        user_prompt = f"""Extract all biological entities and their relationships from the following research context:

RESEARCH QUESTION:
{context.original_query}

KEY CONCEPTS:
{context.metadata.get('key_concepts', [])}

SUB-PROBLEMS:
{[sp.get('title', sp) if isinstance(sp, dict) else sp for sp in context.sub_problems]}

LITERATURE SYNTHESIS:
{context.metadata.get('literature_synthesis', {}).get('executive_summary', '')}

KEY THEMES:
{context.metadata.get('literature_synthesis', {}).get('key_themes', [])}

Extract comprehensive entities and relationships to build a knowledge graph."""

        return self.call_llm_json(system_prompt, user_prompt, temperature=0.3)
    
    def _prepare_findings_text(self, context: AgentContext) -> str:
        """Prepare findings text for entity extraction"""
        text_parts = []
        
        # Add key concepts
        for concept in context.metadata.get('key_concepts', []):
            if isinstance(concept, dict):
                text_parts.append(f"{concept.get('concept', '')}: {concept.get('definition', '')}")
        
        # Add literature findings
        for finding in context.literature_findings:
            if isinstance(finding, dict):
                for article in finding.get('pubmed_articles', [])[:5]:
                    title = article.get('title', '')
                    abstract = article.get('abstract', '')[:300]
                    text_parts.append(f"{title}. {abstract}")
        
        return "\n".join(text_parts)
    
    def _build_graph(self, extraction: Dict[str, Any]) -> Dict[str, Any]:
        """Build graph structure from extracted entities and relationships"""
        
        nodes = []
        edges = []
        node_ids = set()
        
        # Process entities
        for entity in extraction.get("entities", []):
            entity_id = entity.get("id", "")
            if entity_id and entity_id not in node_ids:
                nodes.append({
                    "id": entity_id,
                    "label": entity.get("name", entity_id),
                    "type": entity.get("type", "CONCEPT"),
                    "description": entity.get("description", ""),
                    "importance": entity.get("importance", "medium"),
                    "aliases": entity.get("aliases", [])
                })
                node_ids.add(entity_id)
        
        # Process relationships
        for rel in extraction.get("relationships", []):
            source_id = rel.get("source_id", "")
            target_id = rel.get("target_id", "")
            
            if source_id in node_ids and target_id in node_ids:
                edges.append({
                    "source": source_id,
                    "target": target_id,
                    "relationship": rel.get("relationship_type", "RELATED_TO"),
                    "description": rel.get("description", ""),
                    "evidence": rel.get("evidence", ""),
                    "confidence": rel.get("confidence", "medium")
                })
        
        return {"nodes": nodes, "edges": edges}
    
    def _analyze_graph(self, graph: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the knowledge graph for insights"""
        
        nodes = graph["nodes"]
        edges = graph["edges"]
        
        if not nodes:
            return {"central_entities": [], "clusters": [], "insights": []}
        
        # Calculate node degrees
        node_degrees = {}
        for node in nodes:
            node_degrees[node["id"]] = {"in": 0, "out": 0}
        
        for edge in edges:
            source = edge["source"]
            target = edge["target"]
            if source in node_degrees:
                node_degrees[source]["out"] += 1
            if target in node_degrees:
                node_degrees[target]["in"] += 1
        
        # Find central entities (high degree)
        central_entities = []
        for node in nodes:
            total_degree = node_degrees[node["id"]]["in"] + node_degrees[node["id"]]["out"]
            if total_degree > 0:
                central_entities.append({
                    "id": node["id"],
                    "name": node["label"],
                    "type": node["type"],
                    "degree": total_degree,
                    "in_degree": node_degrees[node["id"]]["in"],
                    "out_degree": node_degrees[node["id"]]["out"]
                })
        
        central_entities.sort(key=lambda x: x["degree"], reverse=True)
        
        # Count entity types
        type_counts = {}
        for node in nodes:
            entity_type = node.get("type", "UNKNOWN")
            type_counts[entity_type] = type_counts.get(entity_type, 0) + 1
        
        # Count relationship types
        rel_counts = {}
        for edge in edges:
            rel_type = edge.get("relationship", "UNKNOWN")
            rel_counts[rel_type] = rel_counts.get(rel_type, 0) + 1
        
        return {
            "central_entities": central_entities[:10],
            "entity_type_distribution": type_counts,
            "relationship_type_distribution": rel_counts,
            "graph_density": len(edges) / (len(nodes) * (len(nodes) - 1)) if len(nodes) > 1 else 0,
            "insights": self._generate_graph_insights(central_entities, type_counts, rel_counts)
        }
    
    def _generate_graph_insights(self, central_entities: List[Dict], 
                                 type_counts: Dict, rel_counts: Dict) -> List[str]:
        """Generate textual insights from graph analysis"""
        insights = []
        
        if central_entities:
            top_entity = central_entities[0]
            insights.append(
                f"The most connected entity is '{top_entity['name']}' ({top_entity['type']}) "
                f"with {top_entity['degree']} connections."
            )
        
        if type_counts:
            most_common_type = max(type_counts.items(), key=lambda x: x[1])
            insights.append(
                f"The most common entity type is {most_common_type[0]} "
                f"with {most_common_type[1]} entities."
            )
        
        if rel_counts:
            most_common_rel = max(rel_counts.items(), key=lambda x: x[1])
            insights.append(
                f"The most common relationship type is {most_common_rel[0]} "
                f"with {most_common_rel[1]} occurrences."
            )
        
        return insights
