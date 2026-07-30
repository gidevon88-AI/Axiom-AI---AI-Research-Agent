# AI Research Agent 🔭 Axiom

Autonomous AI-powered research agent built with Streamlit + Groq + ReAct pattern. Discovers, analyzes, and synthesizes knowledge from the web.

## 🚀 Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the app:
```bash
streamlit run app.py
```

3. Add your [Groq API key](https://console.groq.com/keys) in the sidebar.

## 📋 Features
- **Autonomous Research**: ReAct agent (search → fetch → analyze)
- **Premium UI**: Elegant design with micro-interactions
- **Live Steps**: Watch the agent think step-by-step
- **Polished Reports**: Executive summaries with citations
- **Source Links**: Clickable references to original pages

## 🏗️ Architecture
```
app.py              (Streamlit UI)
├── research_agent.py (ReAct loop + Groq)
└── agent_tools.py    (DuckDuckGo search + page fetch)
```

## 🔑 API Key
Free Groq API key required: https://console.groq.com/keys

**Models**: `llama-3.3-70b-versatile` (default)

## 🎨 Design
See [DESIGN_FEATURES.md](DESIGN_FEATURES.md) for premium UI details.

## 🙏 Acknowledgments
Built with ❤️ using Streamlit, Groq, and DuckDuckGo (no API keys needed).

