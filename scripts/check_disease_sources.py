import requests

from bs4 import BeautifulSoup

from leptosense.utils.logger import get_logger

logger = get_logger(__name__)

SOURCES = {
    "epidemiology_unit": "https://www.epid.gov.lk/",
    "weekly_reports": "https://www.epid.gov.lk/weekly-epidemiological-report",
}

def check_source(name, url):
    print(f"\nChecking: {name}")
    print(f"URL: {url}")

    try:
        response = requests.get(
            url,
            timeout=30,
            headers={
                "User-Agent": "Mozilla/5.0 LeptoSense Research Project"
            },
        )

        print("Status code:", response.status_code)
        print("Page accessible:", response.ok)

        if response.ok:
            soup = BeautifulSoup(
                response.text,
                "html.parser",
            )

            title = soup.title.string if soup.title else "No title"

            print("Page title:", title.strip())

            links = soup.find_all("a", href=True)

            report_links = [
                link
                for link in links
                if any(
                    word in link.get_text(" ", strip=True).lower()
                    for word in ["weekly", "epidemiological", "report"]
                )
            ]

            print("Relevant links found:", len(report_links))

            for link in report_links[:10]:
                print(
                    link.get_text(" ", strip=True),
                    "->",
                    link["href"],
                )

    except requests.RequestException as error:
        logger.exception("Source check failed: %s", name)
        print("ERROR:", error)


if __name__ == "__main__":
    for name, url in SOURCES.items():
        check_source(name, url)
