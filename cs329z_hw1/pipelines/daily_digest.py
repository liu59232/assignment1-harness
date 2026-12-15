import json
from typing import List
from cs329z_hw1.pipelines.priority_marker import get_priority_marker
from cs329z_hw1.types import Email, LMCallable
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from itertools import repeat


PROMPT_PATH = Path(__file__).parent / "prompt" / "daily_digest_prompt.md"

def get_daily_digest(emails: list[Email], lm: LMCallable) -> str:
    """
    Get the daily digest for a list of emails using OpenRouter API.

    Args:
        emails (list[Email]): The input list of emails for which to get the daily digest.
        lm (LMCallable): The language model instance to use for generating the daily digest.
    """
    if not emails:
        return "No emails to summarize."
    with ThreadPoolExecutor(max_workers=16) as executor:
        email_priority = list(executor.map(get_priority_marker, emails, repeat(lm)))
    emails_with_priority = [{"category": priority.get("category"), "email": email} 
                            for email, priority in zip(emails, email_priority)]

    # Map "unknown" category to "normal" before filtering out "ignore"
    for email_with_priority in emails_with_priority:
        if email_with_priority.get("category") == "unknown":
            email_with_priority["category"] = "normal"

    emails_selected = [email_with_priority for email_with_priority in emails_with_priority 
                               if email_with_priority.get("category") != "ignore"]
    if not emails_selected:
        return "No emails to summarize after filtering out 'ignore' category."
    emails_selected = sorted(emails_selected, key=lambda x: x.get("category") == "urgent", reverse=True)
    
    
    return daily_digest_summary(emails_selected, lm)



def daily_digest_summary(emails: List[dict], lm: LMCallable) -> str:
    """
    Get the daily digest summary for a list of email summaries using OpenRouter API.

    Args:
        emails (List[dict]): The input list of email summaries for which to get the daily digest summary.
        lm (LMCallable): The language model instance to use for generating the daily digest summary.
    """
    emails_text = json.dumps(emails, ensure_ascii=False, indent=2)
    messages = [
            {
                "role": "system",
                "content": PROMPT_PATH.read_text(encoding="utf-8")
            },
            {
                "role": "user",
                "content": f"{emails_text}"
            }
        ]
    
    temp_response = lm(messages)

    if len(temp_response.split()) > 300:
        print("Warning: Daily digest summary is over 300 words.")
        
    return temp_response




    