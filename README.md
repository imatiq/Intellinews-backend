# IntelliNews

IntelliNews is a Flask-based backend system that scrapes news from multiple English sources, processes and classifies the content using NLP models, and provides intelligent search, summarization, and question-answering over the collected articles using a FAISS-based retrieval pipeline.

## Features

- **Multi-source News Scraping** — Automated scrapers for major English news outlets (The Nation, Tribune, Geo News, Dawn News, Pak Air Times).
- **Content Classification** — Automatic categorization of scraped articles using zero-shot classification (candidate labels).
- **Summarization** — Article summarization pipeline.
- **Keyword & Date Extraction** — Extracts key terms and relevant dates from articles for better indexing.
- **Semantic Search & Q&A** — FAISS-powered vector search over article embeddings, enabling natural-language question answering across the news archive.
- **User & Role Management** — Authentication, role-based access control, and user-specific features.
- **Bookmarks & Filters** — Save articles and filter news by category, source, or date.

## Project Structure

```
Intellinews-backend/
├── .idea/                          # IDE project files
├── .gitignore
└── Intellinews/                    # Main application package
    ├── app.py                      # Flask application entry point
    ├── requirements.txt
    ├── .gitignore
    ├── README.md
    │
    ├── Config/
    │   └── db_config.py            # Database configuration
    │
    ├── Files/
    │   └── common_date_phrases.json  # Static reference data for date extraction
    │
    ├── models/
    │   └── Load_models.py          # Loads NLP/ML models used across the pipeline
    │
    ├── routes/                     # Flask route definitions / API endpoints
    │   ├── BookMark_routes.py
    │   ├── category_routes.py
    │   ├── news_routes.py
    │   ├── qa_routes.py
    │   ├── role_routes.py
    │   ├── site_routes.py
    │   └── user_routes.py
    │
    ├── controllers/                # Business logic
    │   ├── BoobkMark_controller.py
    │   ├── category_controller.py
    │   ├── filters_controller.py
    │   ├── news_controller.py
    │   ├── NewsSummery.py
    │   ├── qa_controller.py
    │   ├── role_controller.py
    │   ├── searching.py
    │   ├── site_controller.py
    │   ├── user_controller.py
    │   └── last_indexed_id.txt     # Runtime state (last indexed article ID)
    │
    ├── Utiles/
    │   ├── ExtractKeyWords.py
    │   ├── Extract_dates.py
    │   ├── Summerize.py
    │   ├── SummerizeAndClassify.py
    │   ├── Candidate_Labels.py
    │   └── Pre-processing.py
    │
    └── Scrapping/
        ├── RunAllScrapers.py       # Orchestrates all scrapers
        ├── Components/             # Shared scraping utilities
        │   ├── CheckIneternet.py
        │   ├── LastScrapedDate.py
        │   ├── NewsClassification.py
        │   ├── Upload_in_db.py
        │   ├── UrduSummerizer.py
        │   └── get_Links.py
        └── English/                # English news source scrapers
            ├── DownNewsScrapper.py
            ├── GeoNewsScraper.py
            ├── PmairTimesScraper.py
            ├── TheNationScraper.py
            └── tribunescraper.py
```

## Tech Stack

- **Backend:** Python, Flask
- **NLP/ML:** Hugging Face Transformers (classification & summarization), FAISS (vector search)
- **Database:** Configured via `Config/db_config.py` SQL server
- **Scraping:** Custom scrapers per news source

## Getting Started

### Prerequisites

- Python 3.12
- pip

### Installation

```bash
git clone https://github.com/imatiq/Intellinews-backend.git
cd Intellinews-backend/Intellinews
pip install -r requirements.txt
```

### Configuration

Update `Config/db_config.py` with your database credentials before running the app.

### Running the App

```bash
python app.py
```

### Running the Scrapers

```bash
python Scrapping/RunAllScrapers.py
```

## Notes

- Large generated artifacts (FAISS index files, embedding metadata, `__pycache__`) are excluded from version control via `.gitignore` and are generated locally when the app/scrapers are run.

## License

This project is currently unlicensed. Add a license file if you plan to open-source it.
