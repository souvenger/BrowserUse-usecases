# BrowserUse-usecases

A collection of real-world automation agents built with [Browser Use](https://github.com/browser-use/browser-use) — each branch is a self-contained use case you can clone and run locally.

Browser Use lets you control a real browser with an AI model (Gemini, Claude, GPT-4) as the brain. No APIs needed for the target sites — it sees the page like a human and acts on it.

---

## Branches

### `linkedin-job-scraper`
Scrolls your LinkedIn feed every morning and pulls out 10 posts where people are hiring directly — founders, recruiters, hiring managers posting "we're hiring" on their feed. Saves results to a formatted Excel file with clickable post links.

**Why**: Applying via LinkedIn Jobs = ATS black hole. DMing the person who posted = actual human response.

**Stack**: Gemini 2.0 Flash + Browser Use + openpyxl

---

### `linkedin-auto-dm` *(coming soon)*
Takes the Excel output from `linkedin-job-scraper`, reads each hiring post, and drafts a personalized DM to the poster based on your resume and their job description. One click to review and send.

**Stack**: Claude + Browser Use + openpyxl

---

### `resume-tailor`
Paste a job description → get a tailored resume back. Uses Claude to rewrite your bullet points, reorder sections, and align keywords to the JD. Outputs a ready-to-send PDF or DOCX.

**Why**: Resume Matcher tells you what's wrong. This actually fixes it.

**Stack**: Claude + python-docx / ReportLab

---

### `job-application-filler` *(coming soon)*
Opens job application forms (Greenhouse, Lever, Workday, company career pages) and fills them out automatically using your master resume and a per-job context file. Handles dropdowns, file uploads, and text fields.

**Stack**: Gemini + Browser Use

---

### `twitter-lead-finder`
Searches Twitter/X for posts with keywords like "hiring", "we're looking for", "join our team" from the last 48 hours. Extracts poster handle, role, company, and link. No Twitter API — pure browser automation.

**Stack**: Gemini + Browser Use + pandas

---

### `google-maps-scraper`
Given a city and business category (e.g. "coffee shops in Pune"), scrapes Google Maps for business names, addresses, ratings, phone numbers, and websites. Saves to Excel. Useful for local lead generation or market research.

**Stack**: Gemini + Browser Use + openpyxl

---

### `competitor-price-tracker`
Monitors product prices on competitor websites daily. Give it a list of URLs and product selectors — it visits each page, extracts the price, and logs changes to a spreadsheet with timestamps. Alerts you when a price drops or spikes.

**Stack**: Gemini + Browser Use + openpyxl + schedule

---

### `reddit-trend-scraper`
Visits a list of subreddits, finds the top posts from the last 24 hours, and summarizes what people are talking about. Good for trend research, content ideas, or market signals in your niche.

**Stack**: Claude + Browser Use

---

### `ycombinator-jobs`
Scrapes the YC Work at a Startup job board — filters by role, stack, and company stage. Much faster and more flexible than their built-in filters. Outputs to Excel with direct apply links.

**Why**: YC companies move fast and founders often personally review early applications.

**Stack**: Gemini + Browser Use + openpyxl

---

### `linkedin-post-scheduler` *(coming soon)*
Writes and schedules LinkedIn posts using Browser Use to interact with the LinkedIn composer directly. Feed it a content calendar CSV — it handles posting, hashtags, and timing automatically.

**Stack**: Claude + Browser Use

---

## Getting Started

Each branch is fully self-contained with its own:

```
├── main.py           # Entry point
├── utils.py          # Helper functions
├── requirements.txt  # Dependencies
├── .env.example      # Config template
└── README.md         # Setup instructions
```

### General setup for any branch

```bash
git clone https://github.com/yourname/BrowserUse-usecases
git checkout <branch-name>

python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt
playwright install chromium

cp .env.example .env
# Add your API key to .env
python main.py
```

---

## Models used across branches

| Model | Used for |
|---|---|
| `gemini-2.0-flash` | Fast, cheap browser navigation tasks |
| `claude-sonnet-4-5` | Complex reasoning, writing, resume tailoring |
| `gpt-4o` | Fallback / comparison runs |

Gemini Flash is the default for most scraping tasks — it's fast and the free tier is generous. Claude is used when the output quality matters (writing DMs, tailoring resumes).

---

## Notes

- All agents run with `HEADLESS=false` by default — visible browser is harder for sites to detect and block
- LinkedIn session is persisted via `linkedin_cookies.json` — log in once, reused forever
- Nothing is sent to any external server except the AI model API call

---

## Contributing

Have a use case you've built with Browser Use? Open a PR with a new branch. Keep it self-contained, include a README, and add it to this list.
