import re
import streamlit as st
from research_agent import run_agent

st.set_page_config(
    page_title="Axiom — AI Research Agent",
    page_icon="🔭",
    layout="wide",
)

# Minimal Premium CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;500;600;700&display=swap');

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

[data-testid="stAppViewContainer"] {
    background: #f8f7f4;
}

[data-testid="stSidebar"] {
    background: #ffffff !important;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #1a1a1a !important;
}

body {
    font-family: 'Inter', sans-serif;
    background: #f8f7f4;
    color: #2d2d2d;
}

.stTextArea textarea {
    border: 2px solid #e5e3df !important;
    border-radius: 12px !important;
    background: #fefdfb !important;
    color: #1a1a1a !important;
}

.stTextArea textarea:focus {
    border-color: #d4af37 !important;
    box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.15) !important;
}

.stButton > button {
    background-color: #1a1a1a !important;
    color: white !important;
    border-radius: 10px !important;
    border: 2px solid #1a1a1a !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background-color: #d4af37 !important;
    color: #1a1a1a !important;
    border-color: #d4af37 !important;
}

.card-premium {
    background: white;
    border: 2px solid #e5e3df;
    border-radius: 16px;
    padding: 2rem;
    margin: 1.5rem 0;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}

.card-premium:hover {
    border-color: #d4af37;
    box-shadow: 0 8px 24px rgba(212, 175, 55, 0.1);
}

.step-badge {
    display: inline-block;
    background: #f8f7f4;
    border: 2px solid #e5e3df;
    border-radius: 50px;
    padding: 6px 14px;
    font-size: 0.85rem;
    font-weight: 700;
    color: #d4af37;
    margin-bottom: 1rem;
}

.step-thought {
    font-style: italic;
    color: #6b6b6b;
    background: #f8f7f4;
    border-left: 3px solid #d4af37;
    padding: 1rem;
    border-radius: 8px;
    margin: 0.8rem 0;
}

.step-value {
    background: #f8f7f4;
    border: 1px solid #e5e3df;
    border-radius: 8px;
    padding: 1rem;
    font-family: 'Courier New', monospace;
    font-size: 0.9rem;
    color: #2d2d2d;
    word-break: break-all;
    margin-top: 0.8rem;
}

.report-section {
    background: white;
    border: 2px solid #e5e3df;
    border-radius: 16px;
    padding: 3rem;
    margin: 2rem 0;
    line-height: 1.8;
}

.report-section h1 {
    border-bottom: 3px solid #d4af37;
    padding-bottom: 1rem;
    margin-bottom: 1.5rem;
    font-size: 2rem !important;
}

.report-section h2 {
    color: #1a1a1a !important;
    margin-top: 1.5rem;
    font-size: 1.5rem !important;
}

.report-section a {
    color: #d4af37;
    font-weight: 600;
    text-decoration: none;
}

.report-section a:hover {
    text-decoration: underline;
}

.source-link {
    display: inline-block;
    background: #f8f7f4;
    border: 2px solid #e5e3df;
    border-radius: 8px;
    padding: 8px 12px;
    margin: 0.4rem 0.4rem 0.4rem 0;
    font-size: 0.85rem;
    color: #d4af37;
    text-decoration: none;
    transition: all 0.3s;
}

.source-link:hover {
    border-color: #d4af37;
    background: #ffffff;
    color: #1a1a1a;
}

.hero-icon {
    font-size: 4rem;
    text-align: center;
    margin: 2rem 0;
    color: #d4af37;
}

.status-badge {
    display: inline-block;
    padding: 8px 16px;
    border-radius: 50px;
    font-size: 0.85rem;
    font-weight: 600;
    margin: 1rem 0;
}

.status-running {
    background: rgba(59, 130, 246, 0.1);
    color: #3b82f6;
    border: 2px solid rgba(59, 130, 246, 0.3);
}

.status-complete {
    background: rgba(16, 185, 129, 0.1);
    color: #10b981;
    border: 2px solid rgba(16, 185, 129, 0.3);
}

.status-error {
    background: rgba(239, 68, 68, 0.1);
    color: #ef4444;
    border: 2px solid rgba(239, 68, 68, 0.3);
}

</style>
""", unsafe_allow_html=True)

# Initialize session state
if "steps" not in st.session_state:
    st.session_state.steps = []
if "report" not in st.session_state:
    st.session_state.report = ""
if "sources" not in st.session_state:
    st.session_state.sources = []
if "api_key" not in st.session_state:
    st.session_state.api_key = ""

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='text-align: center; font-size: 2rem; margin: 1rem 0;'>🔭 Axiom</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8b8b8b; font-size: 0.9rem; margin-bottom: 1.5rem;'>AI Research Agent</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("**🔑 API Configuration**")
    key = st.text_input("API Key", type="password", placeholder="gsk_...", label_visibility="collapsed")
    if key:
        st.session_state.api_key = key
        st.success("✓ API key configured")
    else:
        st.info("Add your Groq API key to begin")
    
    st.markdown("[Get free key →](https://console.groq.com/keys)")
    
    st.markdown("---")
    st.markdown("**📚 Quick Topics**")
    examples = [
        "🔬 The future of nuclear fusion energy",
        "🧬 How CRISPR gene editing works",
        "🤖 State of AI agents in 2025",
        "⚡ Electric vehicle battery advances",
        "💫 Quantum computing breakthroughs",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["topic_input"] = ex.split(" ", 1)[1]
            st.rerun()
    
    st.markdown("---")
    if st.button("🗑️ Clear All", use_container_width=True):
        st.session_state.steps = []
        st.session_state.report = ""
        st.session_state.sources = []
        st.rerun()

# Main content
st.markdown("""
<div style='text-align: center; padding: 2rem 0;'>
    <div class='hero-icon'>🔭</div>
    <h1>Axiom</h1>
    <p style='font-size: 1.1rem; color: #6b6b6b; max-width: 700px; margin: 0 auto; line-height: 1.6;'>
        Discover, analyze, and synthesize knowledge with autonomous AI-powered research. 
        Your intelligent research companion.
    </p>
</div>
""", unsafe_allow_html=True)

# Input section
st.markdown("<div class='card-premium'>", unsafe_allow_html=True)
st.markdown("### 🔍 What would you like to research?")
topic = st.text_area(
    label="Research topic",
    placeholder="Enter your research topic...",
    height=100,
    label_visibility="collapsed",
    value=st.session_state.get("topic_input", "")
)
st.session_state["topic_input"] = topic

col1, col2, col3 = st.columns([1, 3, 1])
with col1:
    search_btn = st.button("🚀 Research", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)

# Main logic
if search_btn:
    if not st.session_state.api_key:
        st.error("🔐 Please add your Groq API key in the sidebar first")
    elif not topic.strip():
        st.warning("📝 Please enter a research topic")
    else:
        st.session_state.steps = []
        st.session_state.report = ""
        st.session_state.sources = []
        
        st.markdown("---")
        st.markdown("## 🔬 Research in Progress")
        steps_container = st.container()
        status_area = st.empty()
        
        def on_step(step):
            with steps_container:
                icon_map = {
                    "search": "🔍",
                    "fetch": "📄",
                    "finish": "✅"
                }
                icon = icon_map.get(step["action"], "⚙️")
                
                with st.markdown("<div class='card-premium'>", unsafe_allow_html=True):
                    st.markdown(f"<div class='step-badge'>#{step['iteration']} {icon.upper()} {step['action'].upper()}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='step-thought'>💡 {step['thought'][:250]}...</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='step-value'>{step['value'][:300]}...</div>", unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            
            status_area.markdown(
                f"<div class='status-badge status-running'>⏳ Running — Step {step['iteration']}</div>",
                unsafe_allow_html=True
            )
            st.session_state.steps.append(step)
        
        result = run_agent(topic.strip(), st.session_state.api_key, progress_callback=on_step)
        st.session_state.report = result["report"]
        st.session_state.sources = result["sources"]
        
        status_area.markdown(
            "<div class='status-badge status-complete'>✓ Research Complete</div>",
            unsafe_allow_html=True
        )
        st.rerun()

elif st.session_state.steps:
    st.markdown("---")
    st.markdown("## 🔬 Research Process")
    for step in st.session_state.steps:
        icon_map = {"search": "🔍", "fetch": "📄", "finish": "✅"}
        icon = icon_map.get(step["action"], "⚙️")
        st.markdown(
            f"""
            <div class='card-premium'>
                <div class='step-badge'>#{step['iteration']} {icon} {step['action'].upper()}</div>
                <div class='step-thought'>💡 {step['thought'][:250]}...</div>
                <div class='step-value'>{step['value'][:300]}...</div>
            </div>
            """,
            unsafe_allow_html=True
        )

# Report section
if st.session_state.report:
    st.markdown("---")
    st.markdown("## 📄 Research Brief")
    
    # Simple markdown rendering
    report_html = st.session_state.report.replace("\n", "<br>")
    st.markdown(
        f"<div class='report-section'>{report_html}</div>",
        unsafe_allow_html=True
    )
    
    # Sources
    if st.session_state.sources:
        st.markdown("### 🔗 Sources")
        for url in st.session_state.sources:
            st.markdown(f"<a href='{url}' target='_blank' class='source-link'>🔗 {url[:60]}...</a>", unsafe_allow_html=True)
        st.write("")
    
    # Download button
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "📥 Download Report",
            st.session_state.report,
            "research_brief.md",
            "text/markdown",
            use_container_width=True
        )
    with col2:
        if st.button("🗑️ Clear Results", use_container_width=True):
            st.session_state.steps = []
            st.session_state.report = ""
            st.session_state.sources = []
            st.rerun()
