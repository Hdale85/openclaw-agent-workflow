# OpenClaw Multi-Agent Research & Content Workflow

A reference implementation of a coordinated AI agent pipeline built on OpenClaw. Demonstrates how to orchestrate multiple specialized sub-agents that hand off context between stages to complete complex tasks.

## What This Does

Runs a three-stage pipeline:

1. **Research Agent** — uses OpenClaw's browser and web fetch tools to gather information on any topic from live sources
2. **Summary Agent** — condenses the research into structured key points, flags gaps and contradictions  
3. **Content Agent** — generates a full content brief (headings, key messages, word counts, CTAs) ready for a copywriter or further agent processing

Each agent runs in an isolated session via OpenClaw's `sessions_spawn()` API and passes its structured output to the next stage automatically.

## Architecture

```
User Input (topic)
       │
       ▼
┌─────────────────┐
│  Research Agent  │  ← browser tool, web_fetch, structured JSON output
└────────┬────────┘
         │ research findings
         ▼
┌─────────────────┐
│  Summary Agent   │  ← condenses to key points, flags gaps
└────────┬────────┘
         │ summary
         ▼
┌─────────────────┐
│  Content Agent   │  ← generates structured content brief (markdown)
└─────────────────┘
         │
         ▼
   brief.md output
```

## Usage

```bash
# Install (no external deps — standard library only for orchestration layer)
python workflow.py --topic "sustainable packaging trends" --audience "B2B buyers" --goal "inform"

# Custom output file
python workflow.py --topic "AI in healthcare" --output healthcare_brief.md
```

## Output

A structured markdown content brief including:
- SEO-optimized title + meta description
- H1 and suggested H2 subheadings
- Key messages per section
- Suggested word counts
- Call to action recommendation

## Live OpenClaw Deployment

In a production OpenClaw setup each stage runs as an isolated sub-agent:

```python
# Each stage spawns independently with full tool access
result = sessions_spawn(
    task=RESEARCH_PROMPT.format(topic=topic),
    mode="run",
    runtime="subagent"
)
```

Agents have access to browser automation, web search, file tools, and can be chained arbitrarily for more complex pipelines (add a fact-checking agent, a tone editor, an SEO reviewer, etc.).

## Customization

- Add new pipeline stages by extending the `AgentWorkflow` class
- Swap prompts to target different content types (product pages, email sequences, ad copy)
- Connect to a CMS API at the end to publish directly

## Requirements

Python 3.9+ — no external dependencies.
OpenClaw installation required for live agent execution.
