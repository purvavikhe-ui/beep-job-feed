"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "delhi": "New Delhi",
    "new delhi": "New Delhi",
    "navi mumbai": "Mumbai",
    "mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)


def normalize_city(city):
    if not city:
        return ""
    c = city.strip().lower()
    return CITY_ALIASES.get(c, city.strip().title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(str(url).strip().lower())
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city or same canonical url)."""
    seen, out = set(), []
    for j in jobs:
        company = str(j.get("company", "")).strip().lower()
        title = str(j.get("title", "")).strip().lower()
        city = normalize_city(j.get("city", "")).lower()
        url = _canonical_url(j.get("url", ""))

        keys = [("post", company, title, city)]
        if url:
            keys.append(("url", url))

        if not any(k in seen for k in keys):
            for k in keys:
                seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]
def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by optional city, role keyword, and fresher status."""
    items = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j.get("city", ""))) for j in dedupe(jobs)
    ]

    if city:
        target_city = normalize_city(city).lower()
        items = [j for j in items if normalize_city(j.get("city", "")).lower() == target_city]

    if role_contains:
        needle = str(role_contains).strip().lower()
        items = [
            j for j in items
            if needle in str(j.get("title", "")).lower()
            or needle in str(j.get("role", "")).lower()
        ]

    return items