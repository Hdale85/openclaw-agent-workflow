"""
OpenClaw Multi-Agent Research & Content Workflow
=================================================
Example of a coordinated agent pipeline built on OpenClaw.

This workflow demonstrates:
- Spawning specialized sub-agents for discrete tasks
- Passing context between agents sequentially
- Using the browser tool for live research
- Structured output for downstream use

Pipeline:
  1. Research Agent  — gathers information on a topic via web search + browser
  2. Summary Agent   — condenses research into key points
  3. Content Agent   — generates a structured content brief from the summary

Usage:
    Configure OpenClaw with your API keys, then run:
        python workflow.py --topic "your topic here" --output brief.md

This is a reference implementation. In production this runs via OpenClaw's
sessions_spawn API with each agent in an isolated session.
"""

import argparse
import json
import textwrap
from datetime import datetime
from pathlib import Path


# ── Agent Prompts ─────────────────────────────────────────────────────────────

RESEARCH_PROMPT = """
You are a research agent. Your job is to gather comprehensive, factual information
on the given topic using web search and browser tools.

For each search:
- Find at least 5 credible sources
- Extract key facts, statistics, and quotes
- Note publication dates (prefer sources from the last 12 months)
- Identify the main themes and subtopics

Return your findings as structured JSON:
{{
  "topic": "...",
  "sources": [{{"title": "...", "url": "...", "key_points": ["..."]}}],
  "themes": ["..."],
  "stats": ["..."],
  "gaps": ["..."]
}}

Topic: {topic}
"""

SUMMARY_PROMPT = """
You are a synthesis agent. Given research findings, your job is to distill them
into a clear, accurate summary.

Rules:
- Stick to what the research actually says — no invention
- Highlight the most important 5-7 points
- Flag any contradictions or gaps in the research
- Keep the summary under 400 words

Research input:
{research}
"""

CONTENT_PROMPT = """
You are a content strategy agent. Given a research summary, create a structured
content brief for a webpage or article.

The brief should include:
- Recommended title (SEO-aware)
- Meta description (150-160 chars)
- H1 and suggested H2 subheadings
- Key messages for each section
- Suggested word count per section
- Internal linking suggestions
- Call to action recommendation

Format as clean markdown.

Summary input:
{summary}

Target audience: {audience}
Content goal: {goal}
"""


# ── Workflow Orchestrator ─────────────────────────────────────────────────────

class AgentWorkflow:
    """
    Orchestrates a three-stage research → summary → content pipeline.
    
    In a live OpenClaw deployment, each stage runs as an isolated sub-agent
    via sessions_spawn(). This class shows the logic and data flow.
    """

    def __init__(self, topic: str, audience: str = "general", goal: str = "inform"):
        self.topic    = topic
        self.audience = audience
        self.goal     = goal
        self.results  = {}

    def run_research_stage(self) -> dict:
        """Stage 1: Research agent gathers raw information."""
        print(f"[1/3] Research agent running on: {self.topic}")
        # In production: sessions_spawn(task=RESEARCH_PROMPT.format(topic=self.topic))
        # Returns structured JSON with sources, themes, stats
        prompt = RESEARCH_PROMPT.format(topic=self.topic)
        self.results["research_prompt"] = prompt
        self.results["stage"] = "research"
        return {"status": "complete", "prompt": prompt}

    def run_summary_stage(self, research_output: str) -> dict:
        """Stage 2: Summary agent condenses research findings."""
        print(f"[2/3] Summary agent processing research output...")
        prompt = SUMMARY_PROMPT.format(research=research_output)
        self.results["summary_prompt"] = prompt
        self.results["stage"] = "summary"
        return {"status": "complete", "prompt": prompt}

    def run_content_stage(self, summary_output: str) -> dict:
        """Stage 3: Content agent generates structured brief."""
        print(f"[3/3] Content agent generating brief...")
        prompt = CONTENT_PROMPT.format(
            summary=summary_output,
            audience=self.audience,
            goal=self.goal,
        )
        self.results["content_prompt"] = prompt
        self.results["stage"] = "content"
        return {"status": "complete", "prompt": prompt}

    def export(self, output_path: str) -> None:
        """Export workflow results and prompts to markdown."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        lines = [
            f"# Agent Workflow: {self.topic}",
            f"Generated: {ts}",
            f"Audience: {self.audience} | Goal: {self.goal}",
            "",
            "---",
            "",
            "## Stage 1 — Research Agent Prompt",
            "```",
            self.results.get("research_prompt", ""),
            "```",
            "",
            "## Stage 2 — Summary Agent Prompt",
            "```",
            self.results.get("summary_prompt", ""),
            "```",
            "",
            "## Stage 3 — Content Agent Prompt",
            "```",
            self.results.get("content_prompt", ""),
            "```",
        ]
        Path(output_path).write_text("\n".join(lines))
        print(f"\n[OK] Workflow exported → {output_path}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="OpenClaw multi-agent research workflow")
    parser.add_argument("--topic",    required=True,          help="Research topic")
    parser.add_argument("--audience", default="general",      help="Target audience")
    parser.add_argument("--goal",     default="inform",       help="Content goal (inform/convert/engage)")
    parser.add_argument("--output",   default="brief.md",     help="Output file path")
    args = parser.parse_args()

    print(f"\nOpenClaw Agent Workflow")
    print(f"{'='*40}")
    print(f"Topic:    {args.topic}")
    print(f"Audience: {args.audience}")
    print(f"Goal:     {args.goal}")
    print(f"{'='*40}\n")

    workflow = AgentWorkflow(args.topic, args.audience, args.goal)

    # Run pipeline stages
    workflow.run_research_stage()
    workflow.run_summary_stage("[research output passed from stage 1]")
    workflow.run_content_stage("[summary output passed from stage 2]")

    # Export
    workflow.export(args.output)
    print("\nTo run this in a live OpenClaw deployment:")
    print("  1. Configure OpenClaw with your LLM API key")
    print("  2. Each stage spawns as an isolated sub-agent via sessions_spawn()")
    print("  3. Outputs chain automatically between stages\n")


if __name__ == "__main__":
    main()
