from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import json
import datetime
import time
import os

def scrape_wired():
    print("=== MEMULAI PROSES SCRAPING WIRED.COM ===")
    
    base_dir = r"E:\Kuliah\IPBD\L0224015_B_Responsi1_IPBD"
    data_dir = os.path.join(base_dir, "data")
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"[+] Membuat direktori baru: {data_dir}")

    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    target_urls = [
        "https://www.wired.com/category/security/",
        "https://www.wired.com/category/business/"
    ]
    
    articles_data = []
    
    try:
        for url in target_urls:
            if len(articles_data) >= 50:
                break
                
            print(f"\n[+] Membuka halaman target: {url}")
            driver.get(url)
            time.sleep(3)
            
            print("[+] Melakukan scrolling untuk memuat artikel...")
            for i in range(10): 
                driver.execute_script("window.scrollBy(0, 1000);")
                time.sleep(1)
                
            articles = driver.find_elements(By.CSS_SELECTOR, "div[class*='SummaryItemWrapper']") 
            print(f"[+] Elemen ditemukan. Mulai ekstraksi data...")

            for article in articles:
                if len(articles_data) >= 50:
                    break
                try:
                    title = article.find_element(By.CSS_SELECTOR, "h3").text
                    link = article.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                    
                    try:
                        author = article.find_element(By.CSS_SELECTOR, "span[class*='BylineName']").text
                    except:
                        author = "By Unknown"

                    if not any(d['url'] == link for d in articles_data):
                        articles_data.append({
                            "title": title,
                            "url": link,
                            "author": author, 
                            "scraped_at": datetime.datetime.now().isoformat(),
                            "source": "Wired.com"
                        })
                        print(f"    [{len(articles_data)}/50] Berhasil mengambil: {title[:60]}...")
                except:
                    continue

    finally:
        driver.quit()

    output_data = {
        "session_id": f"wired_session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.datetime.now().isoformat(),
        "articles_count": len(articles_data),
        "articles": articles_data
    }

    file_path = os.path.join(data_dir, "scraped_wired.json")
    with open(file_path, "w", encoding='utf-8') as f:
        json.dump(output_data, f, indent=4)
        print(f"\n[+] SELESAI! Total {len(articles_data)} artikel disimpan.")
        print(f"[+] Lokasi file: {file_path}")

if __name__ == "__main__":
    scrape_wired()