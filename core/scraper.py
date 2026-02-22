import hashlib
import requests
import logging
from datetime import datetime
from bs4 import BeautifulSoup
from django.utils import timezone

from core.models import University, Opportunity, ScrapeLog

logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ),
    'Accept-Language': 'en-US,en;q=0.9',
}

REQUEST_TIMEOUT = 15

KEYWORDS = {
    'internship':  ['intern', 'internship', 'summer program', 'industrial training'],
    'scholarship': ['scholarship', 'financial aid', 'grant', 'award', 'tuition'],
    'fellowship':  ['fellowship', 'fellow', 'postdoc', 'postdoctoral'],
    'research':    ['research', 'lab', 'laboratory', 'phd', 'doctoral', 'thesis'],
}


# ================================================================
# HELPER FUNCTIONS
# ================================================================

def generate_hash(content: str) -> str:
    """Generate an MD5 hash of page content for change detection."""
    return hashlib.md5(content.encode('utf-8', errors='ignore')).hexdigest()


def classify_opportunity(title: str, description: str) -> str:
    """Return category string based on keyword matching in title and description."""
    text = (title + ' ' + description).lower()
    for category, keywords in KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return category
    return 'other'


def fetch_page(url: str):
    """Fetch a web page and return the HTML string, or None on failure."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error fetching: {url}")
        return None
    except requests.exceptions.Timeout:
        logger.error(f"Timeout fetching: {url}")
        return None
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error {e} fetching: {url}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error fetching {url}: {e}")
        return None


def save_opportunity(university_obj, title, description, link, date_posted=''):
    """Save a new opportunity; skips duplicates. Returns True if saved."""
    title       = title.strip()[:490] if title else 'Untitled'
    description = description.strip()[:2000] if description else ''
    link        = link.strip() if link else ''
    date_posted = date_posted.strip()[:100] if date_posted else ''

    if not link:
        return False

    if Opportunity.objects.filter(link=link).exists():
        return False

    category = classify_opportunity(title, description)

    # Create and save
    Opportunity.objects.create(
        university=university_obj,
        title=title,
        description=description,
        link=link,
        date_posted=date_posted,
        scraped_at=timezone.now(),
        is_new=True,
        category=category,
    )
    return True


def log_scrape(university_obj, status, message=''):
    """Write a scrape log entry to the database."""
    ScrapeLog.objects.create(
        university=university_obj,
        status=status,
        timestamp=timezone.now(),
        message=message,
    )


def has_content_changed(university_obj, new_content: str) -> bool:
    """Return True if page content hash differs from stored hash; updates stored hash."""
    new_hash = generate_hash(new_content)
    old_hash = university_obj.content_hash

    if new_hash != old_hash:
        university_obj.content_hash = new_hash
        university_obj.save(update_fields=['content_hash'])
        return True
    return False


def scrape_harvard(html: str, base_url: str) -> list:
    soup = BeautifulSoup(html, 'lxml')
    results = []

    items = soup.find_all(['article', 'div'], class_=lambda c: c and (
        'view' in c.lower() or 'item' in c.lower() or 'result' in c.lower()
    ))

    if not items:
        items = soup.find_all('li')

    for item in items[:20]:
        title_tag = item.find(['h1', 'h2', 'h3', 'h4', 'strong', 'a'])
        if not title_tag:
            continue

        title = title_tag.get_text(strip=True)
        if len(title) < 5:
            continue

        link_tag = item.find('a', href=True)
        if link_tag:
            href = link_tag['href']
            if href.startswith('/'):
                link = base_url.rstrip('/') + href
            elif href.startswith('http'):
                link = href
            else:
                continue
        else:
            continue

        desc_tag = item.find('p')
        description = desc_tag.get_text(strip=True) if desc_tag else ''

        results.append({
            'title': title,
            'description': description,
            'link': link,
            'date': '',
        })

    return results


def scrape_generic(html: str, base_url: str, university_name: str) -> list:
    soup = BeautifulSoup(html, 'lxml')
    results = []
    seen_links = set()

    containers = soup.find_all(['li', 'article', 'div'], limit=100)

    for container in containers:
        heading = container.find(['h2', 'h3', 'h4', 'h5'])
        link_tag = container.find('a', href=True)

        if not heading or not link_tag:
            continue

        title = heading.get_text(strip=True)
        if len(title) < 8:
            continue

        href = link_tag['href']
        if href.startswith('/'):
            link = base_url.rstrip('/') + href
        elif href.startswith('http'):
            link = href
        else:
            continue

        if link in seen_links:
            continue
        seen_links.add(link)

        p_tag = container.find('p')
        description = p_tag.get_text(strip=True)[:500] if p_tag else ''

        time_tag = container.find('time')
        date = time_tag.get('datetime', time_tag.get_text(strip=True)) if time_tag else ''

        results.append({
            'title': title,
            'description': description,
            'link': link,
            'date': date,
        })

        if len(results) >= 15:
            break

    return results


def scrape_yale(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Yale')


def scrape_princeton(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Princeton')


def scrape_columbia(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Columbia')


def scrape_penn(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Penn')


def scrape_brown(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Brown')


def scrape_dartmouth(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Dartmouth')


def scrape_cornell(html: str, base_url: str) -> list:
    return scrape_generic(html, base_url, 'Cornell')


SCRAPER_MAP = {
    'harvard':    scrape_harvard,
    'yale':       scrape_yale,
    'princeton':  scrape_princeton,
    'columbia':   scrape_columbia,
    'pennsylvania': scrape_penn,
    'brown':      scrape_brown,
    'dartmouth':  scrape_dartmouth,
    'cornell':    scrape_cornell,
}


def get_scraper_function(university_name: str):
    """Return scraper function for the given university name, falling back to generic."""
    name_lower = university_name.lower()
    for key, func in SCRAPER_MAP.items():
        if key in name_lower:
            return func
    return scrape_generic


def scrape_university(university_id: int) -> dict:
    """Run the full scrape pipeline for one university and return a result dict."""
    try:
        uni = University.objects.get(pk=university_id)
    except University.DoesNotExist:
        return {'status': 'failed', 'new_count': 0, 'message': 'University not found'}

    logger.info(f"Scraping: {uni.name} → {uni.website_url}")
    html = fetch_page(uni.website_url)

    if html is None:
        message = f"Failed to fetch page for {uni.name}"
        log_scrape(uni, 'failed', message)
        # Update last_checked anyway
        uni.last_checked = timezone.now()
        uni.save(update_fields=['last_checked'])
        return {'status': 'failed', 'new_count': 0, 'message': message}

    changed = has_content_changed(uni, html)

    uni.last_checked = timezone.now()
    uni.save(update_fields=['last_checked'])

    if not changed:
        message = f"No changes detected for {uni.name}"
        logger.info(message)
        log_scrape(uni, 'no_change', message)
        return {'status': 'no_change', 'new_count': 0, 'message': message}

    scraper_func = get_scraper_function(uni.name)

    from urllib.parse import urlparse
    parsed = urlparse(uni.website_url)
    base_url = f"{parsed.scheme}://{parsed.netloc}"

    opportunities = scraper_func(html, base_url)

    new_count = 0
    for opp in opportunities:
        saved = save_opportunity(
            university_obj=uni,
            title=opp.get('title', ''),
            description=opp.get('description', ''),
            link=opp.get('link', ''),
            date_posted=opp.get('date', ''),
        )
        if saved:
            new_count += 1

    message = f"Scraped {uni.name}: {new_count} new opportunities found."
    logger.info(message)
    log_scrape(uni, 'success', message)

    return {'status': 'success', 'new_count': new_count, 'message': message}


def scrape_all_universities() -> list:
    """Scrape all universities in the database. Called by the scheduler."""
    universities = University.objects.all()
    results = []

    for uni in universities:
        logger.info(f"Starting scheduled scrape for: {uni.name}")
        result = scrape_university(uni.pk)
        results.append({'university': uni.name, **result})

    return results
