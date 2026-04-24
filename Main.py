from fastapi import FastAPI
import json
import os

# 1. Inisialisasi FastAPI
app = FastAPI()

# 2. Path ke file JSON
DATA_PATH = r"E:\Kuliah\IPBD\L0224015_B_Responsi1_IPBD\data\data.json"

@app.get("/")
def root():
    return {"message": "API Wired Scraper Aktif", "endpoint": "/articles"}

@app.get("/articles")
def get_articles():
    if not os.path.exists(DATA_PATH):
        return {"error": f"File tidak ditemukan di {DATA_PATH}. Jalankan scraper dulu!"}
    
    try:
        with open(DATA_PATH, "r", encoding='utf-8') as f:
            data = json.load(f)
            articles = data.get("articles", [])
            return articles
    except Exception as e:
        return {"error": f"Gagal membaca file: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
