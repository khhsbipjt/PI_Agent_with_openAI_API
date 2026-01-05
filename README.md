# 🧬 Life Science Research Agent System

An AI-powered multi-agent system that simulates scientific expert thinking pathways for life science research. This system automatically decomposes complex biological problems, conducts literature research, builds knowledge graphs, and generates testable scientific hypotheses.

## Features

- **🔬 Problem Decomposition**: Breaks down complex biological questions into manageable sub-problems
- **📚 Literature Research**: Searches PubMed and Semantic Scholar for relevant research
- **🕸️ Knowledge Graph Construction**: Builds interactive knowledge graphs from extracted entities
- **💡 Hypothesis Generation**: Generates novel, testable scientific hypotheses with confidence scores
- **🎯 Confidence Scoring**: Each hypothesis includes a 0-100% confidence score showing how trustworthy it is
- **✅ Hypothesis Validation**: Validates hypotheses against existing evidence with trust scores
- **� Hypothesis Verdict**: Provides a **clear YES/NO conclusion** on whether your original hypothesis is supported by evidence
- **�📄 PDF Report Generation**: Creates comprehensive research reports with full text display
- **🌐 User-Friendly Web Interface**: No programming knowledge required

## Quick Start

### Option 1: Double-Click Launchers (Easiest)

| Platform | File to Double-Click |
|----------|---------------------|
| 🍎 **macOS** | `Start Research Agent.command` |
| 🪟 **Windows** | `start_windows.bat` |
| 🐧 **Linux** | `start_linux.sh` (may need `chmod +x start_linux.sh` first) |

### Option 2: Command Line (All Platforms)

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Run the Application

```bash
python run.py
```

This will:
- Start the web server
- Automatically open your browser to `http://localhost:5000`

### 3. Use the Application

1. Enter your OpenAI API key (get one at https://platform.openai.com/api-keys)
2. Type your life science research question
3. Click "Start Research Analysis"
4. Wait for the analysis to complete (typically 2-5 minutes)
5. Download your PDF report or explore the interactive knowledge graph

## System Requirements

- Python 3.8 or higher
- OpenAI API key (GPT-4 recommended for best results)
- Internet connection for literature searches

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Orchestrator Agent (PI Agent)                     │
│         Coordinates workflow, manages agent collaboration            │
└─────────────────────────────────────────────────────────────────────┘
                                   │
        ┌──────────────┬───────────┼───────────┬──────────────┐
        ▼              ▼           ▼           ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Problem     │ │  Literature  │ │  Knowledge   │ │  Hypothesis  │ │  Validation  │
│  Decomposer  │ │  Researcher  │ │  Graph       │ │  Generator   │ │  Agent       │
│  Agent       │ │  Agent       │ │  Builder     │ │  Agent       │ │              │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
```

### Agents

1. **Orchestrator (PI Agent)**: Coordinates the entire research workflow
2. **Problem Decomposer**: Analyzes and breaks down research questions
3. **Literature Researcher**: Conducts comprehensive literature searches
4. **Knowledge Graph Builder**: Extracts entities and relationships
5. **Hypothesis Generator**: Proposes novel scientific hypotheses
6. **Validation Agent**: Evaluates hypotheses against evidence

## Project Structure

```
PI_Agent_2/
├── agents/
│   ├── __init__.py
│   ├── base.py                    # Base agent class
│   ├── orchestrator.py            # Main coordinator
│   ├── problem_decomposer.py      # Problem analysis
│   ├── literature_researcher.py   # Literature search
│   ├── knowledge_graph_builder.py # KG construction
│   ├── hypothesis_generator.py    # Hypothesis generation
│   └── validation_agent.py        # Validation
├── utils/
│   ├── __init__.py
│   ├── knowledge_graph.py         # KG visualization
│   └── pdf_generator.py           # PDF reports
├── templates/
│   └── index.html                 # Web interface
├── reports/                       # Generated reports
├── app.py                         # Flask application
├── config.py                      # Configuration
├── run.py                         # Entry point
├── requirements.txt               # Dependencies
├── Start Research Agent.command   # macOS launcher
├── start_windows.bat              # Windows launcher
├── start_linux.sh                 # Linux launcher
├── START HERE.html                # Getting started guide
└── README.md                      # This file
```

## Example Research Questions

1. **Molecular Biology**: "What are the molecular mechanisms underlying Alzheimer's disease progression and potential therapeutic targets?"

2. **Cancer Research**: "How do tumor microenvironment interactions influence cancer metastasis and what therapeutic strategies might disrupt these interactions?"

3. **Immunology**: "What are the mechanisms by which gut microbiota modulate immune responses in autoimmune diseases?"

4. **Drug Discovery**: "What are potential drug targets for treating antibiotic-resistant bacterial infections?"

5. **Genetics**: "How do epigenetic modifications contribute to aging and age-related diseases?"

## API Keys

The system requires an OpenAI API key for the LLM backbone. Optionally, you can also provide:

- **PUBMED_API_KEY**: For increased rate limits on PubMed searches
- **SEMANTIC_SCHOLAR_API_KEY**: For Semantic Scholar API access

Set these as environment variables or enter them in the web interface.

## Output

The system generates:

1. **PDF Research Report**: Comprehensive document with:
   - **HYPOTHESIS VERDICT** - Clear answer to your original question:
     - ✅ SUPPORTED - Evidence strongly supports your hypothesis
     - ⚠️ PARTIALLY SUPPORTED - Mixed evidence, some support exists
     - ❌ NOT SUPPORTED - Evidence contradicts or doesn't support
     - ❓ INCONCLUSIVE - Insufficient evidence to determine
   - Executive summary
   - Problem decomposition analysis
   - Literature findings
   - Knowledge graph analysis
   - Generated hypotheses with **confidence scores (0-100%)**:
     - 🟢 80-100%: HIGH CONFIDENCE - Strong evidence, highly producible
     - 🟡 60-79%: MODERATE CONFIDENCE - Reasonable support, worth pursuing
     - 🟠 40-59%: LOW CONFIDENCE - Limited evidence, speculative
     - 🔴 0-39%: EXPLORATORY - Highly speculative, needs validation
   - Confidence breakdown (evidence strength, logical consistency, reproducibility, expert consensus)
   - Validation results with **trust scores** and actionability ratings
   - Recommendations

2. **Interactive Knowledge Graph**: Web-based visualization showing:
   - Biological entities (genes, proteins, diseases, etc.)
   - Relationships between entities
   - Centrality analysis

## Troubleshooting

### "Missing required packages" error
```bash
pip install -r requirements.txt
```

### "OpenAI API key required" error
Make sure you enter a valid OpenAI API key in the web interface.

### Port 5000 already in use
Edit `config.py` to change the port number, or kill the process using port 5000.

### Slow performance
- The system makes multiple LLM calls and API requests
- Literature search and knowledge graph construction are the most time-consuming
- Using GPT-4 provides better results but is slower than GPT-3.5

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - See LICENSE file for details.

## Acknowledgments

- OpenAI for GPT models
- NCBI for PubMed API
- Semantic Scholar for literature search API
- vis.js for knowledge graph visualization
