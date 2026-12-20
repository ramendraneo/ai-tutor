"""Self-contained AI Tools Academy with transferable workflow lessons.

Lessons teach transferable workflows and link to official product documentation.
No API keys or paid subscriptions are required to study the lessons.
"""
from __future__ import annotations
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any

PROGRESS_FILE = Path(__file__).with_name("ai_tools_academy_progress.json")

TOOLS: list[dict[str, Any]] = [
 {"id":"chatgpt","name":"ChatGPT","track":"Text, reasoning & productivity","level":"Beginner → Advanced","purpose":"General assistant for learning, analysis, writing, data work, image creation and structured workflows.","official":"https://help.openai.com/","learn":"https://academy.openai.com/","tasks":["Ask it to explain a concept at three levels and then test your understanding.","Upload a non-sensitive sample CSV and ask for a data-quality assessment; verify every calculation.","Use Projects or custom instructions to keep a recurring learning or project context."],"workflow":"Brief → context → constraints → output format → critique → verify → save reusable result.","prompt":"Act as a senior data engineering mentor. Task: explain [topic]. My context: Python, SQL, PySpark and a data-platform project. Start with intuition, then internals, a worked example, failure modes, a small exercise and five interview questions. State assumptions and distinguish verified facts from suggestions.","pitfalls":"Can be confidently wrong; uploaded data and connected tools may have privacy implications; model capabilities vary by plan and region.","proof":"Save one prompt, verify the answer against primary documentation, and record one correction you made."},
 {"id":"claude","name":"Claude","track":"Text, reasoning & productivity","level":"Beginner → Advanced","purpose":"Long-form analysis, writing, reasoning, document synthesis and coding support.","official":"https://docs.anthropic.com/","learn":"https://www.anthropic.com/learn","tasks":["Give it a long public technical document and ask for a claim/evidence/uncertainty table.","Ask it to critique a design proposal against reliability, security, cost and maintainability.","Use Projects or reusable instructions to preserve a domain-specific working context."],"workflow":"Provide the objective and source material → ask for structured analysis → request counterarguments → validate claims.","prompt":"Review this proposed data platform architecture. Identify assumptions, missing requirements, failure modes, security concerns, cost drivers and alternatives. Separate facts from recommendations and give me questions to ask the architect.","pitfalls":"Long context does not guarantee perfect recall; verify citations, calculations and generated code. Product features depend on plan.","proof":"Produce a reviewed architecture critique with at least three source-verified corrections."},
 {"id":"gemini","name":"Google Gemini","track":"Text, reasoning & productivity","level":"Beginner → Advanced","purpose":"General assistant with multimodal and Google ecosystem capabilities.","official":"https://support.google.com/gemini/","learn":"https://ai.google/","tasks":["Compare its explanation of Spark shuffles with a second assistant and Spark documentation.","Try a multimodal task using a public diagram or non-sensitive image.","Explore supported Google Workspace integrations only if available in your account."],"workflow":"Choose task and input modality → provide context → request evidence/format → cross-check important claims.","prompt":"Explain Spark's shuffle mechanism using a small 4-partition example. Show data movement, stages, network and disk implications, then give me a PySpark lab and an interview question.","pitfalls":"Features and integrations vary by account, geography and plan; multimodal interpretations can miss details.","proof":"Compare two model answers and document which claims you verified from official docs."},
 {"id":"deepseek","name":"DeepSeek","track":"Text, reasoning & productivity","level":"Beginner → Intermediate","purpose":"Alternative reasoning and coding assistant; useful for model comparison and cost/performance awareness.","official":"https://www.deepseek.com/","learn":"https://api-docs.deepseek.com/","tasks":["Ask it to solve a SQL window-function problem and test the query on sample rows.","Compare reasoning on the same prompt across two models.","Ask it to explain a Python traceback, then reproduce the fix locally."],"workflow":"Give minimal reproducible context → ask for reasoning summary and code → run tests → compare alternatives.","prompt":"Given this synthetic table schema and sample rows, write SQL for monthly active customers. State the grain, handle duplicate events and null dates, explain edge cases, and include test rows with expected results.","pitfalls":"Do not rely on generated SQL without execution; review provider data handling and regional availability before sharing information.","proof":"Run generated SQL against a local synthetic dataset and attach tests."},
 {"id":"perplexity","name":"Perplexity","track":"Research & source verification","level":"Beginner → Intermediate","purpose":"Web research and source discovery with citations; useful for quickly finding primary sources.","official":"https://www.perplexity.ai/help-center/","learn":"https://www.perplexity.ai/","tasks":["Research current Microsoft Fabric capabilities and collect official documentation links.","Build a comparison table with source, publication/update date and claim supported.","Find conflicting information and explain which source is authoritative."],"workflow":"Ask a narrow question → constrain source types/date → open primary sources → verify dates and exact claims.","prompt":"Research current [technology] capabilities as of today. Prioritise official documentation and release notes. Return a table of claim, source URL, publication/update date, evidence and uncertainty. Do not infer unsupported features.","pitfalls":"Citations can be incomplete or mismatched; open the original sources. Search summaries are not a substitute for reading.","proof":"Create a 5-claim research brief with every claim checked against its linked source."},
 {"id":"midjourney","name":"Midjourney","track":"Image & visual creation","level":"Beginner → Intermediate","purpose":"Generate stylised and high-quality visual concepts from text/image prompts.","official":"https://docs.midjourney.com/","learn":"https://docs.midjourney.com/","tasks":["Create a conceptual illustration for a fictional data platform.","Change composition, lighting, aspect ratio and style systematically.","Compare prompt variants and identify which words materially changed the output."],"workflow":"Subject → purpose → composition → environment → lighting → style → aspect ratio → iterate.","prompt":"Create a clean editorial illustration of a modern enterprise data platform: data sources flowing into a governed lakehouse, analytics and AI assistant. No logos, no readable text, restrained corporate palette, 16:9.","pitfalls":"Not ideal for exact diagrams, precise text or editable architecture; check commercial rights and current plan terms.","proof":"Save three variants and explain the prompt changes and intended audience."},
 {"id":"stable_diffusion","name":"Stable Diffusion","track":"Image & visual creation","level":"Intermediate","purpose":"Image generation ecosystem with model, sampler, conditioning and deployment choices.","official":"https://stability.ai/","learn":"https://platform.stability.ai/docs/","tasks":["Learn checkpoints, prompts, negative prompts, seeds and samplers conceptually.","Generate a visual using an authorised hosted interface or local setup if hardware permits.","Compare repeatability using the same seed and settings."],"workflow":"Select model → define prompt/negative prompt → set dimensions and seed → generate → inspect and iterate.","prompt":"A minimal isometric illustration of a secure enterprise lakehouse, clearly separated ingestion, storage, governance, analytics and AI layers, no text, no logos, professional technical editorial style.","pitfalls":"Model licensing, hardware requirements and output quality vary. Do not assume all checkpoints have the same rights.","proof":"Record model/version, seed, settings and two iterations."},
 {"id":"canva","name":"Canva AI","track":"Image, design & productivity","level":"Beginner","purpose":"Design presentations, documents and visual communication assets with AI-assisted features.","official":"https://www.canva.com/help/","learn":"https://www.canva.com/designschool/","tasks":["Turn a one-page architecture brief into a 5-slide executive presentation.","Create a clean project status visual with hierarchy and readable labels.","Revise for a senior banking audience: less jargon, clear risk and decision required."],"workflow":"Audience → message → outline → generate layout → fact-check → refine hierarchy → export/share.","prompt":"Create a 5-slide executive deck: business problem, current-state data flow, proposed architecture, risks/governance, decision and next steps. Audience: senior bank technology leaders. Use concise wording and placeholders for unverified metrics.","pitfalls":"Generated layouts can contain inaccurate text or unsupported claims; check accessibility, brand permissions and data policies.","proof":"Produce a five-slide deck from a synthetic project brief and review every statement."},
 {"id":"jasper","name":"Jasper AI","track":"Writing & marketing","level":"Beginner","purpose":"Marketing and brand-oriented content generation; learn it as a specialised writing tool, not a core data-engineering platform.","official":"https://www.jasper.ai/","learn":"https://help.jasper.ai/","tasks":["Rewrite a fictional product description for three audiences.","Create a consistent tone guide and evaluate adherence.","Compare the output with a general assistant for factual accuracy and control."],"workflow":"Audience + objective + brand voice + factual inputs → draft → compliance/fact check → edit.","prompt":"Write a concise, factual product announcement for a fictional analytics dashboard. Avoid invented metrics, unsupported claims and exaggerated promises. Provide technical and executive versions.","pitfalls":"Specialised marketing copy may be unnecessary for your target role; verify claims and subscription value before adopting.","proof":"Create two audience-specific versions and a fact-check checklist."},
 {"id":"lovable","name":"Lovable","track":"App building & no-code development","level":"Beginner → Intermediate","purpose":"Prompt-driven app prototyping; useful for understanding rapid UI generation and prototype validation.","official":"https://docs.lovable.dev/","learn":"https://lovable.dev/","tasks":["Prototype a simple synthetic employee analytics dashboard.","Specify user stories, data schema, validation and error states before generation.","Inspect generated code, authentication, data access and dependencies before deployment."],"workflow":"Problem → user stories → data model → acceptance criteria → generate small slice → test → inspect security → iterate.","prompt":"Build a prototype dashboard using only synthetic employee data. Include headcount, attrition trend and department filters. Define schema, empty/error states, accessibility and test cases. Do not connect external data or deploy automatically.","pitfalls":"A working demo is not production-ready. Review security rules, secrets, dependencies, data storage and generated code.","proof":"Deliver a local/prototype demo plus a list of security and functionality checks."},
 {"id":"dalle","name":"DALL·E / GPT Image","track":"Image & visual creation","level":"Beginner","purpose":"Generate and edit images from natural-language instructions for illustrations and communication.","official":"https://help.openai.com/","learn":"https://academy.openai.com/","tasks":["Create an original illustration for an AI learning dashboard.","Edit the image with precise constraints while preserving unchanged elements.","Learn how to request text-free diagrams when exact labels matter."],"workflow":"Purpose → subject → composition → style → constraints → generate → inspect → targeted edit.","prompt":"Create a clean 16:9 editorial illustration showing a data engineer using AI to validate a governed data pipeline. Keep it professional, uncluttered, no logos and no readable text.","pitfalls":"Generated text and technical diagrams may be inaccurate; use editable diagramming tools for exact architecture.","proof":"Create one illustration and write a short prompt iteration log."},
 {"id":"veo","name":"Google Veo","track":"Video generation","level":"Beginner","purpose":"Generate video clips from text or image prompts; useful for understanding AI video workflows.","official":"https://deepmind.google/models/veo/","learn":"https://support.google.com/","tasks":["Write a short storyboard for a 10-second explainer.","Specify camera, motion, lighting, continuity and audio expectations.","Review generated frames for consistency and artefacts."],"workflow":"Storyboard → subject/action → scene → camera movement → lighting → duration/aspect ratio → review.","prompt":"A 10-second clean corporate explainer: data records flow through ingestion, validation and a lakehouse into an analytics dashboard. Slow camera movement, consistent visual language, no text or logos.","pitfalls":"Access, generation limits and commercial terms vary. Generated footage may contain continuity errors.","proof":"Create a storyboard and evaluate a generated clip against continuity, clarity and accuracy."},
 {"id":"kling","name":"Kling AI","track":"Video generation","level":"Beginner","purpose":"AI video and image-to-video generation; learn motion control and continuity evaluation.","official":"https://klingai.com/","learn":"https://klingai.com/","tasks":["Create a simple image-to-video motion brief using an original or permitted image.","Compare camera motion and subject consistency across variants.","Identify artefacts and revise the shot description."],"workflow":"Reference image → describe motion → camera path → duration → generate → inspect continuity.","prompt":"Animate this original abstract data-flow illustration with subtle movement: nodes illuminate sequentially as records travel through the pipeline. Keep layout and labels unchanged; smooth camera, no new objects.","pitfalls":"Tool access, credits and model versions change; image rights and output consistency need review.","proof":"Document a motion prompt, output review and one iteration."},
 {"id":"claude_code","name":"Claude Code","track":"Coding agents & development","level":"Intermediate","purpose":"Terminal-based coding agent for repository exploration, implementation, tests and refactoring.","official":"https://docs.anthropic.com/en/docs/claude-code/overview","learn":"https://docs.anthropic.com/en/docs/claude-code","tasks":["Ask it to map a small public repository before changing anything.","Request a plan and acceptance criteria before implementation.","Have it run tests, show changed files and explain unresolved risks."],"workflow":"Inspect → plan → approve scope → implement small slice → run tests → review diff → commit deliberately.","prompt":"First inspect this repository without editing. Summarise architecture, entry points, tests and risks. Propose a small change with acceptance criteria. Wait for approval before editing. After implementation run relevant tests and report exact files and results.","pitfalls":"Agent can execute destructive commands or make broad edits. Use version control, review diffs and limit permissions.","proof":"Complete one small change on a branch and attach test output and reviewed diff."},
 {"id":"claude_excel","name":"Claude for Excel","track":"Data & spreadsheet assistants","level":"Beginner → Intermediate","purpose":"AI-assisted spreadsheet analysis and formula/workbook workflows where the feature is available.","official":"https://support.anthropic.com/","learn":"https://support.anthropic.com/","tasks":["Use a synthetic workbook to explain formulas and workbook structure.","Ask it to identify missing values, duplicates and inconsistent categories.","Check every formula and reconciliation independently."],"workflow":"Synthetic workbook → ask for structure summary → define checks → review formulas → reconcile totals → document changes.","prompt":"Inspect this synthetic workbook. First describe sheets, columns and formulas without editing. Then identify possible data-quality issues with cell references and propose checks. Do not change values until I approve.","pitfalls":"Availability depends on plan/product version; spreadsheet operations can silently alter formulas. Never upload confidential workbooks to personal accounts.","proof":"Produce a data-quality report and independently reconcile totals."},
 {"id":"claude_deep_dive","name":"Claude Projects & Artifacts","track":"Text, reasoning & productivity","level":"Beginner → Intermediate","purpose":"Organise reusable context and create shareable interactive or document-style outputs where supported.","official":"https://support.anthropic.com/","learn":"https://www.anthropic.com/learn","tasks":["Create a project brief for the synthetic attrition platform.","Ask for an artifact such as a metric dictionary or project plan.","Review assumptions and test any generated code or calculations."],"workflow":"Create bounded project context → add non-sensitive reference docs → define output → iterate → verify and export.","prompt":"Create a metric dictionary for a synthetic employee attrition dashboard. For each metric include definition, numerator, denominator, grain, exclusions, owner and validation query. Flag ambiguous definitions rather than guessing.","pitfalls":"Project context can become stale; maintain a source of truth and verify generated artifacts.","proof":"Save a metric dictionary with definitions and validation queries."},
 {"id":"grok","name":"Grok","track":"Text, reasoning & productivity","level":"Beginner","purpose":"Alternative general assistant and research perspective; compare quality and sourcing rather than assuming a unique advantage.","official":"https://help.x.com/","learn":"https://x.ai/","tasks":["Ask it to critique a synthetic architecture decision.","Compare sourced claims with primary documentation.","Evaluate whether social/web context is relevant and reliable for the question."],"workflow":"State question → request evidence and uncertainty → open sources → compare with independent sources.","prompt":"Critique this data platform decision. Identify strongest counterargument, missing evidence, assumptions and operational risks. Cite sources for factual claims and label opinions clearly.","pitfalls":"Social content may be noisy or unverified; check privacy and current feature access.","proof":"Write a balanced critique and verify all factual claims."},
 {"id":"canva_ai","name":"Canva AI & Magic Studio","track":"Image, design & productivity","level":"Beginner","purpose":"AI-assisted design and communication features within Canva; overlap with Canva lessons above, focus on Magic Studio workflow.","official":"https://www.canva.com/help/","learn":"https://www.canva.com/designschool/","tasks":["Transform an outline into a presentation draft.","Use AI editing to simplify an existing visual.","Check brand, accessibility and factual accuracy."],"workflow":"Brief → generate draft → refine layout → validate content → check accessibility → share.","prompt":"Turn this synthetic project outline into a 4-slide presentation. Keep one message per slide, include a clear takeaway title, use simple diagrams and mark unknown metrics as placeholders.","pitfalls":"Some features require paid plans; generated design is not evidence of factual correctness.","proof":"Create a presentation and conduct a content/accessibility review."},
 {"id":"omni_communicating","name":"Communicating with AI (Omni / prompt skills)","track":"Prompting & AI literacy","level":"Beginner → Advanced","purpose":"Learn transferable prompting, context-setting, iterative dialogue and verification. 'Omni' is retained as a Coursiv catalogue label; verify exact product identity before treating it as a standalone tool.","official":"https://coursiv.io/","learn":"https://platform.openai.com/docs/guides/prompt-engineering","tasks":["Rewrite a vague request with role, task, context, constraints and output contract.","Use examples and counterexamples to improve output consistency.","Ask the model to expose assumptions and create a verification checklist."],"workflow":"Role + task + context + constraints + examples + output schema + verification.","prompt":"You are a careful assistant. If required information is missing, ask one concise question. Do not invent facts. Return assumptions, answer, evidence needed and a verification checklist.","pitfalls":"Prompting cannot fix missing data, weak models, unsafe permissions or absent evaluation.","proof":"Compare vague and structured prompts on the same task and score both outputs."},
]

# Coursiv's official help centre currently names these guided-course subjects.
# Some entries above are distinct product features, not separate foundation models.
COURSIV_GUIDES = ["ChatGPT", "Claude", "Claude for Excel", "Claude: Deep Dive / Projects & Artifacts", "Claude Code", "Gemini", "Midjourney", "Jasper AI", "Stable Diffusion", "Lovable", "DALL·E / GPT Image", "DeepSeek", "Perplexity", "Kling", "Canva AI", "Communicating with AI", "Omni (catalogue label)", "Veo (certificate syllabus)"]

DAILY_PLAN = [
 ("AI literacy and prompt basics", "omni_communicating"), ("ChatGPT everyday workflows", "chatgpt"), ("Claude for analysis", "claude"), ("Gemini multimodal workflows", "gemini"), ("Perplexity research and citations", "perplexity"), ("DeepSeek model comparison", "deepseek"), ("Grok as an alternative assistant", "grok"), ("Claude Projects and Artifacts", "claude_deep_dive"),
 ("Claude for Excel", "claude_excel"), ("AI image generation concepts", "dalle"), ("Midjourney visual direction", "midjourney"), ("Stable Diffusion fundamentals", "stable_diffusion"), ("Canva AI presentations", "canva"), ("Jasper specialised writing", "jasper"), ("Lovable app prototyping", "lovable"), ("Veo video prompting", "veo"), ("Kling image-to-video", "kling"), ("Claude Code repository workflow", "claude_code"),
 ("Cross-tool research workflow", "perplexity"), ("Compare three assistants", "chatgpt"), ("Spreadsheet analysis and validation", "claude_excel"), ("Executive presentation workflow", "canva"), ("Build a prototype safely", "lovable"), ("Create an explainer storyboard", "veo"), ("Prompt and context engineering", "omni_communicating"), ("Coding agent safety and verification", "claude_code"), ("Tool selection and cost/privacy", "gemini"), ("Capstone: banking analytics use case", "chatgpt")
]

def default_progress() -> dict[str, Any]:
    return {"completed_lessons": [], "daily_done": {}, "notes": {}, "quiz_scores": {}, "last_updated": None}


def _validate_progress(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("AI Tools Academy progress must be an object.")
    if not set(data).issubset(default_progress()):
        raise ValueError("AI Tools Academy progress contains unsupported fields.")

    result = default_progress()
    result.update(data)
    valid_ids = {tool["id"] for tool in TOOLS}
    completed = result["completed_lessons"]
    daily_done = result["daily_done"]
    notes = result["notes"]
    quiz_scores = result["quiz_scores"]
    last_updated = result["last_updated"]
    if (
        not isinstance(completed, list)
        or not all(isinstance(item, str) and item in valid_ids for item in completed)
        or len(completed) != len(set(completed))
        or not isinstance(daily_done, dict)
        or not all(
            isinstance(day, str)
            and _is_date(day)
            and type(done) is bool
            for day, done in daily_done.items()
        )
        or not isinstance(notes, dict)
        or not all(
            isinstance(tool_id, str)
            and tool_id in valid_ids
            and isinstance(note, str)
            and len(note) <= 10000
            for tool_id, note in notes.items()
        )
        or not isinstance(quiz_scores, dict)
        or not all(
            isinstance(tool_id, str)
            and tool_id in valid_ids
            and type(score) is bool
            for tool_id, score in quiz_scores.items()
        )
        or (
            last_updated is not None
            and not _is_datetime(last_updated)
        )
    ):
        raise ValueError("AI Tools Academy progress contains invalid fields or values.")
    return result


def _is_date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _is_datetime(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        if "T" not in value:
            return False
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def load_progress(path: Path | str = PROGRESS_FILE) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return default_progress()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "AI Tools Academy progress is unreadable; back it up before repair."
        ) from exc
    return _validate_progress(data)

def save_progress(data: dict[str, Any], path: Path | str = PROGRESS_FILE) -> None:
    data = _validate_progress(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(path)
