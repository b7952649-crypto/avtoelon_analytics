from playwright.sync_api import sync_playwright
import pandas as pd
import re
import time

def get_cars(url, filename):
    data = []
    # Теперь собираем больше данных
    columns = ["Название", "Цена", "Описание", "Год", "Ссылка"]
    
    with sync_playwright() as p:
        # headless=True для сервера (чтобы работало в фоне)
        browser = p.chromium.launch(headless=True) 
        page = browser.new_page()
        
        try:
            print(f"🕵️ Робот: Захожу на {url}")
            page.goto(url, timeout=60000)
            page.wait_for_timeout(5000) # Ждем прогрузки
            
            # Ищем карточки объявлений (универсальный селектор для Avtoelon)
            # Обычно это div с классом 'row' или 'a-elem'
            # Мы ищем контейнеры, где есть цена
            rows = page.locator(".list-item, .row, .a-elem").all()
            
            print(f"🔎 Найдено объявлений: {len(rows)}")
            
            for i, row in enumerate(rows):
                if i >= 30: break # Ограничение, чтобы не висеть вечно
                
                try:
                    # Получаем весь текст карточки
                    text = row.inner_text()
                    
                    # 1. ЦЕНА
                    price_match = re.search(r'(\d[\d\s]*)\s*(у\.е\.|y\.e\.|сум)', text)
                    price = price_match.group(0) if price_match else "Договорная"
                    
                    # 2. НАЗВАНИЕ (Первая строка обычно название)
                    title = text.split('\n')[0]
                    
                    # 3. ГОД (Ищем 4 цифры подряд, похожие на год 1990-2025)
                    year_match = re.search(r'\b(19\d{2}|20\d{2})\b', text)
                    year = int(year_match.group(0)) if year_match else None
                    
                    # 4. ССЫЛКА
                    link_elem = row.locator("a").first
                    link = link_elem.get_attribute("href")
                    if link and not link.startswith("http"):
                        link = "https://avtoelon.uz" + link
                        
                    data.append({
                        "Название": title,
                        "Цена": price,
                        "Описание": text.replace("\n", " "), # Убираем переносы
                        "Год": year,
                        "Ссылка": link
                    })
                    
                except Exception as e:
                    print(f"⚠️ Пропуск объявления: {e}")
                    continue

        except Exception as e:
            print(f"❌ Ошибка парсинга: {e}")
        finally:
            browser.close()
            
    # Создаем DataFrame
    if data:
        df = pd.DataFrame(data)
    else:
        df = pd.DataFrame(columns=columns)

    # Сохраняем
    df.to_excel(filename, index=False)
    return df

if __name__ == "__main__":
    # Тест
    get_cars("https://avtoelon.uz/avto/chevrolet/cobalt/", "test.xlsx")