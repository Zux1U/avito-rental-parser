AVITO_URL = "https://www.avito.ru"
MAIN_PATH = "/sankt-peterburg/kvartiry/sdam/na_dlitelnyy_srok-ASgBAgICAkSSA8gQ8AeQUg?context=&f=ASgBAQICAkSSA8gQ8AeQUgFAzAi0mFmirAGgrAGerAGcrAGWWZRZklmQWY5ZjFk&localPriority=0"
MAX_PAGES = 100

def get_main_page(number: int) -> str:
    return AVITO_URL + MAIN_PATH + "&p=" + str(number)
