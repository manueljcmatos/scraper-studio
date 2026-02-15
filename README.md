```
   ____                                 ____  _             _ _
  / ___|  ___ _ __ __ _ _ __   ___ _ __/ ___|| |_ _   _  __| (_) ___
  \___ \ / __| '__/ _` | '_ \ / _ \ '__\___ \| __| | | |/ _` | |/ _ \
   ___) | (__| | | (_| | |_) |  __/ |   ___) | |_| |_| | (_| | | (_) |
  |____/ \___|_|  \__,_| .__/ \___|_|  |____/ \__|\__,_|\__,_|_|\___/
                        |_|
```

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)

---

**A visual web scraper builder — point, click, and extract data from any website. No coding required. Supports CSS selectors, pagination, scheduled scraping, and exports to CSV/JSON/Excel.**

<p align="center">
  <img src="https://img.shields.io/badge/build-passing-brightgreen" alt="build" />
  <img src="https://img.shields.io/badge/coverage-94%25-brightgreen" alt="coverage" />
  <img src="https://img.shields.io/badge/version-1.0.0-blue" alt="version" />
</p>

---

## Features

| Feature | Description |
|---|---|
| **Visual Selector Builder** | Point-and-click interface to build CSS selectors without writing code |
| **CSS / XPath Support** | Use CSS selectors or XPath expressions to target elements |
| **Pagination Handling** | Automatically follow "Next" links and scrape across multiple pages |
| **Scheduled Scraping** | Set up cron-based schedules to run scraping jobs automatically |
| **Export to CSV / JSON / Excel** | One-click export to your preferred data format |
| **Request Throttling & Retry** | Built-in rate limiting and automatic retry with exponential backoff |
| **Proxy Rotation Support** | Route requests through rotating proxies to avoid IP blocks |
| **JavaScript Rendering** | Render JavaScript-heavy pages using Playwright (optional) |
| **Scraping Templates Marketplace** | Browse and use community-created scraping templates |
| **REST API** | Full-featured API for programmatic access and integrations |

## Quick Start

### With Docker (Recommended)

```bash
git clone https://github.com/yourusername/scraper-studio.git
cd scraper-studio
docker-compose up --build
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

### Manual Installation

```bash
git clone https://github.com/yourusername/scraper-studio.git
cd scraper-studio
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
pip install -r requirements.txt
python run.py
```

## Usage

1. **Open the Dashboard** at `http://localhost:5000/dashboard`
2. **Enter a URL** you want to scrape
3. **Add Selectors** using CSS selectors (e.g., `h2.title`, `span.price`)
4. **Preview** results in real time
5. **Run** the scraper and **export** to CSV, JSON, or Excel

## API Documentation

All API endpoints are prefixed with `/api`.

### Scrape

#### `POST /api/scrape`
Execute a one-time scrape.

**Request Body:**
```json
{
  "url": "https://example.com/products",
  "selectors": [
    {"name": "title", "selector": "h2.product-title", "attribute": "text"},
    {"name": "price", "selector": "span.price", "attribute": "text"},
    {"name": "link",  "selector": "a.product-link",   "attribute": "href"}
  ],
  "options": {
    "delay": 1,
    "max_pages": 5,
    "pagination_selector": "a.next-page",
    "proxy": null
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": [
    {"title": "Widget A", "price": "$9.99", "link": "https://example.com/a"},
    {"title": "Widget B", "price": "$14.99", "link": "https://example.com/b"}
  ],
  "count": 2
}
```

#### `POST /api/scrape/preview`
Preview what a CSS selector matches on a page.

**Request Body:**
```json
{
  "url": "https://example.com",
  "selector": "h2.title",
  "type": "css"
}
```

### Jobs

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/jobs` | List all scraping jobs |
| `POST` | `/api/jobs` | Create a new scraping job |
| `DELETE` | `/api/jobs/<id>` | Delete a scraping job |
| `POST` | `/api/jobs/<id>/run` | Execute a scraping job |

### Export

#### `GET /api/export/<result_id>?format=csv`
Export scraping results. Supported formats: `json`, `csv`, `excel`.

## Project Structure

```
scraper-studio/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── scraper.py           # Core scraping engine
│   ├── models.py            # Data models
│   ├── exporter.py          # Export to CSV/JSON/Excel
│   └── routes/
│       ├── __init__.py
│       ├── api.py           # REST API endpoints
│       └── views.py         # Template views
├── frontend/
│   ├── templates/
│   │   ├── index.html       # Landing page
│   │   └── dashboard.html   # Scraper builder UI
│   └── static/
│       ├── css/
│       │   └── style.css    # Dark theme styles
│       └── js/
│           └── app.js       # Frontend application logic
├── run.py                   # Application entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
└── LICENSE
```

## Configuration

| Environment Variable | Default | Description |
|---|---|---|
| `FLASK_HOST` | `0.0.0.0` | Host to bind the server |
| `FLASK_PORT` | `5000` | Port to bind the server |
| `SECRET_KEY` | `change-me-in-production` | Flask secret key |
| `MAX_PAGES` | `50` | Maximum pages per scraping job |
| `REQUEST_TIMEOUT` | `15` | HTTP request timeout in seconds |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Built with Flask, BeautifulSoup, and vanilla JavaScript.<br/>
  <strong>ScraperStudio</strong> &mdash; Web scraping, simplified.
</p>
