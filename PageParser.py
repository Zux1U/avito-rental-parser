from selenium import webdriver
from bs4 import BeautifulSoup

from url_utils import get_main_page, MAX_PAGES


class PageParser:
    def options(self, *ops):
        op = webdriver.ChromeOptions()
        for argument in ops:
            op.add_argument(argument)
        return op

    def fetch_page_source(self, driver, link: str) -> str:
        driver.get(link)
        return driver.page_source

    def extract_links(self, html: str) -> list:
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        for a_tag in soup.find_all('a', href=True):
            links.append(a_tag['href'])
        return links

    def save_links_to_file(self, links, filename):
        with open(filename, 'a') as f:
            for link in links:
                f.write(link + "\n")

    def getPrettyInfo(self, driver, link: str) -> str:
        html_source = self.fetch_page_source(driver, link)
        soup = BeautifulSoup(html_source, 'html.parser')
        content = soup.prettify()
        return content


if __name__ == "__main__":
    parser = PageParser()
    options = parser.options("--headless")
    with webdriver.Chrome(options=options) as driver:
        all_links = set()
        for number in range(MAX_PAGES):
            link = get_main_page(number + 1)
            html_source = parser.fetch_page_source(driver, link)
            links = parser.extract_links(html_source)
            print(number, " сохранил ссылок ", len(links))
            all_links.update(links)

        unique_links = list(all_links)
        parser.save_links_to_file(unique_links, 'links.txt')
        print(f"Сохранено {len(unique_links)} уникальных ссылок")
