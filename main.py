"""
LinkedIn Feed Job Scraper
─────────────────────────
Uses Browser Use + Gemini to scroll your LinkedIn feed,
find 10 hiring posts, and save them to a formatted Excel file.

Usage:
    python main.py
"""

import asyncio
import os
import sys
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_google_genai import ChatGoogleGenerativeAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

from utils import parse_jobs_from_text, validate_jobs, append_jobs_to_excel, print_summary, logger

load_dotenv()

# ── Config ────────────────────────────────────────────────────────────────────

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
TARGET_JOBS    = int(os.getenv("TARGET_JOBS", "10"))
HEADLESS       = os.getenv("HEADLESS", "false").lower() == "true"
GEMINI_MODEL   = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
COOKIES_FILE   = os.path.abspath("./linkedin_cookies.json")

# ── Agent Task ────────────────────────────────────────────────────────────────

TASK = f"""
You are a job-hunting assistant. Your job is to scroll through the LinkedIn feed
and find posts where people are actively hiring or sharing job openings.

Steps:
1. Go to https://www.linkedin.com/feed/
2. If you see a login page, stop and report "NOT_LOGGED_IN".
3. Scroll down slowly through the feed (scroll 5-6 times, pausing between each).
4. Look for posts that mention hiring, job openings, "we're hiring", "looking for", "open role", etc.
5. Collect up to {TARGET_JOBS} such posts.
6. For each post extract:
   - company: the company name
   - role: the job title or role mentioned
   - poster_name: name of the person who made the post
   - post_link: the direct URL to the post (click the post timestamp to get permalink)
   - location: city/country if mentioned, else "Not specified"
   - notes: a short summary (max 15 words) of what the post says

Return ONLY a valid JSON array like this (no markdown, no extra text):
[
  {{
    "company": "Acme Corp",
    "role": "Senior Backend Engineer",
    "poster_name": "Jane Doe",
    "post_link": "https://www.linkedin.com/posts/...",
    "location": "Bangalore, India",
    "notes": "Hiring 3 engineers for fintech product team"
  }}
]

Rules:
- Only include posts that are clearly about hiring/jobs.
- Skip reposts of job board links - prefer direct personal posts.
- If you cannot get a direct post link, use the poster profile URL as fallback.
- Return exactly up to {TARGET_JOBS} jobs.
"""

# ── Main ──────────────────────────────────────────────────────────────────────

async def run():
    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY is missing. Add it to your .env file.")
        sys.exit(1)

    logger.info(f"Model: {GEMINI_MODEL} | Target jobs: {TARGET_JOBS} | Headless: {HEADLESS}")

    if not os.path.exists(COOKIES_FILE):
        logger.info("No cookies file found. Browser will open — log into LinkedIn manually.")
        logger.info("After logging in, session will be saved for future runs.")

    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        api_key=SecretStr(GOOGLE_API_KEY),
        temperature=0.1,
    )

    browser = Browser(config=BrowserConfig(
        headless=HEADLESS,
        extra_chromium_args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
        ],
        new_context_config=BrowserContextConfig(
            cookies_file=COOKIES_FILE,
            wait_for_network_idle_page_load_time=4.0,
            minimum_wait_page_load_time=2.0,
            highlight_elements=False,
        ),
    ))

    try:
        agent = Agent(
            task=TASK,
            llm=llm,
            browser=browser,
            use_vision=True,
            max_actions_per_step=8,
        )

        logger.info("Agent starting — this may take 2-4 minutes...")
        history = await agent.run(max_steps=40)
        raw_result = history.final_result() or ""

    finally:
        await browser.close()

    if "NOT_LOGGED_IN" in raw_result:
        logger.error("LinkedIn session expired. Delete linkedin_cookies.json and run again to re-login.")
        sys.exit(1)

    jobs = parse_jobs_from_text(raw_result)

    if not jobs:
        logger.warning("Agent returned no structured data. Raw output:")
        print(raw_result[:2000])
        sys.exit(1)

    jobs = validate_jobs(jobs)
    print_summary(jobs)

    output_path = append_jobs_to_excel(jobs)
    print(f"Excel saved -> {output_path.resolve()}\n")


if __name__ == "__main__":
    asyncio.run(run())