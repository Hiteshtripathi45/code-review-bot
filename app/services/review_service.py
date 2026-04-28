import json
import re
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from app.models.schemas import CodeReviewResult, CodeIssue, Severity, IssueCategory
from app.core.config import settings


REVIEW_PROMPT = """You are a senior software engineer conducting a thorough code review.
Analyze the code below and return ONLY a valid JSON object — no markdown, no explanation.

Language hint: {language}
Focus area: {focus}

Code to review:
```
{code}
```

Return this exact JSON structure:
{{
    "overall_score": <float 0-10>,
    "language": "<detected language>",
    "summary": "<2-3 sentence overall assessment>",
    "issues": [
        {{
            "line_number": <int or null>,
            "category": "<bug|security|performance|style|maintainability|best_practice>",
            "severity": "<critical|high|medium|low|info>",
            "title": "<short title>",
            "description": "<detailed explanation>",
            "suggestion": "<how to fix>",
            "code_snippet": "<relevant snippet or null>"
        }}
    ],
    "positive_aspects": ["<thing done well>", ...],
    "refactored_snippet": "<improved version of the most important section, or null>"
}}

Scoring guide:
- 9-10: Excellent, production ready
- 7-8: Good, minor improvements needed
- 5-6: Average, several issues
- 3-4: Poor, significant problems
- 0-2: Critical issues, needs rewrite

Be thorough. Find real issues. Give specific, actionable suggestions.
Return ONLY the JSON object.
"""


def get_llm():
    if settings.OPENAI_API_KEY:
        return ChatOpenAI(
            model="gpt-4o-mini",
            api_key=settings.OPENAI_API_KEY,
            temperature=0,
        )
    elif settings.GOOGLE_API_KEY:
        return ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0,
        )
    raise ValueError("Set OPENAI_API_KEY or GOOGLE_API_KEY in .env")


def clean_json(text: str) -> str:
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    return text.strip()


def detect_language(code: str, hint: str = "") -> str:
    if hint:
        return hint
    if "def " in code and "import " in code:
        return "Python"
    if "function " in code or "const " in code or "=>" in code:
        return "JavaScript/TypeScript"
    if "public class" in code or "void main" in code:
        return "Java"
    if "#include" in code:
        return "C/C++"
    if "func " in code and "package " in code:
        return "Go"
    return "Unknown"


async def review_code(
    code: str,
    language: str = "",
    focus: str = "",
) -> CodeReviewResult:
    """
    Run the LangChain code review agent.
    Returns a structured CodeReviewResult.
    """
    detected_lang = detect_language(code, language)
    focus_text = focus if focus else "general review — bugs, security, performance, style"

    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(REVIEW_PROMPT)
    chain = prompt | llm

    response = await chain.ainvoke({
        "code": code[:12000],  # token safety
        "language": detected_lang,
        "focus": focus_text,
    })

    content = response.content if hasattr(response, "content") else str(response)
    content = clean_json(content)

    raw = json.loads(content)

    # Parse issues with Pydantic
    issues = []
    for issue_data in raw.get("issues", []):
        try:
            issues.append(CodeIssue(**issue_data))
        except Exception:
            pass  # skip malformed issues

    return CodeReviewResult(
        overall_score=float(raw.get("overall_score", 5.0)),
        language=raw.get("language", detected_lang),
        summary=raw.get("summary", ""),
        issues=issues,
        positive_aspects=raw.get("positive_aspects", []),
        refactored_snippet=raw.get("refactored_snippet"),
    )
