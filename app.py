"""
app.py  –  ResearchAI: Research Paper Summarizer & Gap Finder
           Groq-powered · Light theme · Streamlit
"""
import os, json, time, logging
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="ResearchAI — Paper Summarizer",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

from pdf_processor   import extract_text_from_pdf
from paper_analyzer  import PaperAnalyzer
from gap_finder      import GapFinder
from visualizer      import (
    plot_keyword_frequency, plot_technology_heatmap, plot_domain_distribution,
    plot_research_gaps_severity, plot_paper_comparison_radar, plot_year_distribution,
    plot_findings_overview, plot_gap_categories, plot_topic_suggestions_overview,
)
from utils import (
    export_to_json, export_to_csv, export_to_markdown, export_comparison_csv,
    format_paper_card, get_difficulty_badge, create_comparison_dataframe,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── CSS (light theme) ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── variables ── */
:root{
  --pri:#4F46E5; --pri-light:#EEF2FF; --pri-mid:#C7D2FE;
  --sec:#0EA5E9; --acc:#EC4899;
  --ok:#10B981;  --warn:#F59E0B; --err:#EF4444;
  --bg:#F8FAFC;  --card:#FFFFFF; --border:#E2E8F0;
  --txt:#1E293B; --muted:#64748B;
  --shadow:0 1px 3px rgba(0,0,0,.08),0 1px 2px rgba(0,0,0,.05);
  --shadow-md:0 4px 12px rgba(0,0,0,.10);
}

/* ── base ── */
html,body,[class*="css"]{ font-family:'Inter',sans-serif !important; color:var(--txt) !important; }
.stApp{ background:var(--bg) !important; }
[data-testid="stSidebar"]{
  background:var(--card) !important;
  border-right:1px solid var(--border) !important;
  box-shadow:2px 0 8px rgba(0,0,0,.04) !important;
}
/* hide default hamburger footer */
#MainMenu,footer,.stDeployButton{visibility:hidden;}

/* ── typography ── */
h1,h2,h3,h4{color:var(--txt) !important; font-weight:700 !important;}
h1{font-size:1.7rem !important;}
h2{font-size:1.3rem !important;}
h3{font-size:1.1rem !important; font-weight:600 !important;}

/* ── cards ── */
.r-card{
  background:var(--card); border:1px solid var(--border);
  border-radius:12px; padding:20px;
  box-shadow:var(--shadow); margin:8px 0;
  transition:box-shadow .2s,border-color .2s;
}
.r-card:hover{box-shadow:var(--shadow-md); border-color:var(--pri-mid);}

/* ── metric card ── */
.m-card{
  background:var(--card); border:1px solid var(--border);
  border-radius:12px; padding:18px 16px; text-align:center;
  box-shadow:var(--shadow); position:relative; overflow:hidden;
}
.m-card::after{
  content:''; position:absolute; top:0;left:0;right:0; height:3px;
  background:linear-gradient(90deg,var(--pri),var(--sec));
}
.m-num{font-size:2rem;font-weight:700;color:var(--pri);line-height:1.1;}
.m-lbl{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.07em;margin-top:3px;}

/* ── hero ── */
.hero{
  background:linear-gradient(135deg,var(--pri-light) 0%,#E0F2FE 50%,#FCE7F3 100%);
  border:1px solid var(--pri-mid); border-radius:16px;
  padding:36px 40px; text-align:center; margin-bottom:28px;
}
.hero-title{
  font-size:2.1rem; font-weight:700; margin-bottom:8px;
  background:linear-gradient(135deg,var(--pri),var(--sec));
  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
}
.hero-sub{font-size:.95rem;color:var(--muted);max-width:560px;margin:0 auto;}

/* ── badges ── */
.badge{
  display:inline-block; padding:2px 10px; border-radius:20px;
  font-size:.72rem; font-weight:600; letter-spacing:.04em;
}
.b-pri {background:var(--pri-light);  color:var(--pri);   border:1px solid var(--pri-mid);}
.b-ok  {background:#D1FAE5; color:#065F46; border:1px solid #A7F3D0;}
.b-warn{background:#FEF3C7; color:#92400E; border:1px solid #FDE68A;}
.b-err {background:#FEE2E2; color:#991B1B; border:1px solid #FECACA;}
.b-sec {background:#E0F2FE; color:#0C4A6E; border:1px solid #BAE6FD;}

/* ── topic card ── */
.t-card{
  background:linear-gradient(135deg,var(--pri-light),#EFF6FF);
  border:1px solid var(--pri-mid); border-radius:10px;
  padding:16px; margin:8px 0;
}
.t-title{font-weight:600; color:var(--pri); font-size:.95rem;}

/* ── gap severity ── */
.gap-High  {border-left:4px solid var(--err);}
.gap-Medium{border-left:4px solid var(--warn);}
.gap-Low   {border-left:4px solid var(--ok);}

/* ── paper header ── */
.p-header{border-left:4px solid var(--pri); padding-left:14px; margin-bottom:10px;}
.p-title {font-size:1rem; font-weight:600; color:var(--txt);}
.p-meta  {font-size:.8rem; color:var(--muted); margin-top:3px;}

/* ── chat ── */
.chat-user{background:var(--pri-light); border:1px solid var(--pri-mid);
           border-radius:10px; padding:10px 14px; margin:6px 0; margin-left:12%;}
.chat-bot {background:var(--card); border:1px solid var(--border);
           border-radius:10px; padding:10px 14px; margin:6px 0;}

/* ── buttons ── */
.stButton>button{
  background:linear-gradient(135deg,var(--pri),#6366F1) !important;
  color:#fff !important; border:none !important; border-radius:8px !important;
  font-weight:600 !important; padding:9px 22px !important;
  box-shadow:0 2px 8px rgba(79,70,229,.35) !important;
  transition:all .2s !important;
}
.stButton>button:hover{
  box-shadow:0 4px 16px rgba(79,70,229,.45) !important;
  transform:translateY(-1px) !important;
}

/* ── tabs ── */
.stTabs [data-baseweb="tab-list"]{
  background:var(--card) !important; border-radius:10px;
  padding:4px; gap:3px; border:1px solid var(--border);
}
.stTabs [data-baseweb="tab"]{
  background:transparent !important; color:var(--muted) !important;
  border-radius:7px !important; font-weight:500 !important;
}
.stTabs [aria-selected="true"]{
  background:var(--pri) !important; color:#fff !important;
}

/* ── inputs ── */
.stTextInput>div>div>input,
.stTextArea>div>div>textarea,
.stSelectbox>div>div{
  background:var(--card) !important; color:var(--txt) !important;
  border:1px solid var(--border) !important; border-radius:8px !important;
}
.stTextInput>div>div>input:focus,
.stTextArea>div>div>textarea:focus{
  border-color:var(--pri) !important; box-shadow:0 0 0 3px rgba(79,70,229,.15) !important;
}

/* ── uploader ── */
[data-testid="stFileUploader"]{
  background:var(--card) !important;
  border:2px dashed var(--pri-mid) !important;
  border-radius:12px !important;
}

/* ── expander ── */
.streamlit-expanderHeader{
  background:var(--card) !important; border-radius:8px !important;
  border:1px solid var(--border) !important; font-weight:500 !important;
}

/* ── dataframe ── */
.dataframe{border:1px solid var(--border) !important; border-radius:8px !important;}
thead tr th{background:var(--pri-light) !important; color:var(--pri) !important; font-weight:600 !important;}

/* ── progress ── */
.stProgress>div>div{background:var(--pri) !important;}

/* ── divider ── */
hr{border-color:var(--border) !important; margin:20px 0 !important;}

/* ── scrollbar ── */
::-webkit-scrollbar{width:5px;}
::-webkit-scrollbar-track{background:var(--bg);}
::-webkit-scrollbar-thumb{background:var(--pri-mid);border-radius:3px;}
</style>
""", unsafe_allow_html=True)


# ─── session state ────────────────────────────────────────────────────────────
def _init():
    defaults = {
        "analyses":[], "comparison":{}, "gaps":{}, "suggestions":{},
        "literature_review":"", "viva_questions":{}, "research_proposal":"",
        "chat_history":[], "roadmap":"", "processing":False,
        "api_key": os.getenv("GROQ_API_KEY",""),
        "_analyzer":None, "_gap_finder":None,
        "uploaded_names":[],
    }
    for k,v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()


def _analyzer() -> PaperAnalyzer | None:
    if not st.session_state.api_key:
        return None
    if st.session_state._analyzer is None:
        st.session_state._analyzer = PaperAnalyzer(st.session_state.api_key)
    return st.session_state._analyzer

def _gap_finder() -> GapFinder | None:
    if not st.session_state.api_key:
        return None
    if st.session_state._gap_finder is None:
        st.session_state._gap_finder = GapFinder(st.session_state.api_key)
    return st.session_state._gap_finder


# ─── sidebar ──────────────────────────────────────────────────────────────────
def sidebar():
    with st.sidebar:
        # Branding
        st.markdown("""
        <div style='text-align:center;padding:24px 0 16px;'>
          <div style='font-size:2.8rem;'>🔬</div>
          <div style='font-weight:700;font-size:1.2rem;color:#4F46E5;margin-top:6px;'>ResearchAI</div>
          <div style='font-size:.75rem;color:#64748B;margin-top:3px;'>Paper Summarizer & Gap Finder</div>
        </div>
        """, unsafe_allow_html=True)
        st.divider()

        # Session Stats
        st.markdown("#### 📊 Session Stats")
        c1, c2 = st.columns(2)
        c1.metric("Papers",   len(st.session_state.analyses))
        c2.metric("Gaps",     len(st.session_state.gaps.get("research_gaps", [])))
        c3, c4 = st.columns(2)
        c3.metric("Projects", len(st.session_state.suggestions.get("final_year_project_topics", [])))
        c4.metric("Thesis",   len(st.session_state.suggestions.get("thesis_topics", [])))

        st.divider()

        # Quick navigation hints
        st.markdown("""
        <div style='font-size:.82rem;color:#475569;line-height:1.9;'>
          <b style='color:#4F46E5;'>How to use:</b><br>
          📤 Upload PDFs in <b>Tab 1</b><br>
          📊 View charts in <b>Tab 2</b><br>
          🔄 Compare papers in <b>Tab 3</b><br>
          🔍 Find gaps in <b>Tab 4</b><br>
          💡 Get topics in <b>Tab 5</b><br>
          📤 Export results in <b>Tab 6</b>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # Clear data
        if st.button("🗑️ Clear All Data", use_container_width=True):
            for k in ["analyses", "comparison", "gaps", "suggestions",
                      "literature_review", "viva_questions", "research_proposal",
                      "chat_history", "roadmap", "uploaded_names"]:
                st.session_state[k] = [] if k in ("analyses", "chat_history", "uploaded_names") else {}
            st.session_state.literature_review = ""
            st.session_state.research_proposal = ""
            st.session_state.roadmap = ""
            st.rerun()

        st.divider()
        st.markdown("""
        <div style='text-align:center;font-size:.72rem;color:#94A3B8;'>
          Powered by <b>Groq</b> · llama-3.3-70b-versatile<br>
          Free & fast inference
        </div>
        """, unsafe_allow_html=True)


# ─── tab 1 — upload ───────────────────────────────────────────────────────────
def tab_upload():
    st.markdown("""
    <div class="hero">
      <div class="hero-title">📚 Research Paper Analyzer</div>
      <div class="hero-sub">Upload PDFs · AI extracts insights · Compare papers · Find research gaps · Get thesis ideas</div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.api_key:
        st.warning("⚠️ Enter your **Groq API key** in the sidebar to get started. It's **free** — no credit card needed!")
        st.info("👈 Open the sidebar → expand **'How to get FREE Groq API key'** for step-by-step instructions.")
        return

    st.markdown("### 📎 Upload Research Papers (PDF)")
    uploaded = st.file_uploader(
        "Drop PDF files here — supports research papers, surveys, conference & journal articles",
        type=["pdf"], accept_multiple_files=True,
    )

    if not uploaded:
        st.markdown("""
        <div class="r-card" style="text-align:center;padding:36px;color:#64748B;">
          <div style="font-size:2.5rem;">📄</div>
          <div style="font-size:1rem;margin-top:8px;font-weight:500;">No files uploaded yet</div>
          <div style="font-size:.85rem;margin-top:4px;">Drag and drop research PDFs above</div>
        </div>
        """, unsafe_allow_html=True)
        return

    new_files = [f for f in uploaded if f.name not in st.session_state.uploaded_names]

    # Summary row
    c1,c2,c3,c4 = st.columns(4)
    total_mb = sum(f.size for f in uploaded) / 1e6
    c1.markdown(f'<div class="m-card"><div class="m-num">{len(uploaded)}</div><div class="m-lbl">Files Uploaded</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="m-card"><div class="m-num">{total_mb:.1f}</div><div class="m-lbl">Total MB</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="m-card"><div class="m-num">{len(new_files)}</div><div class="m-lbl">New Files</div></div>', unsafe_allow_html=True)
    c4.markdown(f'<div class="m-card"><div class="m-num">{len(st.session_state.analyses)}</div><div class="m-lbl">Analyzed</div></div>', unsafe_allow_html=True)

    st.markdown("")

    for f in uploaded:
        done = f.name in st.session_state.uploaded_names
        badge = '<span class="badge b-ok">✓ Done</span>' if done else '<span class="badge b-warn">⏳ Pending</span>'
        st.markdown(
            f'<div class="r-card" style="padding:11px 16px;display:flex;align-items:center;justify-content:space-between;">'
            f'<span>📄 <b>{f.name}</b>&nbsp;&nbsp;{badge}</span>'
            f'<span style="color:#64748B;font-size:.8rem;">{f.size/1024:.0f} KB</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown("")
    col_opt, col_btn = st.columns([3,1])
    with col_opt:
        full_pipeline = st.checkbox("Run full pipeline (comparison + gaps + topic suggestions)", value=True)
    with col_btn:
        go = st.button("🚀 Analyze Papers", use_container_width=True, disabled=not new_files)

    if go and new_files:
        _run_pipeline(new_files, full_pipeline)
    elif go and not new_files:
        st.info("All files already analyzed. Upload new PDFs to continue.")

    # Show analyzed papers
    if st.session_state.analyses:
        st.divider()
        st.markdown("### 📋 Analyzed Papers")
        for paper in st.session_state.analyses:
            card = format_paper_card(paper)
            with st.expander(f"📄 {card['title'][:80]}", expanded=False):
                c1,c2,c3,c4 = st.columns(4)
                c1.markdown(f"**Authors**\n\n{card['authors'][:60]}")
                c2.markdown(f"**Year**\n\n{card['year']}")
                c3.markdown(f"**Domain**\n\n{card['domain']}")
                c4.markdown(f"**Type**\n\n{card['type']}")
                st.divider()
                ca,cb = st.columns(2)
                with ca:
                    st.markdown("**🎯 Problem Statement**")
                    st.markdown(paper.get("problem_statement","N/A"))
                with cb:
                    st.markdown("**🔬 Methodology**")
                    st.markdown(paper.get("methodology","N/A"))
                findings = paper.get("key_findings",[])
                if findings:
                    st.markdown("**💡 Key Findings**")
                    for f in findings: st.markdown(f"• {f}")
                ca2,cb2 = st.columns(2)
                with ca2:
                    techs = paper.get("technologies_used",[])
                    if techs:
                        st.markdown("**🔧 Technologies**")
                        st.markdown(" ".join(f'<span class="badge b-pri">{t}</span>' for t in techs[:8]), unsafe_allow_html=True)
                with cb2:
                    kws = paper.get("keywords",[])
                    if kws:
                        st.markdown("**🏷️ Keywords**")
                        st.markdown(" ".join(f'<span class="badge b-sec">{k}</span>' for k in kws[:8]), unsafe_allow_html=True)
                lims = paper.get("limitations",[])
                if lims:
                    st.markdown("**⚠️ Limitations**")
                    for l in lims: st.markdown(f"• {l}")


def _run_pipeline(new_files, full_pipeline):
    az = _analyzer()
    gf = _gap_finder()
    if not az:
        st.error("❌ Groq API key missing. Please add it in the sidebar.")
        return

    total = len(new_files) + (3 if full_pipeline else 0)
    bar   = st.progress(0)
    txt   = st.empty()
    done  = 0

    try:
        for f in new_files:
            txt.info(f"📖 Extracting text: **{f.name}**…")
            res = extract_text_from_pdf(f.read(), f.name)
            if res.get("error"):
                st.warning(f"⚠️ {f.name}: {res['error']}")
                done += 1; bar.progress(done/total); continue

            txt.info(f"🤖 AI analyzing: **{f.name}**…")
            analysis = az.analyze_paper(res["text"], f.name)
            analysis["pages"] = res.get("pages", 0)
            st.session_state.analyses.append(analysis)
            st.session_state.uploaded_names.append(f.name)
            done += 1; bar.progress(done/total)
            st.toast(f"✅ {analysis.get('title', f.name)[:50]}", icon="✅")

        if not st.session_state.analyses:
            st.error("❌ No papers analyzed. Check PDF quality.")
            return

        if full_pipeline and gf:
            if len(st.session_state.analyses) >= 2:
                txt.info("🔄 Comparing papers…")
                st.session_state.comparison = gf.run_comparative_analysis(st.session_state.analyses)
                done += 1; bar.progress(done/total)

            txt.info("🔍 Identifying research gaps…")
            st.session_state.gaps = gf.find_research_gaps(st.session_state.analyses)
            done += 1; bar.progress(done/total)

            txt.info("💡 Generating topic suggestions…")
            st.session_state.suggestions = gf.generate_topic_suggestions(
                st.session_state.analyses, st.session_state.gaps)
            done += 1; bar.progress(done/total)

        bar.progress(1.0)
        txt.success(f"✅ Analysis complete! Explore the tabs above.")
        time.sleep(0.8)

    except Exception as e:
        logger.error(e)
        st.error(f"❌ Pipeline error: {e}")
        txt.empty()


# ─── tab 2 — dashboard ────────────────────────────────────────────────────────
def tab_dashboard():
    st.markdown("### 📊 Analytics Dashboard")

    if not st.session_state.analyses:
        st.info("📤 Upload and analyze papers first.")
        return

    az = st.session_state.analyses

    # Metric row
    kws_total  = len({k for p in az for k in p.get("keywords",[])})
    tech_total = len({t for p in az for t in p.get("technologies_used",[])})
    lim_total  = sum(len(p.get("limitations",[])) for p in az)
    dom_total  = len({p.get("domain","?") for p in az})

    c1,c2,c3,c4,c5 = st.columns(5)
    for col,(icon,lbl,val) in zip([c1,c2,c3,c4,c5],[
        ("📄","Papers",len(az)), ("🔑","Keywords",kws_total),
        ("🔧","Technologies",tech_total), ("⚠️","Limitations",lim_total),
        ("🎯","Domains",dom_total)
    ]):
        col.markdown(f'<div class="m-card"><div style="font-size:1.4rem;">{icon}</div>'
                     f'<div class="m-num">{val}</div><div class="m-lbl">{lbl}</div></div>',
                     unsafe_allow_html=True)

    st.markdown("")

    # row 1
    ca,cb = st.columns(2)
    kw_counts = {}
    for p in az:
        for k in p.get("keywords",[]):
            k = k.lower().strip()
            if k: kw_counts[k] = kw_counts.get(k,0)+1
    kw_counts = dict(sorted(kw_counts.items(),key=lambda x:x[1],reverse=True))
    with ca: st.plotly_chart(plot_keyword_frequency(kw_counts), use_container_width=True)
    dom = {}
    for p in az: d=p.get("domain","Unknown"); dom[d]=dom.get(d,0)+1
    with cb: st.plotly_chart(plot_domain_distribution(dom), use_container_width=True)

    # row 2
    ca2,cb2 = st.columns(2)
    with ca2: st.plotly_chart(plot_findings_overview(az), use_container_width=True)
    with cb2: st.plotly_chart(plot_year_distribution(az), use_container_width=True)

    # row 3
    if len(az) >= 2:
        ca3,cb3 = st.columns(2)
        with ca3: st.plotly_chart(plot_paper_comparison_radar(az), use_container_width=True)
        with cb3: st.plotly_chart(plot_technology_heatmap(az), use_container_width=True)


# ─── tab 3 — comparison ───────────────────────────────────────────────────────
def tab_comparison():
    st.markdown("### 🔄 Comparative Analysis")

    if not st.session_state.analyses:
        st.info("📤 Upload papers first."); return
    if len(st.session_state.analyses) < 2:
        st.warning("⚠️ Upload at least 2 papers for comparison."); return

    _,col = st.columns([4,1])
    if col.button("🔄 Re-run"):
        with st.spinner("Comparing…"):
            gf = _gap_finder()
            if gf: st.session_state.comparison = gf.run_comparative_analysis(st.session_state.analyses)
        st.rerun()

    cmp = st.session_state.comparison
    if not cmp:
        st.info("Click **Re-run** above to generate comparison."); return

    if cmp.get("overall_summary"):
        st.markdown('<div class="r-card"><h4>📝 Synthesis</h4>', unsafe_allow_html=True)
        st.markdown(cmp["overall_summary"])
        st.markdown("</div>", unsafe_allow_html=True)

    ca,cb = st.columns(2)
    with ca:
        themes = cmp.get("common_themes",[])
        if themes:
            st.markdown("#### 🔗 Common Themes")
            for t in themes:
                st.markdown(f'<div class="r-card" style="padding:10px 14px;"><span style="color:#0EA5E9;">◆</span> {t}</div>', unsafe_allow_html=True)
    with cb:
        diffs = cmp.get("key_differences",[])
        if diffs:
            st.markdown("#### ↔️ Key Differences")
            for d in diffs:
                st.markdown(f'<div class="r-card" style="padding:10px 14px;"><span style="color:#EC4899;">◆</span> {d}</div>', unsafe_allow_html=True)

    table = cmp.get("comparison_table",[])
    if table:
        st.markdown("#### 📊 Comparison Table")
        df = create_comparison_dataframe(cmp, st.session_state.analyses)
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            titles = [p.get("title","?")[:40] for p in st.session_state.analyses]
            st.download_button("📥 Download CSV", export_comparison_csv(cmp, st.session_state.analyses),
                               f"comparison_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv")

    ca2,cb2 = st.columns(2)
    with ca2:
        cons = cmp.get("consensus_findings",[])
        if cons:
            st.markdown("#### ✅ Consensus")
            for c in cons: st.success(c)
    with cb2:
        contra = cmp.get("contradictory_findings",[])
        if contra:
            st.markdown("#### ⚡ Contradictions")
            for c in contra: st.warning(c)


# ─── tab 4 — gaps ─────────────────────────────────────────────────────────────
def tab_gaps():
    st.markdown("### 🔍 Research Gap Analysis")

    if not st.session_state.analyses:
        st.info("📤 Upload papers first."); return

    _,col = st.columns([4,1])
    if col.button("🔄 Re-run"):
        with st.spinner("Finding gaps…"):
            gf = _gap_finder()
            if gf: st.session_state.gaps = gf.find_research_gaps(st.session_state.analyses)
        st.rerun()

    gaps = st.session_state.gaps
    if not gaps:
        st.info("Click **Re-run** to identify research gaps."); return

    ca,cb = st.columns(2)
    with ca: st.plotly_chart(plot_gap_categories(gaps), use_container_width=True)
    with cb:
        gl = gaps.get("research_gaps",[])
        if gl: st.plotly_chart(plot_research_gaps_severity(gl), use_container_width=True)

    gap_list = gaps.get("research_gaps",[])
    if gap_list:
        st.markdown("#### Identified Research Gaps")
        for g in gap_list:
            sev = g.get("severity","Medium")
            emo = {"High":"🔴","Medium":"🟡","Low":"🟢"}.get(sev,"🟡")
            badge_cls = {"High":"b-err","Medium":"b-warn","Low":"b-ok"}.get(sev,"b-warn")
            st.markdown(
                f'<div class="r-card gap-{sev}">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
                f'<b>{emo} {g.get("gap","?")}</b>'
                f'<span class="badge {badge_cls}">{sev}</span></div>'
                f'<div style="color:#64748B;font-size:.88rem;">{g.get("explanation","")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    sections = [
        ("💡 Unexplored Areas",              "unexplored_areas",                    "b-sec"),
        ("🧪 Missing Experiments",            "missing_experiments",                  "b-warn"),
        ("📊 Dataset Limitations",            "dataset_limitations",                  "b-warn"),
        ("⚖️ Scalability Issues",             "scalability_issues",                   "b-err"),
        ("❓ Open Research Questions",         "open_research_questions",              "b-pri"),
        ("🚀 Emerging Trends",                "emerging_trends",                      "b-ok"),
        ("🌐 Interdisciplinary Opportunities","interdisciplinary_opportunities",       "b-sec"),
        ("🔧 Technology Gaps",               "technology_gaps",                      "b-pri"),
    ]
    for title, key, badge_cls in sections:
        items = gaps.get(key,[])
        if items:
            with st.expander(f"{title} ({len(items)})"):
                for item in items:
                    st.markdown(f'<div class="r-card" style="padding:9px 14px;margin:4px 0;">'
                                f'<span class="badge {badge_cls}">•</span>&nbsp;{item}</div>',
                                unsafe_allow_html=True)


# ─── tab 5 — topics ───────────────────────────────────────────────────────────
def tab_topics():
    st.markdown("### 💡 Project & Thesis Suggestions")

    if not st.session_state.analyses:
        st.info("📤 Upload papers first."); return

    _,col = st.columns([4,1])
    if col.button("🔄 Regenerate"):
        with st.spinner("Generating…"):
            gf = _gap_finder()
            if gf:
                st.session_state.suggestions = gf.generate_topic_suggestions(
                    st.session_state.analyses, st.session_state.gaps)
        st.rerun()

    sug = st.session_state.suggestions
    if not sug:
        st.info("Click **Regenerate** to get suggestions."); return

    st.plotly_chart(plot_topic_suggestions_overview(sug), use_container_width=True)

    # FYP
    fyp = sug.get("final_year_project_topics",[])
    if fyp:
        st.markdown("#### 🎓 Final Year Project Topics")
        for p in fyp:
            d = p.get("difficulty","Intermediate")
            st.markdown(
                f'<div class="t-card">'
                f'<div class="t-title">{get_difficulty_badge(d)} {p.get("title","?")}</div>'
                f'<div style="margin:6px 0;">'
                f'<span class="badge b-pri">{d}</span>&nbsp;'
                f'<span class="badge b-sec">⏱ {p.get("estimated_duration","?")}</span></div>'
                f'<div style="font-size:.88rem;margin:7px 0;">{p.get("description","")}</div>'
                f'<div>{"".join(f"<span class=badge b-pri>{t}</span>&nbsp;" for t in p.get("technologies",[])[:5])}</div>'
                f'<div style="font-size:.8rem;color:#4F46E5;margin-top:6px;">🎯 {p.get("addresses_gap","")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Thesis
    thesis = sug.get("thesis_topics",[])
    if thesis:
        st.markdown("#### 📜 Thesis & Dissertation Topics")
        for t in thesis:
            lvl = t.get("type","Masters")
            bc  = "b-err" if lvl=="PhD" else "b-warn"
            st.markdown(
                f'<div class="t-card">'
                f'<div class="t-title">📜 {t.get("title","?")}</div>'
                f'<span class="badge {bc}">{lvl}</span>'
                f'<div style="font-size:.88rem;margin:8px 0;">{t.get("description","")}</div>'
                f'<div style="font-size:.82rem;color:#0EA5E9;">🔬 {t.get("methodology_suggestion","")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Research topics
    rtopics = sug.get("research_topics",[])
    if rtopics:
        st.markdown("#### 🔬 Research Topics")
        ca,cb = st.columns(2)
        for i,t in enumerate(rtopics):
            imp = t.get("potential_impact","Medium")
            bc  = {"High":"b-ok","Medium":"b-warn","Low":"b-err"}.get(imp,"b-warn")
            with (ca if i%2==0 else cb):
                st.markdown(
                    f'<div class="t-card">'
                    f'<div class="t-title">🔬 {t.get("title","?")}</div>'
                    f'<span class="badge {bc}">Impact: {imp}</span>'
                    f'<div style="font-size:.88rem;margin:7px 0;">{t.get("description","")}</div>'
                    f'<div style="font-size:.8rem;color:#10B981;">✨ {t.get("novelty","")}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    # Innovation
    innov = sug.get("innovation_ideas",[])
    if innov:
        st.markdown("#### 🚀 Innovation Ideas")
        for idea in innov:
            fs   = idea.get("feasibility","Medium")
            fcol = {"High":"#10B981","Medium":"#F59E0B","Low":"#EF4444"}.get(fs,"#F59E0B")
            st.markdown(
                f'<div class="r-card">'
                f'<div style="display:flex;justify-content:space-between;">'
                f'<b>💡 {idea.get("idea","?")}</b>'
                f'<span style="color:{fcol};font-weight:600;font-size:.82rem;">Feasibility: {fs}</span></div>'
                f'<div style="font-size:.88rem;color:#64748B;margin-top:6px;">{idea.get("description","")}</div>'
                f'<span class="badge b-sec" style="margin-top:6px;">📁 {idea.get("domain","?")}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # Lit review outline
    outline = sug.get("literature_review_outline",[])
    if outline:
        with st.expander("📚 Literature Review Structure"):
            for item in outline: st.markdown(f"- {item}")


# ─── tab 6 — export + bonus ───────────────────────────────────────────────────
def tab_export():
    st.markdown("### 📤 Export & Bonus Tools")

    if not st.session_state.analyses:
        st.info("📤 Upload papers first."); return

    # Export buttons
    st.markdown("#### 📥 Download Results")
    c1,c2,c3,c4 = st.columns(4)

    export_data = {
        "paper_summaries": st.session_state.analyses,
        "comparison":      st.session_state.comparison,
        "research_gaps":   st.session_state.gaps,
        "suggestions":     st.session_state.suggestions,
    }
    c1.download_button("📄 Full JSON",
        export_to_json(export_data),
        f"research_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", "application/json",
        use_container_width=True)
    c2.download_button("📊 Papers CSV",
        export_to_csv(st.session_state.analyses),
        f"papers_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv",
        use_container_width=True)
    c3.download_button("📝 Markdown Report",
        export_to_markdown(st.session_state.analyses, st.session_state.comparison,
                           st.session_state.gaps, st.session_state.suggestions).encode(),
        f"report_{datetime.now().strftime('%Y%m%d')}.md", "text/markdown",
        use_container_width=True)
    if st.session_state.comparison:
        c4.download_button("📋 Comparison CSV",
            export_comparison_csv(st.session_state.comparison, st.session_state.analyses),
            f"comparison_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv",
            use_container_width=True)

    st.divider()

    # Bonus tools
    st.markdown("#### 🎁 Bonus Tools")
    bt1,bt2,bt3,bt4,bt5 = st.tabs([
        "📚 Literature Review","🎤 Viva Questions",
        "📋 Research Proposal","🗺️ Roadmap","💬 AI Chatbot",
    ])

    with bt1:
        st.markdown("##### Auto-Generated Literature Review")
        if st.button("✍️ Generate", key="btn_lit"):
            az = _analyzer()
            if az:
                with st.spinner("Writing…"):
                    st.session_state.literature_review = az.generate_literature_review(
                        json.dumps(st.session_state.analyses, indent=2))
        if st.session_state.literature_review:
            st.markdown(st.session_state.literature_review)
            st.download_button("📥 Download (.md)",
                st.session_state.literature_review.encode(),
                f"lit_review_{datetime.now().strftime('%Y%m%d')}.md", "text/markdown")

    with bt2:
        st.markdown("##### Viva / Defense Questions")
        if st.button("🎤 Generate", key="btn_viva"):
            az = _analyzer()
            if az:
                with st.spinner("Preparing…"):
                    st.session_state.viva_questions = az.generate_viva_questions(
                        json.dumps(st.session_state.analyses, indent=2))
        viva = st.session_state.viva_questions
        if viva:
            for title, key in [
                ("💭 Conceptual","conceptual_questions"),
                ("🔬 Methodology","methodology_questions"),
                ("⚡ Critical","critical_questions"),
                ("🏭 Application","application_questions"),
                ("🚀 Future Work","future_work_questions"),
                ("📊 Comparison","comparison_questions"),
            ]:
                qs = viva.get(key,[])
                if qs:
                    with st.expander(f"{title} ({len(qs)})"):
                        for i,q in enumerate(qs,1): st.markdown(f"**Q{i}.** {q}")

    with bt3:
        st.markdown("##### Research Proposal Generator")
        topic = st.text_input("Research topic:", placeholder="e.g. Transformer-based Medical Image Segmentation")
        if st.button("📋 Generate Proposal", key="btn_prop") and topic:
            az = _analyzer()
            if az:
                with st.spinner("Drafting…"):
                    st.session_state.research_proposal = az.generate_research_proposal(
                        topic, json.dumps(st.session_state.analyses[:3], indent=2))
        if st.session_state.research_proposal:
            st.markdown(st.session_state.research_proposal)
            st.download_button("📥 Download (.md)",
                st.session_state.research_proposal.encode(),
                f"proposal_{datetime.now().strftime('%Y%m%d')}.md", "text/markdown")

    with bt4:
        st.markdown("##### Research Roadmap (12-18 months)")
        if st.button("🗺️ Generate Roadmap", key="btn_road"):
            gf = _gap_finder()
            if gf:
                with st.spinner("Planning…"):
                    st.session_state.roadmap = gf.generate_research_roadmap(
                        st.session_state.analyses, st.session_state.suggestions)
        if st.session_state.roadmap:
            st.markdown(st.session_state.roadmap)
            st.download_button("📥 Download (.md)",
                st.session_state.roadmap.encode(),
                f"roadmap_{datetime.now().strftime('%Y%m%d')}.md", "text/markdown")

    with bt5:
        st.markdown("##### 💬 Research Assistant Chatbot")
        st.markdown("*Ask questions about your uploaded papers*")
        for msg in st.session_state.chat_history:
            cls = "chat-user" if msg["role"]=="user" else "chat-bot"
            lbl = "You" if msg["role"]=="user" else "🤖 ResearchAI"
            st.markdown(f'<div class="{cls}"><b>{lbl}:</b> {msg["content"]}</div>',
                        unsafe_allow_html=True)

        ci,cs = st.columns([5,1])
        with ci:
            user_q = st.text_input("Message:", placeholder="What are the main methodologies used?",
                                   label_visibility="collapsed", key="chat_q")
        with cs:
            send = st.button("Send", key="chat_send", use_container_width=True)

        if send and user_q:
            az = _analyzer()
            if az:
                st.session_state.chat_history.append({"role":"user","content":user_q})
                with st.spinner("Thinking…"):
                    resp = az.chat_about_papers(user_q,
                        json.dumps(st.session_state.analyses,indent=2),
                        st.session_state.chat_history)
                st.session_state.chat_history.append({"role":"assistant","content":resp})
                st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️ Clear chat", key="clear_chat"):
                st.session_state.chat_history = []
                st.rerun()


# ─── main ─────────────────────────────────────────────────────────────────────
def main():
    sidebar()
    tabs = st.tabs([
        "📤 Upload & Analyze",
        "📊 Dashboard",
        "🔄 Compare Papers",
        "🔍 Research Gaps",
        "💡 Topics & Thesis",
        "📤 Export & Tools",
    ])
    with tabs[0]: tab_upload()
    with tabs[1]: tab_dashboard()
    with tabs[2]: tab_comparison()
    with tabs[3]: tab_gaps()
    with tabs[4]: tab_topics()
    with tabs[5]: tab_export()


if __name__ == "__main__":
    main()
