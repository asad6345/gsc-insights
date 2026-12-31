# GSC Insights

![tests](https://github.com/asad6345/gsc-insights/actions/workflows/tests.yml/badge.svg)

Find keyword opportunities in a Google Search Console export. No dependencies, and your data stays on your computer.

## What it does

- **Striking distance:** queries in positions 4-20 with real impressions
- **Low CTR:** queries with under half the typical CTR of *your own* queries at the same position, with estimated missed clicks
- **Cannibalization:** queries where two or more pages each get at least 20% of impressions

## Install

Requires Python 3.9 or later. Automatic tests run on 3.13 and 3.14.

```bash
git clone https://github.com/asad6345/gsc-insights.git
cd gsc-insights
```

## Usage

```bash
python gsc_insights.py examples/sample.csv
python gsc_insights.py export.csv --min-impressions 200 --exclude yourbrand
```

## Good to know

- Needs query, clicks, impressions and position columns. The `Queries.csv` from the Search Console interface works.
- Cannibalization also needs a page column. The interface does not export query and page together, so use the Search Console API or a Looker Studio export.
- The CTR check needs at least 5 queries at a position. Missed clicks are an estimate, not a forecast.
- Several pages ranking for one query is not always a problem. Check the intent first.

## Tests

```bash
pip install pytest
pytest
```

## Related tools

- [Log File Analyzer](https://github.com/asad6345/log-file-analyzer)
- [Schema Validator](https://github.com/asad6345/schema-validator)
- [Internal Link Graph](https://github.com/asad6345/internal-link-graph)
- [Hreflang Checker](https://github.com/asad6345/hreflang-checker)
- [Redirect Mapper](https://github.com/asad6345/redirect-mapper)
- [Technical SEO Audit Tool](https://github.com/asad6345/technical-seo-audit-tool)

## Author

Designed by **Asad Sharif**, technical SEO specialist.
