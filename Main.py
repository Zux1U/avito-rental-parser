import time
from typing import List
from selenium import webdriver
import csv

from ApartmentParser import ApartmentParser
from PageParser import PageParser
from url_utils import AVITO_URL


def read_links(file_path: str) -> List[str]:
    with open(file_path, 'r') as f:
        return [line.strip() for line in f.readlines()]


def write_to_tsv(links: List[str], file_path: str, start_index: int = 1):
    page_parser = PageParser()
    options = page_parser.options()
    i = 0
    kapcha = -1
    with open("kapchas.txt", 'a') as kapchas_file:
        with open(file_path, 'a', newline='', encoding='utf-8') as f:  # ← добавили encoding
            writer = csv.writer(f, delimiter='\t')
            # writer.writerow([
            #     'Price',
            #     'Number of Rooms', 'Total Area', 'Kitchen Area', 'Living Area', 'Floor', 'Balcony', 'Room Types',
            #     'Bathroom', 'Renovation', 'Furniture', 'Appliances', 'Internet & TV', 'Deposit', 'Utility Payments',
            #     'Other Utilities', 'Children Allowed', 'Pets Allowed', 'Smoking Allowed', 'Latitude', 'Longitude', 'Address', 'Metro Proximity'
            # ])
            with webdriver.Chrome(options=options) as driver:
                driver.execute_cdp_cmd('Network.enable', {})

                # Устанавливаем заголовки
                headers = {
                    "authority": "sntr.avito.ru",
                    "accept": "*/*",
                    "accept-encoding": "gzip, deflate, br",
                    "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
                    "content-type": "text/plain;charset=UTF-8",
                    "origin": "https://www.avito.ru",
                    "referer": "https://www.avito.ru/",
                    "sec-ch-ua": '"Chromium";v="110", "Not A(Brand";v="24", "Google Chrome";v="110"',
                    "sec-ch-ua-mobile": "?0",

                    "sec-ch-ua-platform": '"macOS"',
                    "sec-fetch-dest": "empty",
                    "sec-fetch-mode": "cors",
                    "sec-fetch-site": "same-site",
                    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
                }

                driver.execute_cdp_cmd('Network.setExtraHTTPHeaders', {'headers': headers})

                for i, link in enumerate(links, start=1):
                    if i < start_index:
                        continue
                    html_content = page_parser.getPrettyInfo(driver, AVITO_URL + link)
                    apt_parser = ApartmentParser(html_content)
                    apartment = apt_parser.get_apartment()
                    if apartment:
                        kapcha = -1
                        print(f"{i} распарсен: {len(html_content)}")
                        writer.writerow([
                            apartment.price,
                            apartment.details.number_of_rooms, apartment.details.total_area, apartment.details.kitchen_area,
                            apartment.details.living_area, apartment.details.floor, apartment.details.balcony,
                            apartment.details.room_types,
                            apartment.details.bathroom, apartment.details.renovation, apartment.details.furniture,
                            apartment.details.appliances,
                            apartment.details.internet_tv, apartment.rental_conditions.deposit,
                            apartment.rental_conditions.utility_payments,
                            apartment.rental_conditions.other_utilities, apartment.rules.children_allowed,
                            apartment.rules.pets_allowed,
                            apartment.rules.smoking_allowed, apartment.location.latitude, apartment.location.longitude,
                            ';'.join(apartment.location.address), ';'.join(apartment.location.metro_proximity),
                            link
                        ])
                    else:
                        kapchas_file.write(link + "\n")
                        if kapcha == -1:
                            kapcha = i
                        elif i - kapcha > 3:
                            print("капча победила")
                            return
                    if i % 10 == 0:
                        print(f"Записаны после страницы {link}")
                        f.flush()

                    time.sleep(3)


if __name__ == "__main__":
    links = read_links('filtered_links_day_final.txt')
    write_to_tsv(links, 'apartments_data.tsv', start_index=1020)
