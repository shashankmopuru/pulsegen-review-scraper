import argparse
import json
from datetime import datetime

import requests
from bs4 import BeautifulSoup
import time

def parse_args():
    parser = argparse.ArgumentParser(description="Scrape SaaS app reviews from G2, Capterra, and more.")
    parser.add_argument('--company', required=True, help='Company name to search reviews for')
    parser.add_argument('--slug', required=False, help='Optional: exact slug for the review URL (overrides automatic slug)')
    parser.add_argument('--start-date', required=True, help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', required=True, help='End date (YYYY-MM-DD)')
    parser.add_argument('--source', required=True, choices=['g2', 'capterra', 'getapp'], help='Review source: g2, capterra, or getapp')
    parser.add_argument('--output', default='reviews.json', help='Output JSON file')
    return parser.parse_args()


def main():
    args = parse_args()
    company = args.company
    slug = args.slug
    start_date = args.start_date
    end_date = args.end_date
    source = args.source
    output = args.output

    # Validate dates
    try:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        if start_dt > end_dt:
            raise ValueError('Start date must be before end date')
    except Exception as e:
        print(f"Invalid date format: {e}")
        return

    if source == "g2":
        reviews = scrape_g2_reviews(company, start_dt, end_dt, slug)
    elif source == "capterra":
        reviews = scrape_capterra_reviews(company, start_dt, end_dt, slug)
    elif source == "getapp":
        reviews = scrape_getapp_reviews(company, start_dt, end_dt, slug)
    else:
        print(f"Unsupported source: {source}")
        return

    if not reviews:
        print("Warning: No reviews found. Check the company name, slug, or date range.")
        return

    with open(output, 'w', encoding='utf-8') as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(reviews)} reviews to {output}")



def scrape_g2_reviews(company_name, start_dt, end_dt, slug=None):
    """
    Scrape G2 reviews for a company between start_dt and end_dt.
    Returns a list of dicts with fields: title, description, date, reviewer, rating, etc.
    """
    # Step 1: Use provided slug or fallback
    if not slug:
        slug = company_name.strip().lower().replace(' ', '-')
    base_url = f"https://www.g2.com/products/{slug}/reviews"
    reviews = []
    page = 1
    while True:
        url = f"{base_url}?page={page}"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, 'html.parser')
        review_cards = soup.find_all('div', {'class': 'paper paper--white mb-16'})
        if not review_cards:
            break
        for card in review_cards:
            try:
                title_tag = card.find('h3', {'class': 'review-title'})
                title = title_tag.text.strip() if title_tag else None
                desc_tag = card.find('div', {'class': 'review-body'})
                description = desc_tag.text.strip() if desc_tag else None
                date_tag = card.find('span', {'class': 'review-date'})
                date_str = date_tag.text.strip() if date_tag else None
                reviewer_tag = card.find('span', {'class': 'user-name'})
                reviewer = reviewer_tag.text.strip() if reviewer_tag else None
                rating_tag = card.find('span', {'class': 'star-rating'})
                rating = rating_tag['data-rating'] if rating_tag and rating_tag.has_attr('data-rating') else None
                # Parse date
                review_date = None
                if date_str:
                    try:
                        review_date = datetime.strptime(date_str, '%b %d, %Y')
                    except:
                        pass
                # Filter by date
                if review_date and (start_dt <= review_date <= end_dt):
                    reviews.append({
                        'title': title,
                        'description': description,
                        'date': date_str,
                        'reviewer': reviewer,
                        'rating': rating
                    })
            except Exception as e:
                continue
        # Stop if no next page or if all reviews are before start_dt
        next_btn = soup.find('a', {'rel': 'next'})
        if not next_btn:
            break
        page += 1
        time.sleep(1)  # Be polite
    return reviews

def scrape_capterra_reviews(company_name, start_dt, end_dt, slug=None):
    """
    Scrape Capterra reviews for a company between start_dt and end_dt.
    Returns a list of dicts with fields: title, description, date, reviewer, rating, etc.
    """
    if not slug:
        slug = company_name.strip().lower().replace(' ', '-')
    base_url = f"https://www.capterra.com/p/{slug}/reviews/"
    reviews = []
    page = 1
    while True:
        url = f"{base_url}?page={page}"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, 'html.parser')
        review_cards = soup.find_all('div', {'class': 'review-card'})
        if not review_cards:
            break
        for card in review_cards:
            try:
                title_tag = card.find('div', {'class': 'review-title'})
                title = title_tag.text.strip() if title_tag else None
                desc_tag = card.find('div', {'class': 'review-content'})
                description = desc_tag.text.strip() if desc_tag else None
                date_tag = card.find('span', {'class': 'review-date'})
                date_str = date_tag.text.strip() if date_tag else None
                reviewer_tag = card.find('span', {'class': 'reviewer-name'})
                reviewer = reviewer_tag.text.strip() if reviewer_tag else None
                rating_tag = card.find('span', {'class': 'overall-rating'})
                rating = rating_tag.text.strip() if rating_tag else None
                # Parse date
                review_date = None
                if date_str:
                    try:
                        review_date = datetime.strptime(date_str, '%B %d, %Y')
                    except:
                        pass
                # Filter by date
                if review_date and (start_dt <= review_date <= end_dt):
                    reviews.append({
                        'title': title,
                        'description': description,
                        'date': date_str,
                        'reviewer': reviewer,
                        'rating': rating
                    })
            except Exception:
                continue
        # Stop if no next page
        next_btn = soup.find('a', {'rel': 'next'})
        if not next_btn:
            break
        page += 1
        time.sleep(1)  # Be polite
    return reviews

def scrape_getapp_reviews(company_name, start_dt, end_dt, slug=None):
    """
    Scrape GetApp reviews for a company between start_dt and end_dt.
    Returns a list of dicts with fields: title, description, date, reviewer, rating, etc.
    """
    if not slug:
        slug = company_name.strip().lower().replace(' ', '-')
    base_url = f"https://www.getapp.com/reviews/{slug}/"
    reviews = []
    page = 1
    while True:
        url = f"{base_url}?page={page}"
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, 'html.parser')
        review_cards = soup.find_all('div', {'class': 'review-card'})
        if not review_cards:
            break
        for card in review_cards:
            try:
                title_tag = card.find('div', {'class': 'review-title'})
                title = title_tag.text.strip() if title_tag else None
                desc_tag = card.find('div', {'class': 'review-content'})
                description = desc_tag.text.strip() if desc_tag else None
                date_tag = card.find('span', {'class': 'review-date'})
                date_str = date_tag.text.strip() if date_tag else None
                reviewer_tag = card.find('span', {'class': 'reviewer-name'})
                reviewer = reviewer_tag.text.strip() if reviewer_tag else None
                rating_tag = card.find('span', {'class': 'overall-rating'})
                rating = rating_tag.text.strip() if rating_tag else None
                # Parse date
                review_date = None
                if date_str:
                    try:
                        review_date = datetime.strptime(date_str, '%B %d, %Y')
                    except:
                        pass
                # Filter by date
                if review_date and (start_dt <= review_date <= end_dt):
                    reviews.append({
                        'title': title,
                        'description': description,
                        'date': date_str,
                        'reviewer': reviewer,
                        'rating': rating
                    })
            except Exception:
                continue
        # Stop if no next page
        next_btn = soup.find('a', {'rel': 'next'})
        if not next_btn:
            break
        page += 1
        time.sleep(1)  # Be polite
    return reviews

if __name__ == "__main__":
    main()

