"""
gap_finder.py  –  Comparative analysis, gap identification, topic suggestions via Groq.
"""
import json, logging, time
from groq import Groq
from prompts import (
    get_comparative_analysis_prompt, get_gap_finder_prompt, get_topic_suggestions_prompt,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL    = "llama-3.3-70b-versatile"
MAX_TOKENS = 4096
RETRIES    = 3
DELAY      = 2


class GapFinder:
    """Multi-paper analysis via Groq (free tier)."""

    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        logger.info("GapFinder ready")

    # ── helpers ───────────────────────────────────────────────────────────────

    def _call(self, prompt: str, max_tokens: int = MAX_TOKENS) -> str:
        for attempt in range(RETRIES):
            try:
                resp = self.client.chat.completions.create(
                    model=MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=0.3,
                )
                return resp.choices[0].message.content
            except Exception as e:
                wait = DELAY * (attempt + 1)
                logger.warning(f"Groq attempt {attempt+1}: {e}. Waiting {wait}s…")
                if attempt == RETRIES - 1:
                    raise
                time.sleep(wait)

    def _parse_json(self, raw: str, fallback: dict) -> dict:
        text = raw.strip()
        for fence in ("```json", "```"):
            if text.startswith(fence):
                text = text[len(fence):]
                break
        if text.endswith("```"):
            text = text[:-3]
        s, e = text.find("{"), text.rfind("}")
        if s != -1 and e != -1:
            text = text[s:e+1]
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError as ex:
            logger.error(f"JSON parse error: {ex}")
            return fallback

    def _papers_summary(self, analyses: list) -> str:
        parts = []
        for i, p in enumerate(analyses, 1):
            parts.append(
                f"--- PAPER {i} ---\n"
                f"Title: {p.get('title','Unknown')}\n"
                f"Authors: {', '.join(p.get('authors',['Unknown']))}\n"
                f"Year: {p.get('year','Unknown')}\n"
                f"Domain: {p.get('domain','Unknown')}\n"
                f"Problem: {p.get('problem_statement','N/A')}\n"
                f"Methodology: {p.get('methodology','N/A')}\n"
                f"Key Findings: {'; '.join(p.get('key_findings',[])[:3])}\n"
                f"Results: {p.get('results','N/A')}\n"
                f"Limitations: {'; '.join(p.get('limitations',[])[:3])}\n"
                f"Technologies: {', '.join(p.get('technologies_used',[]))}\n"
                f"Datasets: {', '.join(p.get('datasets_used',[]))}\n"
            )
        full = "\n".join(parts)
        return full[:7000] + "\n[...truncated...]" if len(full) > 7000 else full

    # ── public methods ────────────────────────────────────────────────────────

    def run_comparative_analysis(self, analyses: list) -> dict:
        if len(analyses) < 2:
            return {
                "comparison_table": [], "common_themes": [], "key_differences": [],
                "consensus_findings": [], "contradictory_findings": [],
                "overall_summary": "Need at least 2 papers for comparison."
            }
        fallback = {
            "comparison_table": [], "common_themes": ["Unable to identify"],
            "key_differences": ["Analysis unavailable"], "consensus_findings": [],
            "contradictory_findings": [], "overall_summary": "Analysis could not be completed."
        }
        try:
            raw = self._call(get_comparative_analysis_prompt(self._papers_summary(analyses)))
            return self._parse_json(raw, fallback)
        except Exception as e:
            logger.error(e); return {**fallback, "error": str(e)}

    def find_research_gaps(self, analyses: list) -> dict:
        fallback = {k: [] for k in [
            "research_gaps","unexplored_areas","missing_experiments","dataset_limitations",
            "scalability_issues","practical_implementation_challenges",
            "open_research_questions","emerging_trends","interdisciplinary_opportunities","technology_gaps"
        ]}
        try:
            raw = self._call(get_gap_finder_prompt(self._papers_summary(analyses)))
            return self._parse_json(raw, fallback)
        except Exception as e:
            logger.error(e); return {**fallback, "error": str(e)}

    def generate_topic_suggestions(self, analyses: list, gaps: dict) -> dict:
        fallback = {k: [] for k in [
            "final_year_project_topics","thesis_topics","research_topics",
            "innovation_ideas","future_research_directions","literature_review_outline"
        ]}
        try:
            raw = self._call(
                get_topic_suggestions_prompt(
                    self._papers_summary(analyses),
                    json.dumps(gaps, indent=2)[:3000]
                )
            )
            return self._parse_json(raw, fallback)
        except Exception as e:
            logger.error(e); return {**fallback, "error": str(e)}

    def generate_research_roadmap(self, analyses: list, suggestions: dict) -> str:
        topics = json.dumps(suggestions.get("thesis_topics", [])[:3], indent=2)
        prompt = (
            f"Create a 12-18 month research roadmap for a student based on these papers and topics.\n\n"
            f"PAPERS:\n{self._papers_summary(analyses)[:3500]}\n\n"
            f"TOPICS:\n{topics}\n\n"
            f"Structure as:\n"
            f"## Phase 1: Foundation (Months 1-3)\n"
            f"## Phase 2: Exploration (Months 4-6)\n"
            f"## Phase 3: Experimentation (Months 7-10)\n"
            f"## Phase 4: Writing & Submission (Months 11-18)\n\n"
            f"For each phase: Goals, Tasks, Milestones, Deliverables. Return markdown only."
        )
        try:
            return self._call(prompt, max_tokens=2500)
        except Exception as e:
            return f"**Error:** {e}"

    def get_all_keywords(self, analyses: list) -> dict:
        counts = {}
        for p in analyses:
            for kw in p.get("keywords", []):
                k = kw.lower().strip()
                if len(k) > 2:
                    counts[k] = counts.get(k, 0) + 1
        return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))

    def get_domain_distribution(self, analyses: list) -> dict:
        counts = {}
        for p in analyses:
            d = p.get("domain", "Unknown")
            counts[d] = counts.get(d, 0) + 1
        return counts
