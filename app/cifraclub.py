"""CifraClub Module"""

import re

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

CIFRACLUB_URL = "https://www.cifraclub.com.br/"


class CifraClub():
    """CifraClub Class"""
    def __init__(self):
        options = Options()
        options.add_argument("-headless")
        self.driver = webdriver.Firefox(
            service=Service("/usr/local/bin/geckodriver"), options=options
        )

    def cifra(self, artist: str, song: str) -> dict:
        """Lê a página HTML e extrai a cifra e meta dados da música."""
        result = {}
        url = CIFRACLUB_URL + artist + "/" + song + "/"
        result['cifraclub_url'] = url
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 25).until(
                EC.presence_of_element_located((By.TAG_NAME, "pre"))
            )
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            self.get_details(soup, result)
            self.get_cifra(soup, result)
        except Exception as exc:  # pylint: disable=broad-except
            result['error'] = str(exc)[:300] or "erro ao ler a cifra"
        finally:
            try:
                self.driver.quit()
            except Exception:  # pylint: disable=broad-except
                pass
        return result

    def get_details(self, soup, result):
        """Obtêm os meta dados da música"""
        h1 = soup.find('h1')
        result['name'] = h1.get_text(" ", strip=True) if h1 else ""
        result['artist'] = ""
        for h2 in soup.find_all('h2'):
            if 'u-srOnly' not in (h2.get('class') or []):
                result['artist'] = h2.get_text(" ", strip=True)
                break
        match = re.search(
            r'(?:youtube\.com/(?:embed/|watch\?v=)|ytimg\.com/vi/|youtube\.com/vi/)([\w-]{11})',
            str(soup),
        )
        if match:
            result['youtube_url'] = f"https://www.youtube.com/watch?v={match.group(1)}"

    def get_cifra(self, soup, result):
        """Obtêm a cifra da música e converte para json"""
        pre = soup.find('pre')
        text = pre.get_text() if pre else ""
        text = text.replace('\u200b', '')
        result['cifra'] = text.split('\n')
