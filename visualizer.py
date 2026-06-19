"""
visualizer.py  –  All Plotly charts for ResearchAI (light theme).
"""
import plotly.graph_objects as go
import plotly.express as px

# Light theme palette
P = {
    "primary":   "#4F46E5",
    "secondary": "#0EA5E9",
    "accent":    "#EC4899",
    "success":   "#10B981",
    "warning":   "#F59E0B",
    "danger":    "#EF4444",
    "bg":        "#FFFFFF",
    "surface":   "#F8FAFC",
    "border":    "#E2E8F0",
    "text":      "#1E293B",
    "muted":     "#64748B",
}

PALETTE = ["#4F46E5","#0EA5E9","#EC4899","#10B981","#F59E0B",
           "#8B5CF6","#06B6D4","#F97316","#84CC16","#EF4444"]

LAYOUT = dict(
    paper_bgcolor=P["bg"],
    plot_bgcolor=P["surface"],
    font=dict(color=P["text"], family="Inter, sans-serif", size=12),
    margin=dict(l=40, r=40, t=55, b=40),
)


def _empty(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False,
                       font=dict(color=P["muted"], size=14))
    fig.update_layout(**LAYOUT, height=280,
                      xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


def plot_keyword_frequency(kw_counts: dict, top_n: int = 18) -> go.Figure:
    if not kw_counts:
        return _empty("No keywords found")
    top = dict(list(kw_counts.items())[:top_n])
    kws, vals = list(top.keys()), list(top.values())
    maxv = max(vals)
    colors = [f"rgba(79,70,229,{0.35 + 0.65*(v/maxv):.2f})" for v in vals]
    fig = go.Figure(go.Bar(
        x=vals, y=kws, orientation="h",
        marker=dict(color=colors, line=dict(color=P["primary"], width=0.5)),
        text=vals, textposition="outside",
        hovertemplate="<b>%{y}</b><br>Count: %{x}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Keyword Frequency",
                      height=max(380, len(kws)*26 + 80),
                      xaxis=dict(gridcolor=P["border"]),
                      yaxis=dict(gridcolor=P["border"]))
    return fig


def plot_domain_distribution(domain_counts: dict) -> go.Figure:
    if not domain_counts:
        return _empty("No domain data")
    fig = go.Figure(go.Pie(
        labels=list(domain_counts.keys()),
        values=list(domain_counts.values()),
        hole=0.5,
        marker=dict(colors=PALETTE[:len(domain_counts)],
                    line=dict(color="#fff", width=2)),
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Papers: %{value}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Research Domain Distribution",
                      height=360, showlegend=True,
                      legend=dict(orientation="v", x=1.02, y=0.5))
    return fig


def plot_findings_overview(analyses: list) -> go.Figure:
    if not analyses:
        return _empty("No data yet")
    titles = [p.get("title","?")[:30] for p in analyses]
    cats = {
        "Key Findings":  [len(p.get("key_findings",[])) for p in analyses],
        "Technologies":  [len(p.get("technologies_used",[])) for p in analyses],
        "Limitations":   [len(p.get("limitations",[])) for p in analyses],
        "Future Work":   [len(p.get("future_work",[])) for p in analyses],
    }
    fig = go.Figure()
    for i,(name,vals) in enumerate(cats.items()):
        fig.add_trace(go.Bar(name=name, x=titles, y=vals,
                             marker_color=PALETTE[i],
                             hovertemplate=f"<b>%{{x}}</b><br>{name}: %{{y}}<extra></extra>"))
    fig.update_layout(**LAYOUT, barmode="group", title="Paper Content Overview",
                      height=360, xaxis=dict(tickangle=-20, gridcolor=P["border"]),
                      yaxis=dict(gridcolor=P["border"]), legend=dict(orientation="h", y=-0.25))
    return fig


def plot_technology_heatmap(analyses: list) -> go.Figure:
    if not analyses:
        return _empty("No data yet")
    all_techs = sorted({t.strip() for p in analyses for t in p.get("technologies_used",[])})
    if not all_techs:
        return _empty("No technologies found")
    paper_labels = [p.get("title","?")[:35] for p in analyses]
    matrix = [[1 if t in [x.strip() for x in p.get("technologies_used",[])] else 0
               for t in all_techs] for p in analyses]
    fig = go.Figure(go.Heatmap(
        z=matrix, x=all_techs, y=paper_labels,
        colorscale=[[0,"#F1F5F9"],[1,P["primary"]]],
        showscale=False,
        hovertemplate="Paper: %{y}<br>Tech: %{x}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Technology Usage Heatmap",
                      height=max(320, len(analyses)*55+100),
                      xaxis=dict(tickangle=-45))
    return fig


def plot_year_distribution(analyses: list) -> go.Figure:
    years = []
    for p in analyses:
        try:
            y = int(str(p.get("year","0"))[:4])
            if 1990 <= y <= 2030:
                years.append(y)
        except Exception:
            pass
    if not years:
        return _empty("No publication years found")
    year_counts = {}
    for y in years:
        year_counts[y] = year_counts.get(y, 0) + 1
    sx = sorted(year_counts); sy = [year_counts[y] for y in sx]
    fig = go.Figure(go.Scatter(
        x=sx, y=sy, mode="lines+markers",
        line=dict(color=P["primary"], width=3),
        marker=dict(color=P["accent"], size=10, line=dict(color=P["primary"],width=2)),
        fill="tozeroy", fillcolor="rgba(79,70,229,0.1)",
        hovertemplate="Year: %{x}<br>Papers: %{y}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Publication Timeline", height=320,
                      xaxis=dict(tickformat="d", gridcolor=P["border"]),
                      yaxis=dict(gridcolor=P["border"]))
    return fig


def plot_research_gaps_severity(gaps: list) -> go.Figure:
    if not gaps:
        return _empty("No gaps identified yet")
    smap  = {"High":3,"Medium":2,"Low":1}
    cmap  = {"High":P["danger"],"Medium":P["warning"],"Low":P["success"]}
    names = [g.get("gap","?")[:55] for g in gaps]
    vals  = [smap.get(g.get("severity","Medium"),2) for g in gaps]
    cols  = [cmap.get(g.get("severity","Medium"),P["warning"]) for g in gaps]
    sevs  = [g.get("severity","Medium") for g in gaps]
    fig   = go.Figure(go.Bar(
        y=names, x=vals, orientation="h",
        marker=dict(color=cols, line=dict(color="rgba(0,0,0,0.08)",width=1)),
        text=sevs, textposition="outside",
        hovertemplate="<b>%{y}</b><br>Severity: %{text}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Research Gap Severity",
                      height=max(300, len(gaps)*38+80),
                      xaxis=dict(tickvals=[1,2,3], ticktext=["Low","Medium","High"],
                                 gridcolor=P["border"]))
    return fig


def plot_paper_comparison_radar(analyses: list) -> go.Figure:
    if len(analyses) < 2:
        return _empty("Need ≥ 2 papers for radar chart")
    dims = ["Keywords","Technologies","Datasets","Limitations","Findings","Future Work"]
    getters = ["keywords","technologies_used","datasets_used","limitations","key_findings","future_work"]
    maxv = [max(len(p.get(g,[])) for p in analyses) or 1 for g in getters]
    fig  = go.Figure()
    for i,p in enumerate(analyses[:5]):
        vals = [round(min(10, len(p.get(g,[]))/m*10),1) for g,m in zip(getters,maxv)]
        vals.append(vals[0])
        fig.add_trace(go.Scatterpolar(
            r=vals, theta=dims+[dims[0]],
            fill="toself", name=p.get("title","?")[:28],
            fillcolor=f"rgba({_hex_rgb(PALETTE[i%len(PALETTE)])},0.15)",
            line=dict(color=PALETTE[i%len(PALETTE)], width=2),
        ))
    fig.update_layout(**LAYOUT, title="Paper Richness Radar",
                      polar=dict(bgcolor=P["surface"],
                                 radialaxis=dict(visible=True, range=[0,10], gridcolor=P["border"]),
                                 angularaxis=dict(gridcolor=P["border"])),
                      showlegend=True, height=460)
    return fig


def plot_gap_categories(gaps_data: dict) -> go.Figure:
    cats = {
        "Research Gaps":        len(gaps_data.get("research_gaps",[])),
        "Unexplored Areas":     len(gaps_data.get("unexplored_areas",[])),
        "Missing Experiments":  len(gaps_data.get("missing_experiments",[])),
        "Dataset Limits":       len(gaps_data.get("dataset_limitations",[])),
        "Scalability Issues":   len(gaps_data.get("scalability_issues",[])),
        "Open Questions":       len(gaps_data.get("open_research_questions",[])),
        "Emerging Trends":      len(gaps_data.get("emerging_trends",[])),
    }
    cats = {k:v for k,v in cats.items() if v > 0}
    if not cats:
        return _empty("No gap data available")
    fig = go.Figure(go.Bar(
        x=list(cats.keys()), y=list(cats.values()),
        marker=dict(color=PALETTE[:len(cats)], line=dict(color="rgba(0,0,0,0.08)",width=1)),
        text=list(cats.values()), textposition="outside",
        hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Gap Analysis Overview", height=360,
                      xaxis=dict(tickangle=-20, gridcolor=P["border"]),
                      yaxis=dict(gridcolor=P["border"]))
    return fig


def plot_topic_suggestions_overview(suggestions: dict) -> go.Figure:
    cats = {
        "FYP Topics":       len(suggestions.get("final_year_project_topics",[])),
        "Thesis Topics":    len(suggestions.get("thesis_topics",[])),
        "Research Topics":  len(suggestions.get("research_topics",[])),
        "Innovation Ideas": len(suggestions.get("innovation_ideas",[])),
        "Future Dirs":      len(suggestions.get("future_research_directions",[])),
    }
    cats = {k:v for k,v in cats.items() if v > 0}
    if not cats:
        return _empty("No suggestions yet")
    fig = go.Figure(go.Pie(
        labels=list(cats.keys()), values=list(cats.values()),
        hole=0.4,
        marker=dict(colors=PALETTE[:len(cats)], line=dict(color="#fff",width=2)),
        textinfo="label+value",
        hovertemplate="<b>%{label}</b>: %{value}<extra></extra>",
    ))
    fig.update_layout(**LAYOUT, title="Topic Suggestions Breakdown",
                      height=360, showlegend=False)
    return fig


def _hex_rgb(h: str) -> str:
    h = h.lstrip("#")
    try:
        return ",".join(str(int(h[i:i+2],16)) for i in (0,2,4))
    except Exception:
        return "79,70,229"
