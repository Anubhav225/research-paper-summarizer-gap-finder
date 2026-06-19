"""
prompts.py  –  All LLM prompts for ResearchAI.
Every prompt instructs the model to return strict JSON (no markdown wrapper).
"""


def get_paper_analysis_prompt(text: str, filename: str) -> str:
    return f"""You are an expert academic reviewer and research analyst.
Analyze the research paper below and return ONLY a valid JSON object — no explanation, no markdown fences.

PAPER: {filename}
CONTENT:
{text}

Return exactly this JSON structure:
{{
  "title": "Full paper title",
  "authors": ["Author One", "Author Two"],
  "year": "2024",
  "domain": "e.g. Machine Learning / NLP / Computer Vision",
  "abstract_summary": "3-4 sentence summary of abstract",
  "problem_statement": "Core problem addressed (2-3 sentences)",
  "methodology": "Research approach and techniques (3-5 sentences)",
  "key_findings": ["Finding 1", "Finding 2", "Finding 3"],
  "results": "Quantitative and qualitative results (2-3 sentences)",
  "datasets_used": ["Dataset1", "Dataset2"],
  "technologies_used": ["PyTorch", "BERT", "etc"],
  "limitations": ["Limitation 1", "Limitation 2"],
  "future_work": ["Direction 1", "Direction 2"],
  "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "paper_type": "Research Paper / Survey / Technical Report / Conference Paper",
  "contributions": ["Contribution 1", "Contribution 2"]
}}"""


def get_comparative_analysis_prompt(papers_text: str) -> str:
    return f"""You are a senior research analyst. Compare the following research papers.
Return ONLY a valid JSON object — no markdown, no explanation.

PAPERS:
{papers_text}

Return exactly:
{{
  "comparison_table": [
    {{"aspect": "Research Objective", "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}},
    {{"aspect": "Methodology",        "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}},
    {{"aspect": "Dataset Used",       "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}},
    {{"aspect": "Key Results",        "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}},
    {{"aspect": "Technologies",       "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}},
    {{"aspect": "Limitations",        "papers": {{"Paper Title 1": "...", "Paper Title 2": "..."}}}}
  ],
  "common_themes": ["Theme 1", "Theme 2", "Theme 3"],
  "key_differences": ["Difference 1", "Difference 2"],
  "consensus_findings": ["Agreed finding 1"],
  "contradictory_findings": ["Contradiction 1 if any"],
  "overall_summary": "4-5 sentence synthesis of all papers"
}}"""


def get_gap_finder_prompt(papers_text: str) -> str:
    return f"""You are a research gap analyst. Identify gaps and unexplored areas in these papers.
Return ONLY a valid JSON object — no markdown, no explanation.

PAPERS:
{papers_text}

Return exactly:
{{
  "research_gaps": [
    {{"gap": "Gap description", "severity": "High", "explanation": "Why it matters"}}
  ],
  "unexplored_areas": ["Area 1", "Area 2"],
  "missing_experiments": ["Missing experiment 1"],
  "dataset_limitations": ["Limitation 1"],
  "scalability_issues": ["Issue 1"],
  "practical_implementation_challenges": ["Challenge 1"],
  "open_research_questions": ["Question 1?", "Question 2?"],
  "emerging_trends": ["Trend 1"],
  "interdisciplinary_opportunities": ["Opportunity 1"],
  "technology_gaps": ["Gap 1"]
}}"""


def get_topic_suggestions_prompt(papers_text: str, gaps_text: str) -> str:
    return f"""You are an academic supervisor generating research topics based on paper analyses and gaps.
Return ONLY a valid JSON object — no markdown, no explanation.

PAPERS:
{papers_text}

GAPS:
{gaps_text}

Return exactly:
{{
  "final_year_project_topics": [
    {{
      "title": "Project Title",
      "description": "What the project involves",
      "difficulty": "Intermediate",
      "estimated_duration": "4-6 months",
      "technologies": ["Tech1", "Tech2"],
      "addresses_gap": "Which gap it addresses"
    }}
  ],
  "thesis_topics": [
    {{
      "title": "Thesis Title",
      "description": "Research direction",
      "type": "Masters",
      "research_questions": ["Question 1?"],
      "methodology_suggestion": "Suggested approach",
      "addresses_gap": "Which gap"
    }}
  ],
  "research_topics": [
    {{"title": "Topic", "description": "Details", "novelty": "What's new", "potential_impact": "High"}}
  ],
  "innovation_ideas": [
    {{"idea": "Idea title", "description": "Application", "feasibility": "High", "domain": "Domain"}}
  ],
  "future_research_directions": ["Direction 1", "Direction 2"],
  "literature_review_outline": ["Section 1: Introduction", "Section 2: Background", "Section 3: Methods", "Section 4: Gaps", "Section 5: Future Work"]
}}"""


def get_literature_review_prompt(papers_text: str) -> str:
    return f"""You are an academic writer. Write a formal literature review (800-1000 words) based on the papers below.

PAPERS:
{papers_text}

Structure the review with these headings (use ## for headings):
## 1. Introduction
## 2. Thematic Overview
## 3. Methodology Comparison
## 4. Key Findings and Consensus
## 5. Research Gaps and Limitations
## 6. Conclusion and Future Directions

Use formal academic language. Cite papers as [Author, Year]. Return plain markdown text only."""


def get_viva_questions_prompt(papers_text: str) -> str:
    return f"""You are an academic examiner. Generate viva voce questions based on these research papers.
Return ONLY a valid JSON object — no markdown, no explanation.

PAPERS:
{papers_text}

Return exactly:
{{
  "conceptual_questions": ["Q1?", "Q2?"],
  "methodology_questions": ["Q1?", "Q2?"],
  "critical_questions": ["Q1?", "Q2?"],
  "application_questions": ["Q1?", "Q2?"],
  "future_work_questions": ["Q1?", "Q2?"],
  "comparison_questions": ["Q1?", "Q2?"]
}}"""


def get_research_proposal_prompt(topic: str, papers_text: str) -> str:
    return f"""You are a research proposal expert. Write a formal research proposal for the given topic.

TOPIC: {topic}

RELATED PAPERS:
{papers_text}

Write a structured proposal with these sections (use ## for headings):
## Title
## Abstract (150 words)
## Introduction and Background
## Problem Statement
## Research Objectives
## Research Questions
## Proposed Methodology
## Expected Outcomes
## Timeline
## References

Use formal academic language. Return plain markdown only."""


def get_chatbot_prompt(question: str, papers_text: str, history: str) -> str:
    return f"""You are a helpful research assistant who has read and analyzed the uploaded research papers.
Answer questions accurately based on the paper content. Be concise and helpful.

PAPERS ANALYZED:
{papers_text}

CONVERSATION HISTORY:
{history}

USER QUESTION: {question}

Provide a clear, accurate answer based on the papers. If something is not in the papers, say so politely."""
