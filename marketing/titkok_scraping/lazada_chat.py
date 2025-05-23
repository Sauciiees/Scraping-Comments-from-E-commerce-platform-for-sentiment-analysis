from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time

# ตั้งค่า Chrome แบบไม่เปิดหน้าต่าง
options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--lang=th-TH")
options.add_argument("user-agent=Mozilla/5.0")

driver = webdriver.Chrome(options=options)
product_url = "https://www.lazada.co.th/products/banobagi-final-sleeping-mask-4-whitening-acne-bio-lacto-caffeine-i3384513740-s12512450001.html"
driver.get(product_url)

# คลิกแท็บรีวิว
try:
    review_tab = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//div[contains(text(),'รีวิว')]"))
    )
    review_tab.click()
except Exception as e:
    driver.quit()
    raise Exception("ไม่สามารถคลิกแท็บรีวิวได้") from e

# รอให้รีวิวโหลด
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CLASS_NAME, "item"))
)

reviews = []
scroll_attempts = 0
max_scrolls = 20

while scroll_attempts < max_scrolls:
    items = driver.find_elements(By.CLASS_NAME, "item")
    for item in items[len(reviews):]:  # ดึงเฉพาะรีวิวใหม่
        try:
            text = item.find_element(By.CLASS_NAME, "content").text.strip()
            rating_element = item.find_element(By.CLASS_NAME, "item-rate")
            rating = len(rating_element.find_elements(By.CLASS_NAME, "star-active"))
            date = item.find_element(By.CLASS_NAME, "item-time").text.strip()
            reviews.append({
                "text": text,
                "rating": rating,
                "date": date
            })
        except Exception:
            continue

    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)
    scroll_attempts += 1

driver.quit()

# บันทึกลงไฟล์
with open("lazada_reviews.json", "w", encoding="utf-8") as f:
    json.dump(reviews, f, ensure_ascii=False, indent=4)

print(f"ดึงรีวิวได้ทั้งหมด {len(reviews)} รายการ แล้วบันทึกลง lazada_reviews.json เรียบร้อยแล้ว ✅")
