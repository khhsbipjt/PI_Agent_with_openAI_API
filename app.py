"""
Flask Web Application for the Life Science Research Agent System
Provides a user-friendly web interface for non-programmers
"""
import os
import json
import threading
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, render_template, request, jsonify, send_file, Response
from flask_cors import CORS

from config import config, update_api_key
from agents.orchestrator import OrchestratorAgent, run_research
from agents.base import AgentContext
from utils.pdf_generator import PDFReportGenerator
from utils.knowledge_graph import generate_knowledge_graph_html


app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Store research sessions
research_sessions: Dict[str, Dict[str, Any]] = {}


def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    """Get research session by ID"""
    return research_sessions.get(session_id)


def create_session() -> str:
    """Create a new research session"""
    session_id = str(uuid.uuid4())
    research_sessions[session_id] = {
        "id": session_id,
        "status": "created",
        "progress": 0,
        "current_stage": "",
        "message": "Session created",
        "results": None,
        "report_path": None,
        "kg_html_path": None,
        "created_at": datetime.now().isoformat(),
        "logs": []
    }
    return session_id


def update_session_progress(session_id: str, stage: str, progress: int, message: str):
    """Update session progress"""
    if session_id in research_sessions:
        research_sessions[session_id].update({
            "current_stage": stage,
            "progress": progress,
            "message": message,
            "status": "running" if progress < 100 else "completed"
        })
        research_sessions[session_id]["logs"].append({
            "timestamp": datetime.now().isoformat(),
            "stage": stage,
            "progress": progress,
            "message": message
        })


def run_research_async(session_id: str, query: str, api_key: str):
    """Run research in background thread"""
    try:
        # Update API key
        update_api_key(api_key)
        
        # Update session status
        research_sessions[session_id]["status"] = "running"
        research_sessions[session_id]["query"] = query
        
        # Create progress callback
        def progress_callback(stage: str, progress: int, message: str):
            update_session_progress(session_id, stage, progress, message)
        
        # Run research
        results = run_research(query, progress_callback=progress_callback)
        
        # Generate PDF report
        pdf_generator = PDFReportGenerator(output_dir="reports")
        report_filename = f"report_{session_id[:8]}.pdf"
        report_path = pdf_generator.generate_report(results, report_filename)
        
        # Generate knowledge graph HTML
        kg_data = results.get("context", {}).get("knowledge_graph", {})
        kg_filename = f"knowledge_graph_{session_id[:8]}.html"
        kg_path = os.path.join("reports", kg_filename)
        generate_knowledge_graph_html(kg_data, kg_path)
        
        # Update session with results
        research_sessions[session_id].update({
            "status": "completed",
            "progress": 100,
            "message": "Research completed successfully",
            "results": results,
            "report_path": report_path,
            "kg_html_path": kg_path,
            "completed_at": datetime.now().isoformat()
        })
        
    except Exception as e:
        error_msg = str(e)
        # Provide user-friendly error messages
        if "quota" in error_msg.lower() or "insufficient_quota" in error_msg:
            user_message = "⚠️ OpenAI API quota exceeded. Please add credits to your OpenAI account at https://platform.openai.com/account/billing or use a different API key."
        elif "invalid" in error_msg.lower() and "api" in error_msg.lower():
            user_message = "⚠️ Invalid API key. Please check your OpenAI API key and try again."
        elif "rate" in error_msg.lower() and "limit" in error_msg.lower():
            user_message = "⚠️ Rate limit exceeded. Please wait a few minutes and try again."
        else:
            user_message = f"Error: {error_msg}"
        
        research_sessions[session_id].update({
            "status": "error",
            "message": user_message,
            "error": error_msg
        })


@app.route('/')
def index():
    """Serve main application page"""
    return render_template('index.html')


@app.route('/api/research/start', methods=['POST'])
def start_research():
    """Start a new research session"""
    data = request.json
    query = data.get('query', '').strip()
    api_key = data.get('api_key', '').strip()
    
    if not query:
        return jsonify({"error": "Research query is required"}), 400
    
    if not api_key:
        return jsonify({"error": "OpenAI API key is required"}), 400
    
    # Create session
    session_id = create_session()
    
    # Start research in background thread
    thread = threading.Thread(
        target=run_research_async,
        args=(session_id, query, api_key)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({
        "session_id": session_id,
        "message": "Research started",
        "status": "running"
    })


@app.route('/api/research/status/<session_id>')
def get_research_status(session_id: str):
    """Get research session status"""
    session = get_session(session_id)
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    return jsonify({
        "session_id": session_id,
        "status": session["status"],
        "progress": session["progress"],
        "current_stage": session["current_stage"],
        "message": session["message"],
        "logs": session["logs"][-10:]  # Last 10 logs
    })


@app.route('/api/research/results/<session_id>')
def get_research_results(session_id: str):
    """Get research results"""
    session = get_session(session_id)
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    if session["status"] != "completed":
        return jsonify({"error": "Research not completed yet", "status": session["status"]}), 400
    
    # Prepare results summary (without full context to reduce payload)
    results = session.get("results", {}) or {}
    final_summary = results.get("final_summary", {}) or {}
    context = results.get("context", {}) or {}
    
    # Safe access to nested data
    literature_findings = context.get("literature_findings", []) or []
    literature_count = sum(
        len((f.get("pubmed_articles", []) if f else []) or []) + 
        len((f.get("semantic_scholar_articles", []) if f else []) or [])
        for f in literature_findings
    )
    
    kg = context.get("knowledge_graph", {}) or {}
    kg_stats = kg.get("statistics", {}) or {}
    
    return jsonify({
        "session_id": session_id,
        "status": "completed",
        "summary": final_summary,
        "hypotheses": context.get("hypotheses", []) or [],
        "validation_results": context.get("validation_results", []) or [],
        "knowledge_graph_stats": kg_stats,
        "sub_problems_count": len(context.get("sub_problems", []) or []),
        "literature_count": literature_count,
        "report_available": session.get("report_path") is not None,
        "kg_available": session.get("kg_html_path") is not None
    })


@app.route('/api/research/report/<session_id>')
def download_report(session_id: str):
    """Download PDF report"""
    session = get_session(session_id)
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    report_path = session.get("report_path")
    
    if not report_path or not os.path.exists(report_path):
        return jsonify({"error": "Report not available"}), 404
    
    return send_file(
        report_path,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"research_report_{session_id[:8]}.pdf"
    )


@app.route('/api/research/knowledge-graph/<session_id>')
def get_knowledge_graph(session_id: str):
    """Get knowledge graph HTML"""
    session = get_session(session_id)
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    kg_path = session.get("kg_html_path")
    
    if not kg_path or not os.path.exists(kg_path):
        return jsonify({"error": "Knowledge graph not available"}), 404
    
    with open(kg_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    return Response(html_content, mimetype='text/html')


@app.route('/api/sessions')
def list_sessions():
    """List all research sessions"""
    sessions = []
    for session_id, session in research_sessions.items():
        sessions.append({
            "id": session_id,
            "status": session["status"],
            "query": session.get("query", "")[:100],
            "created_at": session["created_at"],
            "progress": session["progress"]
        })
    
    return jsonify({"sessions": sessions})


def create_app():
    """Create and configure Flask app"""
    # Ensure directories exist
    os.makedirs("templates", exist_ok=True)
    os.makedirs("static", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    return app


if __name__ == '__main__':
    create_app()
    app.run(host=config.host, port=config.port, debug=config.debug)
