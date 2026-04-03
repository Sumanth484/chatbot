from typing import Optional
from backend.app.services.llm import LLMClient
from backend.app.schemas import ChatMessage


def build_log_analysis_prompt(logs: str, context: Optional[str] = None) -> str:
    prompt = "You are a helpful DevOps assistant. Analyze the following logs and provide a structured analysis."
    if context:
        prompt += f" Context: {context}\n"

    prompt += "\nLogs:\n" + logs.strip() + "\n\n"
    prompt += (
        "Please respond in the following format:\n"
        "1. Summary: brief description.\n"
        "2. Root cause: likely root cause.\n"
        "3. Remediation: specific actions to fix it.\n"
        "4. Next steps: monitoring and follow-up commands.\n"
        "Only provide text; do not include JSON wrapper."
    )
    return prompt


def analyze_logs(logs: str, context: Optional[str] = None) -> dict:
    client = LLMClient()
    prompt = build_log_analysis_prompt(logs=logs, context=context)

    messages = [
        ChatMessage(role="system", content="You are a senior DevOps engineer.")
    ,
        ChatMessage(role="user", content=prompt),
    ]

    reply = client.chat_completion(messages=messages)
#     reply = """1. Summary: The logs indicate that the nginx service is repeatedly crashing due to a segmentation fault, likely caused by a misconfiguration or a bug in the nginx module.
# 2. Root cause: The segmentation fault is likely caused by a memory corruption issue in the nginx module.
# 3. Remediation: Restart the nginx service and check for any available updates or patches.
# 4. Next steps: Monitor the service for any recurring issues and consider implementing more robust error handling."""

    # Parse the structured response with section header detection and accumulation
    summary = ""
    root_cause = ""
    remediation = ""
    next_steps = ""

    current_section = None
    section_text = []

    def flush_section():
        nonlocal current_section, section_text, summary, root_cause, remediation, next_steps
        if not current_section:
            return
        text = "\n".join([l.strip() for l in section_text if l.strip()]).strip()
        if current_section == "summary":
            summary = text
        elif current_section == "root_cause":
            root_cause = text
        elif current_section == "remediation":
            remediation = text
        elif current_section == "next_steps":
            next_steps = text
        section_text = []

    for line in reply.splitlines():
        normalized = line.strip().lower()
        if normalized.startswith("1.") or normalized.startswith("summary"):
            flush_section()
            current_section = "summary"
            # remove header label from line content
            clean = line.split(":", 1)[1].strip() if ":" in line else ""
            if clean:
                section_text.append(clean)
        elif normalized.startswith("2.") or "root cause" in normalized:
            flush_section()
            current_section = "root_cause"
            clean = line.split(":", 1)[1].strip() if ":" in line else ""
            if clean:
                section_text.append(clean)
        elif normalized.startswith("3.") or "remediation" in normalized:
            flush_section()
            current_section = "remediation"
            clean = line.split(":", 1)[1].strip() if ":" in line else ""
            if clean:
                section_text.append(clean)
        elif normalized.startswith("4.") or "next steps" in normalized:
            flush_section()
            current_section = "next_steps"
            clean = line.split(":", 1)[1].strip() if ":" in line else ""
            if clean:
                section_text.append(clean)
        else:
            if current_section:
                section_text.append(line)

    flush_section()

    if not summary and not root_cause and not remediation and not next_steps:
        # fallback to input entire reply when nothing matched
        summary = reply

    return {
        "summary": summary,
        "root_cause": root_cause,
        "remediation": remediation,
        "next_steps": next_steps,
        "full_response": reply,
    }
