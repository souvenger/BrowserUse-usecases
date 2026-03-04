# 🔍 LinkedIn Feed Job Scraper

Automatically scrolls your LinkedIn feed daily, finds people posting "we're hiring" directly, and saves 10 job leads to a formatted Excel file — no LinkedIn API needed.

**Built with:** Browser Use + Gemini + openpyxl

---

## Why this approach?

Applying via LinkedIn Jobs = ATS black hole.  
The better move = DM the person who posted "we're hiring" directly on your feed.  
This tool finds those posts for you every morning automatically.

---

## Project Structure

```
linkedin_job_scraper/
├── main.py          # Entry point — runs the agent
├── utils.py         # Excel writing, job parsing, logging helpers
├── requirements.txt
├── .env.example     # Copy this to .env and fill in your key
├── chrome_profile/  # Auto-created — stores your LinkedIn session
└── output/          # Auto-created — Excel files saved here
```

---

## Setup

### 1. Clone / copy the project
```bash
cd linkedin_job_scraper
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 4. Add your Gemini API key
```bash
cp .env.example .env
# Open .env and paste your key from https://aistudio.google.com/app/apikey
```

### 5. First run — log into LinkedIn
On the first run, a Chrome window opens. Log into LinkedIn manually, then the script takes over.

```bash
python main.py
```

Your session is saved in `chrome_profile/` so you never need to log in again.

---

## Daily Usage

Just run:
```bash
python main.py
```

- Takes ~2–4 minutes
- Saves results to `output/linkedin_jobs_YYYY-MM-DD.xlsx`
- Skips duplicate posts automatically (safe to run multiple times a day)

---

## Output Excel Format

| # | Company | Role / Title | Poster Name | Post Link | Location | Date Found | Notes |
|---|---------|-------------|-------------|-----------|----------|------------|-------|
| 1 | Acme Corp | Backend Engineer | Jane Doe | [link] | Bangalore | 2025-03-04 | Hiring for fintech team |

- LinkedIn-blue header row
- Alternating row colors
- Clickable post links
- Duplicate detection across runs

---

## Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `GOOGLE_API_KEY` | required | From [Google AI Studio](https://aistudio.google.com) |
| `TARGET_JOBS` | `10` | How many job posts to collect |
| `HEADLESS` | `false` | Set `true` to run browser invisibly |
| `GEMINI_MODEL` | `gemini-2.0-flash` | Gemini model to use |

---

## Tips

- **LinkedIn detection**: Run with `HEADLESS=false` (default) — headless browsers get blocked faster
- **Best time to run**: Morning, when fresh posts appear on your feed
- **Automate daily**: Add a cron job or Windows Task Scheduler to run at 8am every day

### Cron example (Mac/Linux):
```bash
crontab -e
# Add this line:
0 8 * * * /path/to/venv/bin/python /path/to/linkedin_job_scraper/main.py
```

---

## Coming next
- Auto-generate personalized DMs for each hiring post
- Resume tailoring per job using Claude
- One-click apply via browser automation
