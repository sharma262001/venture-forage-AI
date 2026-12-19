from __future__ import annotations

import json
import os
from typing import Any


def generate_llm_report(
    idea: dict[str, Any],
    analysis: dict[str, Any],
) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return {
            "status": "disabled",
            "provider": "openai",
            "message": "OpenAI is not configured. Set OPENAI_API_KEY to enable report synthesis.",
        }

    try:
        from openai import (
            APIConnectionError,
            APIStatusError,
            APITimeoutError,
            AuthenticationError,
            OpenAI,
        )
    except ImportError:
        return {
            "status": "unavailable",
            "provider": "openai",
            "message": "The OpenAI SDK is not installed.",
        }

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    prompt = (
        "Create a concise founder advisory report from the supplied structured analysis. "
        "Do not perform or claim live market research. Do not calculate or change the risk score. "
        "Do not treat user claims as verified facts. Return only valid JSON with this shape: "
        '{"executive_summary":"...",'
        '"top_priorities":["..."],'
        '"founder_questions":["..."],'
        '"language_notes":["..."]}'
    )

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": json.dumps(
                        {"idea": idea, "analysis": analysis},
                        ensure_ascii=False,
                    ),
                },
            ],
            timeout=20,
        )
        content = response.choices[0].message.content
        report = json.loads(content)
        required = ("executive_summary", "top_priorities", "founder_questions", "language_notes")
        if not all(key in report for key in required):
            raise ValueError("OpenAI response did not contain the required report fields")
        return {
            "status": "available",
            "provider": "openai",
            "model": model,
            "report": report,
            "disclaimer": "Generated text is advisory and must be checked against the structured evidence.",
        }
    except AuthenticationError:
        return {
            "status": "error",
            "provider": "openai",
            "message": "OpenAI authentication failed. Check OPENAI_API_KEY.",
        }
    except (APIConnectionError, APITimeoutError):
        return {
            "status": "error",
            "provider": "openai",
            "message": "OpenAI could not be reached. The rule-based report remains available.",
        }
    except APIStatusError as error:
        return {
            "status": "error",
            "provider": "openai",
            "message": f"OpenAI returned an API error ({error.status_code}).",
        }
    except (json.JSONDecodeError, ValueError, IndexError) as error:
        return {
            "status": "error",
            "provider": "openai",
            "message": f"OpenAI returned invalid structured output: {error}",
        }
