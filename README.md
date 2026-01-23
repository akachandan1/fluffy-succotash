# 📦 AEO App - Answer Engine Optimization for eCommerce

**Make eCommerce brands show up as the answer in AI-powered search.**

When someone asks ChatGPT, Perplexity, or Google AI about products in your category, your brand should be the answer. This app makes that happen.

---

## 🎯 What This Does

### Core Features
1. **AI Visibility Scanner** - Test brand visibility across AI engines
2. **AEO Gap Analyzer** - Identify why you're invisible
3. **Content Generator** - Create AI-optimized content
4. **Product Optimizer** - Optimize SKUs for recommendations
5. **Monitoring Dashboard** - Track visibility over time
6. **Competitive Intelligence** - Analyze competitors

### 🚀 Advanced Features (NEW!)
7. **Citation Tracking** - Track when AI cites your URLs as sources ⭐
8. **Real-time API Testing** - Test actual ChatGPT/Claude APIs (not simulations) ⭐
9. **Question Discovery** - Find questions from Reddit, Quora, PAA ⭐
10. **Schema Audit** - Audit & generate structured data markup ⭐
11. **Entity Graph** - Map brand associations in AI responses
12. **Semantic Quality** - Analyze mention quality (not just quantity)
13. **Knowledge Base Audit** - Check Wikipedia, Wikidata presence
14. **Intent Clustering** - Optimize by search intent type
15. **E-E-A-T Analysis** - Analyze Google quality signals
16. **Distribution Strategy** - Optimize content distribution

**[📖 Complete Advanced Features Documentation →](./ADVANCED_FEATURES.md)**

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd fluffy-succotash

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
```

### Configuration

Edit `.env` file:

```bash
# Required: Add at least one LLM API key
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here

# Optional: Customize settings
DEFAULT_LLM_MODEL=gpt-4-turbo-preview
SIMULATION_PROMPTS_PER_SCAN=20
```

---

## 💻 Usage

### Option 0: Web UI (Recommended)

The easiest way to use the AEO App is through the web interface.

**Start Backend:**
```bash
# From project root
python -m src.main
# Backend runs at http://localhost:8000
```

**Start Frontend:**
```bash
# In a new terminal
cd frontend
npm install
npm run dev
# Frontend runs at http://localhost:3000
```

**Or use Docker:**
```bash
# Start both backend and frontend
docker-compose up
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

Then open http://localhost:3000 in your browser.

### Option 1: CLI (Fastest)

```bash
# Full AEO scan
python cli.py scan "Your Brand" "https://yourbrand.com" --categories "protein powder" "supplements"

# Quick visibility check
python cli.py quick "Your Brand" "supplements"

# Optimize a single product
python cli.py optimize "Whey Protein X" "High-quality whey protein isolate" "Your Brand"
```

### Option 2: API Server

```bash
# Start the server
python -m src.main

# Server runs at http://localhost:8000
# API docs at http://localhost:8000/docs
```

**API Endpoints:**

```bash
# Run full scan
POST /api/v1/scan
{
  "brand_input": {
    "brand_name": "Your Brand",
    "website_url": "https://yourbrand.com",
    "categories": ["supplements"],
    "competitor_urls": ["https://competitor.com"]
  },
  "scan_depth": "standard"
}

# Get visibility dashboard
GET /api/v1/visibility/{brand_name}

# Get visibility trend
GET /api/v1/visibility/{brand_name}/trend?days=30

# Quick scan
POST /api/v1/quick-scan?brand_name=YourBrand&category=supplements

# Generate content
POST /api/v1/generate-content
{
  "brand_name": "Your Brand",
  "website_url": "https://yourbrand.com",
  "categories": ["supplements"]
}
```

### Option 3: Python API

```python
import asyncio
from src.core.models import BrandInput
from src.modules.visibility_scanner import visibility_scanner
from src.modules.gap_analyzer import gap_analyzer
from src.modules.content_generator import content_generator

async def scan_brand():
    # Set up brand
    brand = BrandInput(
        brand_name="Your Brand",
        website_url="https://yourbrand.com",
        categories=["supplements", "protein powder"]
    )

    # Run visibility scan
    visibility = await visibility_scanner.scan_brand(brand)
    print(f"Visibility Score: {visibility.overall_score}/100")

    # Analyze gaps
    gaps = await gap_analyzer.analyze_gaps(brand, visibility)
    print(f"Found {len(gaps.gaps)} optimization gaps")

    # Generate content
    content = await content_generator.generate_content(brand, gaps, visibility)
    print(f"Generated {len(content)} content pieces")

asyncio.run(scan_brand())
```

---

## 📊 Core Modules

### 1. AI Visibility Scanner
Simulates real user prompts across AI engines to measure brand visibility.

**Metrics:**
- Overall visibility score (0-100)
- Score by AI engine (ChatGPT, Perplexity, Claude)
- Mention type (not mentioned / weak / strong / recommended)
- Missed question clusters

### 2. AEO Gap Analyzer
Identifies why your brand is invisible in AI responses.

**Detects:**
- Weak positioning ("best for" gaps)
- Insufficient FAQs
- Missing comparison content
- Weak trust signals
- Unstructured product data

### 3. Answer Engine Content Generator
Creates content AI engines actually use as answers.

**Generates:**
- FAQ blocks
- Comparison snippets
- "Best for X" explanations
- Brand credibility summaries
- Product explainers
- Schema markup (JSON-LD)

### 4. Product-Level AEO Optimizer
Optimizes every SKU for AI recommendations.

**For each product:**
- Problem it solves
- Who it's best for
- Why it's better than alternatives
- When NOT to buy it (builds trust)
- AI-ready summary

### 5. Competitive AEO Intelligence
Reverse-engineers competitors winning AI answers.

**Extracts:**
- Language patterns
- Content formats
- Authority signals
- Actionable replication plan

### 6. AI Search Monitoring
Tracks visibility changes over time.

**Features:**
- Visibility trend tracking
- Win/loss analysis
- Alert system for drops
- Dashboard with metrics

---

## 📁 Project Structure

```
fluffy-succotash/
├── src/
│   ├── core/
│   │   ├── config.py          # App configuration
│   │   └── models.py           # Pydantic data models
│   ├── modules/
│   │   ├── visibility_scanner.py
│   │   ├── gap_analyzer.py
│   │   ├── content_generator.py
│   │   ├── product_optimizer.py
│   │   ├── competitive_intelligence.py
│   │   └── monitoring.py
│   ├── services/
│   │   ├── llm_service.py      # Multi-LLM provider
│   │   ├── crawler.py          # Web crawler
│   │   └── prompt_simulator.py # AI response simulator
│   ├── api/
│   │   └── routes.py           # FastAPI routes
│   └── main.py                 # Application entry point
├── tests/                      # Unit tests
├── cli.py                      # CLI interface
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔧 Advanced Usage

### Custom Prompt Simulation

```python
from src.services.prompt_simulator import prompt_simulator
from src.core.models import AIEngine

# Simulate specific prompts
prompts = [
    "Best protein powder for beginners",
    "Is [Your Brand] worth it?"
]

results = await prompt_simulator.batch_simulate(
    prompts,
    [AIEngine.CHATGPT, AIEngine.PERPLEXITY],
    "Your Brand"
)
```

### Monitoring & Alerts

```python
from src.modules.monitoring import monitoring

# Track visibility over time
score = await monitoring.track_visibility(brand_input)

# Get trend data
trend = monitoring.get_visibility_trend("Your Brand", days=30)

# Detect changes
alerts = monitoring.detect_changes("Your Brand", threshold=10.0)
```

### Competitor Analysis

```python
from src.modules.competitive_intelligence import competitive_intelligence

brand = BrandInput(
    brand_name="Your Brand",
    website_url="https://yourbrand.com",
    competitor_urls=[
        "https://competitor1.com",
        "https://competitor2.com"
    ]
)

# Analyze competitors
analyses = await competitive_intelligence.analyze_competitors(brand)

# Compare
comparison = await competitive_intelligence.compare_brand_vs_competitors(
    brand, analyses
)
```

---

## 🎯 Metrics That Matter

Forget vanity metrics. Track:

- **% of prompts where brand is mentioned**
- **% of prompts where brand is recommended**
- **Category-level visibility**
- **Visibility trend (up/down)**
- **Competitor gap**

---

## 🛠️ Tech Stack

- **FastAPI** - Web framework
- **Python 3.10+** - Core language
- **OpenAI / Anthropic** - LLM providers
- **BeautifulSoup / httpx** - Web crawling
- **ChromaDB** - Vector storage
- **Pydantic** - Data validation
- **Uvicorn** - ASGI server

---

## 🧪 Testing

```bash
# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

---

## 📈 Roadmap

- [ ] Real-time AI engine monitoring (live API integration)
- [ ] Shopify / WooCommerce integration
- [ ] Automated content publishing
- [ ] Multi-language support
- [ ] Visual dashboard UI
- [ ] Webhook alerts
- [ ] A/B testing for content
- [ ] Citation tracking

---

## 🤝 Contributing

Contributions welcome! This is a builder-grade tool. Keep it:

- **Simple** - No over-engineering
- **Practical** - Real-world use cases
- **Fast** - Performance matters
- **Clear** - No jargon, no BS

---

## 📄 License

MIT License - Use it, fork it, build with it.

---

## 💡 Philosophy

**This is NOT:**
- Another SEO tool
- A content marketing platform
- A keyword tracker

**This IS:**
- The operating system for being recommended by AI
- A practical tool for winning AI search
- Built for results, not vanity metrics

---

## 🆘 Support

Found a bug? Have a feature request?

1. Check existing issues
2. Open a new issue with details
3. Or submit a PR

---

## 🎓 Learn More

- [AEO vs SEO: What's Different?](docs/aeo-vs-seo.md)
- [Best Practices for AI Visibility](docs/best-practices.md)
- [API Documentation](http://localhost:8000/docs)

---

**Built for builders who ship.**

No fluff. Just results.
