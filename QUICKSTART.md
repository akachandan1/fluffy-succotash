# 🚀 Quick Start Guide

Get your first AEO scan running in 5 minutes.

## Step 1: Install

```bash
# Clone and enter directory
git clone <repo-url>
cd fluffy-succotash

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Configure

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API key
# You need at least ONE of these:
# - OPENAI_API_KEY (for GPT models)
# - ANTHROPIC_API_KEY (for Claude models)
```

**Minimum .env setup:**
```bash
OPENAI_API_KEY=sk-your-key-here
```

## Step 3: Run Your First Scan

### Option A: CLI (Recommended for first run)

```bash
python cli.py quick "Your Brand Name" "your-category"
```

Example:
```bash
python cli.py quick "Orgain" "protein powder"
```

Output:
```
🔍 Quick check for Orgain in protein powder...

✅ Visibility: visible
   Mention rate: 2/3
```

### Option B: Full Scan

```bash
python cli.py scan "Your Brand" "https://yourbrand.com" --categories "category1" "category2"
```

Example:
```bash
python cli.py scan "Orgain" "https://orgain.com" --categories "protein powder" "supplements"
```

Output:
```
🔍 Scanning Orgain...

📊 Running visibility scan...

✅ Visibility Score: 45.5/100
   Prompts tested: 10
   Missed questions: 6

🔧 Analyzing gaps...

⚠️  Found 5 gaps:
   1. [HIGH] weak_positioning
      Fix: Add clear positioning statements: 'Best for [audience]'
   2. [HIGH] insufficient_faqs
      Fix: Create 15-20 FAQs covering: product questions...

✍️  Generating AEO content...

📝 Generated 5 content pieces:
   - faq: Orgain - Frequently Asked Questions
     Placement: Create /faq page or add to homepage
   - comparison: How Orgain Compares to Alternatives
     Placement: Create comparison page...

💾 Full report saved to: orgain_aeo_report.json
```

### Option C: API Server

```bash
# Start server
python -m src.main

# In another terminal, test it:
curl http://localhost:8000/health
```

Visit http://localhost:8000/docs for interactive API docs.

## Understanding Your Results

### Visibility Score (0-100)

- **0-30**: Nearly invisible. Critical issues.
- **31-60**: Partially visible. Major gaps to fix.
- **61-80**: Good visibility. Room for improvement.
- **81-100**: Excellent visibility. Maintain and monitor.

### Priority Actions

The tool automatically ranks fixes by impact:

1. **HIGH severity**: Fix immediately
2. **MEDIUM severity**: Fix soon
3. **LOW severity**: Nice to have

## Next Steps

1. **Review the generated content** in your scan report
2. **Implement priority fixes** on your website
3. **Run monitoring** to track improvements:
   ```bash
   # Track over time
   python cli.py scan "Your Brand" "https://yourbrand.com"
   # Run weekly to monitor trends
   ```

4. **Analyze competitors**:
   ```python
   # Add competitor URLs to see what they're doing
   python cli.py scan "Your Brand" "https://yourbrand.com" \
     --competitors "https://competitor1.com" "https://competitor2.com"
   ```

## Common Issues

### "No API key found"
Add `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` to `.env` file.

### "Module not found"
Run `pip install -r requirements.txt` again.

### "Connection error"
Check your internet connection. The tool needs to:
- Call LLM APIs
- Crawl websites

### Scan is slow
Normal. A full scan:
- Tests 10-20 prompts
- Analyzes your website
- Generates content
- Takes 2-5 minutes

Use `quick` scan for faster results during testing.

## Tips

1. **Start with quick scan** to test setup
2. **Run full scan weekly** to track progress
3. **Implement fixes incrementally** - start with HIGH priority
4. **Monitor competitors monthly** to stay ahead
5. **Save scan reports** to compare over time

## Get Help

- API docs: http://localhost:8000/docs (when server is running)
- Full README: See README.md
- Issues: Open a GitHub issue

---

**You're ready to win AI search.** 🚀
