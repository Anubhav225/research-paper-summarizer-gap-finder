"""
paper_analyzer.py  –  Groq API calls for analyzing individual research papers.
Uses llama-3.3-70b-versatile (free, fast, high quality).
"""
import json, logging, time
from groq import Groq
from prompts import (
    get_paper_analysis_prompt, get_literature_review_prompt,
    get_viva_questions_prompt, get_research_proposal_prompt, get_chatbot_prompt,
)
from pdf_processor import truncate_text_for_api

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL    = "llama-3.3-70b-versatile"
MAX_TOKENS = 4096
RETRIES    = 3
DELAY      = 2


class PaperAnalyzer:
    """Analyzes research papers via Groq (free tier)."""

    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        logger.info(f"PaperAnalyzer ready — model: {MODEL}")

    # ── internal helpers ──────────────────────────────────────────────────────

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
                err = str(e).lower()
                wait = DELAY * (attempt + 1) * (3 if "rate" in err or "429" in err else 1)
                logger.warning(f"Groq attempt {attempt+1} failed ({e}). Waiting {wait}s…")
                if attempt == RETRIES - 1:
                    raise
                time.sleep(wait)

    def _parse_json(self, raw: str, fallback: dict) -> dict:
        text = raw.strip()
        # Strip markdown fences if present
        for fence in ("```json", "```"):
            if text.startswith(fence):
                text = text[len(fence):]
                break
        if text.endswith("```"):
            text = text[:-3]
        # Find outermost JSON object
        s, e = text.find("{"), text.rfind("}")
        if s != -1 and e != -1:
            text = text[s:e+1]
        try:
            return json.loads(text.strip())
        except json.JSONDecodeError as ex:
            logger.error(f"JSON parse error: {ex}")
            return fallback

    # ── public methods ────────────────────────────────────────────────────────

    def analyze_paper(self, text: str, filename: str) -> dict:
        """Analyze one PDF and return structured dict."""
        fallback = {
            "title": filename.replace(".pdf","").replace("_"," ").title(),
            "authors": ["Unknown"], "year": "Unknown", "domain": "Unknown",
            "abstract_summary": "N/A", "problem_statement": "N/A",
            "methodology": "N/A", "key_findings": ["N/A"],
            "results": "N/A", "datasets_used": [], "technologies_used": [],
            "limitations": ["N/A"], "future_work": [], "keywords": [],
            "paper_type": "Research Paper", "contributions": [],
        }
        try:
            prompt   = get_paper_analysis_prompt(truncate_text_for_api(text), filename)
            raw      = self._call(prompt)
            result   = self._parse_json(raw, fallback)
            for k in fallback:
                result.setdefault(k, fallback[k])
            result["filename"]        = filename
            result["text_length"]     = len(text)
            result["analysis_status"] = "success"
            logger.info(f"Analyzed: {result.get('title', filename)}")
            return result
        except Exception as e:
            logger.error(f"analyze_paper failed for {filename}: {e}")
            return {**fallback, "filename": filename, "analysis_status": "error", "error_message": str(e)}

    def generate_literature_review(self, papers_json: str) -> str:
        try:
            return self._call(get_literature_review_prompt(papers_json[:6000]), max_tokens=3000)
        except Exception as e:
            return f"**Error:** {e}"

    def generate_viva_questions(self, papers_json: str) -> dict:
        fallback = {k: [] for k in [
            "conceptual_questions","methodology_questions","critical_questions",
            "application_questions","future_work_questions","comparison_questions"]}
        try:
            raw = self._call(get_viva_questions_prompt(papers_json[:5000]))
            return self._parse_json(raw, fallback)
        except Exception as e:
            logger.error(e); return fallback

    def generate_research_proposal(self, topic: str, papers_json: str) -> str:
        try:
            return self._call(get_research_proposal_prompt(topic, papers_json[:4000]), max_tokens=3000)
        except Exception as e:
            return f"**Error:** {e}"

    def chat_about_papers(self, question: str, papers_json: str, history: list) -> str:
        hist = "".join(f"{m['role'].upper()}: {m['content']}\n" for m in history[-6:])
        try:
            return self._call(get_chatbot_prompt(question, papers_json[:4000], hist), max_tokens=1500)
        except Exception as e:
            return f"Error: {e}"

    def extract_citations(self, text: str) -> list:
        low = text.lower()
        idx = max(low.rfind(p) for p in ["references","bibliography","works cited"])
        if idx == -1:
            return ["No references section found."]
        prompt = (
            f"Extract all bibliographic references from the text below.\n"
            f"Return ONLY a JSON array of strings, one citation per element. No markdown.\n\n"
            f"TEXT:\n{text[idx:idx+5000]}"
        )
        try:
            raw = self._call(prompt, max_tokens=2000)
            cleaned = raw.strip().strip("```json").strip("```").strip()
            data = json.loads(cleaned)
            return data if isinstance(data, list) else []
        except Exception as e:
            return [f"Extraction failed: {e}"]
