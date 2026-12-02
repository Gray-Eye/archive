import random
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

from src.boards.base import BoardScraper, RawOffer


class Indeed(BoardScraper):
    board_name = "indeed"
    base_url = "https://www.indeed.com"

    def __init__(self):
        self._robots = RobotFileParser()
        self._robots.set_url(urljoin(self.base_url, "/robots.txt"))
        try:
            self._robots.read()
        except Exception:
            pass

    def robots_check(self, url: str) -> bool:
        return self._robots.can_fetch("*", url)

    def search(self, query: str, location: str = "", max_pages: int = 5) -> list[RawOffer]:
        results: list[RawOffer] = []
        for page in range(max_pages):
            params = {
                "q": query,
                "l": location,
                "start": page * 10,
            }
            url = f"{self.base_url}/jobs"
            response = requests.get(url, params=params, timeout=30)
            if not response.ok:
                raise ConnectionError(f"Indeed returned {response.status_code} for {url}")

            page_offers = self._parse_search_results(response.text)
            if not page_offers:
                break

            results.extend(page_offers)
            print(f"[Indeed] page {page + 1} — {len(results)} offers found so far")

            if page < max_pages - 1:
                time.sleep(random.uniform(2, 5))

        return results

    def _parse_search_results(self, html: str) -> list[RawOffer]:
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select("[data-jk]")
        offers: list[RawOffer] = []

        for card in cards:
            jk = card.get("data-jk")
            if not jk:
                continue

            title_el = card.select_one("h2.jobTitle a")
            title = title_el.get_text(strip=True) if title_el else ""

            company_el = card.select_one("[data-testid='company-name']")
            company = company_el.get_text(strip=True) if company_el else ""

            location_el = card.select_one("[data-testid='text-location']")
            location = location_el.get_text(strip=True) if location_el else ""

            snippet_el = card.select_one(".job-snippet")
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""

            source_url = f"{self.base_url}/viewjob?jk={jk}"
            raw_text = f"{title} at {company} in {location}. {snippet}"

            offers.append(
                RawOffer(
                    source_url=source_url,
                    board=self.board_name,
                    raw_html=str(card),
                    raw_text=raw_text.strip(),
                )
            )

        return offers

    def get_detail(self, url: str) -> RawOffer:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        title_el = soup.select_one("h1.jobsearch-JobInfoHeader-title")
        title = title_el.get_text(strip=True) if title_el else ""

        company_el = soup.select_one(".jobsearch-JobInfoHeader-company")
        company = company_el.get_text(strip=True) if company_el else ""

        desc_el = soup.select_one("#jobDescriptionText")
        desc = desc_el.get_text(strip=True) if desc_el else ""

        raw_text = f"{title} at {company}. {desc}".strip()

        return RawOffer(
            source_url=url,
            board=self.board_name,
            raw_html=response.text,
            raw_text=raw_text,
        )
