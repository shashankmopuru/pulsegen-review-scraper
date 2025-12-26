# SaaS Review Scraper

This script scrapes product reviews for a specified company from G2, Capterra, and GetApp within a given date range, and outputs them to a JSON file.

## Features
- Supports G2, Capterra, and GetApp
- Filters reviews by date
- Handles pagination
- Outputs reviews in JSON format with fields: title, description, date, reviewer, rating

## Requirements
- Python 3.7+
- Install dependencies:
  ```
  pip install -r requirements.txt
  ```

## Usage
Run the script from the command line:

```
python saas_review_scraper.py --company "COMPANY_NAME" --start-date YYYY-MM-DD --end-date YYYY-MM-DD --source SOURCE [--output output.json]
```

- `--company`: Name of the company (e.g., "Slack")
- `--start-date`: Start date for reviews (e.g., 2023-01-01)
- `--end-date`: End date for reviews (e.g., 2023-12-31)
- `--source`: Review source, one of: `g2`, `capterra`, `getapp`
- `--output`: (Optional) Output JSON file name (default: `reviews.json`)

### Example
```
python saas_review_scraper.py --company "Slack" --start-date 2023-01-01 --end-date 2023-12-31 --source g2 --output slack_g2_reviews.json
```

## Output
The output JSON file will contain an array of reviews, each with:
- `title`
- `description`
- `date`
- `reviewer`
- `rating`

## Notes
- The script uses a naive slug conversion for URLs (lowercase, spaces to dashes). If it fails to find reviews, verify the slug or adjust the script.
- For best results, use official company names as listed on the review platforms.
- Review site HTML structures may change. If scraping fails, inspect the site and update selectors in the script.

## Sample Output
```
[
  {
    "title": "Great collaboration tool",
    "description": "Slack has improved our team's communication...",
    "date": "Jan 10, 2023",
    "reviewer": "John Doe",
    "rating": "5"
  },
  ...
]
```
