from typing import Optional
from bs4 import BeautifulSoup
import re
from ApartmentDTO import Apartment


class ApartmentParser:
    def __init__(self, html: str):
        self.soup = BeautifulSoup(html, 'lxml')
        self.apartment = Apartment()

    def parse(self) -> Apartment | None:
        self.get_price()
        self.parse_details()  # ← убрали аргумент
        self.parse_rental_conditions()
        self.parse_rules()
        self.parse_rosreestr()
        self.parse_location()
        if not self.apartment.price:
            print("капча")
            return None
        return self.apartment


    def get_price(self):
        price_tag = self.soup.find(property="product:price:amount")
        if price_tag and price_tag.has_attr('content'):
            self.apartment.price = price_tag['content']

    def parse_details(self):
        details = {
            'number_of_rooms': None,
            'total_area': None,
            'kitchen_area': None,
            'living_area': None,
            'floor': None,
            'balcony': None,
            'additional_features': None,
            'room_types': None,
            'bathroom': None,
            'renovation': None,
            'furniture': None,
            'appliances': None,
            'internet_tv': None,
        }
    
        ul = self.soup.find("ul", class_="HRzg1")
        if not ul:
            return details
    
        for li in ul.find_all("li", class_="cHzV4"):
            name_tag = li.find("span", class_="Lg7Ax")
            if not name_tag:
                continue
            label = name_tag.get_text(strip=True).replace(":", "")
            value = li.get_text(strip=True).split(":")[-1].strip()
    
            if label.startswith("Количество комнат"):
                details['number_of_rooms'] = value
            elif label.startswith("Общая площадь"):
                details['total_area'] = value
            elif label.startswith("Площадь кухни"):
                details['kitchen_area'] = value
            elif label.startswith("Жилая площадь"):
                details['living_area'] = value
            elif label.startswith("Этаж"):
                details['floor'] = value
            elif label.startswith("Балкон") or label.startswith("Балкон или лоджия"):
                details['balcony'] = value
            elif label.startswith("Тип комнат"):
                details['room_types'] = value
            elif label.startswith("Санузел"):
                details['bathroom'] = value
            elif label.startswith("Ремонт"):
                details['renovation'] = value
            elif label.startswith("Мебель"):
                details['furniture'] = value
            elif label.startswith("Техника"):
                details['appliances'] = value
    
        self.apartment.details.__dict__.update(details)
        return details



    def assign_detail(self, label: str, value: str):
        details = self.apartment.details
        if label == 'Количество комнат':
            details.number_of_rooms = value
        elif label == 'Общая площадь':
            details.total_area = self.extract_number(value)
        elif label == 'Площадь кухни':
            details.kitchen_area = self.extract_number(value)
        elif label == 'Жилая площадь':
            details.living_area = self.extract_number(value)
        elif label == 'Этаж':
            details.floor = value
        elif label == 'Балкон или лоджия':
            details.balcony = value
        elif label == 'Дополнительно':
            details.additional_features = value
        elif label == 'Тип комнат':
            details.room_types = value
        elif label == 'Санузел':
            details.bathroom = value
        elif label == 'Ремонт':
            details.renovation = value
        elif label == 'Мебель':
            details.furniture = value
        elif label == 'Техника':
            details.appliances = value
        elif label == 'Интернет и ТВ':
            details.internet_tv = value

    def extract_number(self, text: str) -> Optional[float]:
        match = re.search(r'[\d,.]+', text.replace('\xa0', ''))
        if match:
            return float(match.group().replace(',', '.'))
        return None

    def parse_rental_conditions(self):
        """Парсим секцию Условия аренды"""
        # Ищем все UL с классом HRzg1, которые идут после заголовков h2
        for section in self.soup.find_all("ul", class_="HRzg1"):
            # проверяем, содержит ли предыдущий заголовок слово "аренды"
            h2 = section.find_previous("h2")
            if h2 and "аренды" in h2.get_text(strip=True).lower():
                for li in section.find_all("li", class_="cHzV4"):
                    name_tag = li.find("span", class_="Lg7Ax")
                    if name_tag:
                        label = name_tag.get_text(strip=True).replace(":", "")
                        value = li.get_text(strip=True).split(":")[-1].strip()
                        self.assign_condition(label, value)

    def assign_condition(self, label: str, value: str):
        conditions = self.apartment.rental_conditions
        if label == 'Залог':
            conditions.deposit = self.extract_number(value) or value
        elif label == 'По счетчикам':
            conditions.utility_payments = value
        elif label == 'Другие ЖКУ':
            conditions.other_utilities = value
        elif label == 'Комиссия':
            conditions.commission = value

    def parse_rules(self):
        """Парсим секцию Правила"""
        for section in self.soup.find_all("ul", class_="HRzg1"):
            h2 = section.find_previous("h2")
            if h2 and "правила" in h2.get_text(strip=True).lower():
                for li in section.find_all("li", class_="cHzV4"):
                    name_tag = li.find("span", class_="Lg7Ax")
                    if name_tag:
                        label = name_tag.get_text(strip=True).replace(":", "")
                        value = li.get_text(strip=True).split(":")[-1].strip()
                        self.assign_rule(label, value)


    def assign_rule(self, label: str, value: str):
        rules = self.apartment.rules
        if label == 'Можно с детьми':
            rules.children_allowed = value == 'да'
        elif label == 'Можно с животными':
            rules.pets_allowed = value == 'да'
        elif label == 'Можно курить':
            rules.smoking_allowed = value == 'да'

    def parse_rosreestr(self):
        section = self.soup.find("h2", string=lambda text: text and 'Проверка в Росреестре' in text)
        if section:
            ul = section.find_next("ul", class_="HRzg1")
            if ul:
                for li in ul.find_all("li", class_="cHzV4"):
                    value = li.get_text(strip=True)
                    self.assign_rosreestr(value)
                    
    def assign_rosreestr(self, value):
        if "смена" in value.lower():
            self.apartment.rosreestr.last_owner_change = value.lower()
        elif "собствен" in value.lower():
            self.apartment.rosreestr.owners_count = int(value.split(" ")[0])
        elif "обрем" in value.lower():
            self.apartment.rosreestr.restrictions = value.lower()
        else:
            self.apartment.rosreestr.another_problems = value.lower()

    def parse_location(self):
        # ищем основной блок карты
        map_div = self.soup.select_one("div[data-marker='item-map-wrapper']")
        if map_div:
            self.apartment.location.latitude = map_div.get("data-map-lat")
            self.apartment.location.longitude = map_div.get("data-map-lon")
        
        # метро и адрес
        address_tag = self.soup.find("span", itemprop="address")
        if address_tag:
            self.apartment.location.address = [address_tag.get_text(strip=True)]
        
        metro_spans = self.soup.find_all("span", class_="tAdYM")
        metro_names, time_info = [], []
        for span in metro_spans:
            name_span = span.find_all("span")[1] if len(span.find_all("span")) > 1 else None
            time_span = span.find("span", class_="LHPFZ")
            if name_span:
                metro_names.append(name_span.text.strip())
                time_info.append(time_span.text.strip() if time_span else "НЕТ ИНФОРМАЦИИ")
        self.apartment.location.metro_proximity = time_info
        if metro_names:
            self.apartment.location.address += metro_names


    def parse_section(self, htmlText: str) -> dict[str, str]:
        soup = BeautifulSoup(htmlText, 'html.parser')
        details_section = soup.find('div', {'data-marker': 'item-view/item-params'})
        if details_section:
            params_list = details_section.find_all('li', class_='params-paramsList__item-_2Y2O')
            apartment_details = {}
            if params_list:
                for item in params_list:
                    param_name = item.find('span', class_='styles-module-noAccent-l9CMS')
                    if param_name:
                        param_name = param_name.get_text(strip=True)
                    if param_name:
                        param_name = param_name.replace(":", "").strip()

                        param_value = item.get_text(separator=" ").split(':')[-1].strip()

                        apartment_details[param_name] = param_value

            return apartment_details

    def get_apartment(self) -> Apartment:
        return self.parse()
