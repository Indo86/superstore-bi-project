````markdown
# Superstore BI Project

Proyek ini adalah mini **Business Intelligence (BI)** menggunakan **Superstore Dataset** dari Kaggle.

Tujuan utama proyek:

- Membuat **mini data warehouse** (DW) sederhana dengan skema dimensi–fakta.
- Menunjukkan operasi **OLAP**: Roll-up, Drill-down, Slice, Dice.
- Melakukan **Descriptive, Diagnostic, Predictive, dan Prescriptive Analytics**.
- Menyajikan hasil dalam bentuk **notebook analisis** dan **dashboard BI**.

---

## 1. Dataset

Dataset yang digunakan:

- Sumber: [Superstore Dataset – Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)
- File disimpan di:

```text
data/
└─ raw/
   └─ superstore.csv
````

> **Catatan:** Jika nama file berbeda, sesuaikan di `src/config.py`.

---

## 2. Arsitektur Project

Struktur folder (ringkas):

```text
superstore-bi-project/
├─ data/
│  ├─ raw/
│  │  └─ superstore.csv          # dataset asli dari Kaggle
│  └─ processed/
│     ├─ dim_customer.csv
│     ├─ dim_date.csv
│     ├─ dim_product.csv
│     ├─ dim_region.csv
│     └─ fact_sales.csv
├─ db/
│  └─ superstore_dw.sqlite       # mini data warehouse (SQLite)
├─ notebooks/
│  ├─ 01_exploration.ipynb       # descriptive & diagnostic analytics
│  └─ 03_predictive_model.ipynb  # predictive & prescriptive analytics (opsional)
├─ src/
│  ├─ config.py                  # konfigurasi path & database
│  └─ etl_superstore.py          # script ETL (build dim & fact, load ke SQLite)
├─ dashboards/
│  └─ superstore_dashboard.pbix  # dashboard Power BI (opsional)
├─ venv/                         # virtual environment Python
└─ README.md
```

---

## 3. Prasyarat

Sebelum menjalankan project:

* **Python 3.10+** terinstal.
* (Disarankan) Menggunakan **virtual environment** (`venv`).
* Untuk dashboard:

  * **Power BI Desktop** (Windows), atau
  * **Tableau Public** (opsional).

---

## 4. Setup & Instalasi

### 4.1. Masuk ke folder project

```bash
cd "C:\superstore-bi-project"
```

### 4.2. Buat & aktifkan virtual environment

```bash
# buat environment (sekali saja)
python -m venv venv

# aktifkan environment (Windows PowerShell)
.\venv\Scripts\activate
```

Kalau berhasil, prompt terminal akan diawali `(venv)`.

### 4.3. Install dependencies



```bash
pip install pandas numpy sqlalchemy matplotlib scikit-learn jupyter ipykernel
```

---

## 5. Konfigurasi Path (`src/config.py`)

`config.py` mengatur path data dan lokasi database.

Contoh isi:

```python
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_RAW_PATH = BASE_DIR / "data" / "raw" / "superstore.csv"
DATA_PROCESSED_DIR = BASE_DIR / "data" / "processed"
SQLITE_PATH = BASE_DIR / "db" / "superstore_dw.sqlite"
```

Pastikan:

* File CSV asli ada di `data/raw/superstore.csv`.
* Folder `data/processed` dan `db` akan dibuat otomatis oleh script ETL.

---

## 6. Menjalankan ETL (Membangun Data Warehouse)

Script `etl_superstore.py` akan:

1. Membaca `superstore.csv`.
2. Membersihkan dan menambah kolom waktu (`OrderYear`, `OrderMonth`, dsb.).
3. Membuat tabel dimensi:

   * `DimDate`
   * `DimCustomer`
   * `DimProduct`
   * `DimRegion`
4. Membuat tabel fakta:

   * `FactSales`
5. Menyimpan hasil ke:

   * `data/processed/*.csv`
   * `db/superstore_dw.sqlite` (SQLite)

### Cara menjalankan ETL

Dari root project (dengan venv aktif):

```bash
python src/etl_superstore.py
```

Jika sukses, output di terminal:

```text
ETL selesai.
```

Dan struktur folder:

```text
data/processed/dim_date.csv
data/processed/dim_customer.csv
data/processed/dim_product.csv
data/processed/dim_region.csv
data/processed/fact_sales.csv

db/superstore_dw.sqlite
```

---

## 7. Eksplorasi & Analisis (Jupyter Notebook)

Notebook digunakan untuk:

* **Descriptive Analytics** – apa yang terjadi?
* **Diagnostic Analytics** – mengapa itu terjadi?
* Contoh join fact + dimension.

### 7.1. Menjalankan Jupyter Notebook

Aktifkan venv:

```bash
.\venv\Scripts\activate
jupyter notebook
```

Buka file:

* `notebooks/01_exploration.ipynb`

Contoh sel pertama:

```python
import pandas as pd
import matplotlib.pyplot as plt

fact = pd.read_csv("../data/processed/fact_sales.csv")
dim_date = pd.read_csv("../data/processed/dim_date.csv")
dim_product = pd.read_csv("../data/processed/dim_product.csv")
dim_region = pd.read_csv("../data/processed/dim_region.csv")
dim_customer = pd.read_csv("../data/processed/dim_customer.csv")

fact.head()
```

Contoh penggabungan fact + dimension:

```python
df = (
    fact
    .merge(dim_date, on="DateKey", how="left")
    .merge(dim_product, on="ProductKey", how="left")
    .merge(dim_region, on="RegionKey", how="left")
    .merge(dim_customer, on="CustomerKey", how="left")
)
df.head()
```

Di notebook ini kamu bisa:

* Hitung KPI: total sales, total profit, quantity.
* Buat grafik:

  * Tren sales/profit per tahun & bulan.
  * Sales & profit per Category / Sub-Category / Region / Segment.
* Analisa pola, misalnya:

  * Sub-category yang sering rugi.
  * Hubungan Discount vs ProfitMargin.

---

## 8. Query OLAP & SQLite

Mini data warehouse tersimpan di:

* `db/superstore_dw.sqlite`

Kamu bisa akses menggunakan:

* Jupyter (via SQLAlchemy), atau
* GUI seperti DB Browser for SQLite / DBeaver.

Contoh akses dari Python:

```python
from sqlalchemy import create_engine
import pandas as pd

engine = create_engine("sqlite:///../db/superstore_dw.sqlite")

sql = """
SELECT d.OrderYear, p.Category, SUM(f.Sales) AS TotalSales
FROM FactSales f
JOIN DimDate d ON f.DateKey = d.DateKey
JOIN DimProduct p ON f.ProductKey = p.ProductKey
GROUP BY d.OrderYear, p.Category
ORDER BY d.OrderYear, TotalSales DESC;
"""

df_olap = pd.read_sql(sql, engine)
df_olap.head()
```

Contoh tipe query yang bisa kamu gunakan untuk menjelaskan konsep OLAP:

* **Roll-up**: agregasi dari City → State → Region.
* **Drill-down**: dari Year → Quarter → Month → Day.
* **Slice**: filter satu dimensi (misalnya Region = 'West').
* **Dice**: filter beberapa dimensi sekaligus
  (misalnya Region in ('West','East') AND Category = 'Technology' AND Year = 2017).

---

## 9. Dashboard BI (Power BI / Tableau)

Dashboard BI menggunakan hasil ETL (`fact_sales` + semua dimensi).

### 9.1. Import data ke Power BI

1. Buka **Power BI Desktop**.
2. `Get Data → Text/CSV` → import:

   * `data/processed/fact_sales.csv`
   * `data/processed/dim_date.csv`
   * `data/processed/dim_product.csv`
   * `data/processed/dim_region.csv`
   * `data/processed/dim_customer.csv`
3. Di **Model view**, buat relationship:

   * `FactSales.DateKey` → `DimDate.DateKey`
   * `FactSales.ProductKey` → `DimProduct.ProductKey`
   * `FactSales.RegionKey` → `DimRegion.RegionKey`
   * `FactSales.CustomerKey` → `DimCustomer.CustomerKey`

### 9.2. Contoh desain halaman dashboard

**Page 1 – Overview (Descriptive)**

* Card:

  * Total Sales
  * Total Profit
  * Average Profit Margin
* Line chart:

  * Sales by Month (axis: DimDate)
* Bar chart:

  * Sales by Category
  * Sales by Region

**Page 2 – Profit & Discount (Diagnostic)**

* Bar chart: Profit by Sub-Category (lihat sub-category yang rugi).
* Scatter chart: Discount (X) vs ProfitMargin (Y).
* Tabel: top 10 & bottom 10 produk berdasarkan profit.

**Page 3 – Drill & Slice (OLAP)**

* Matrix visual:

  * Rows: OrderYear → OrderMonth → Category
  * Values: Sales/Profit
  * Aktifkan fitur **drill-down**.
* Slicer:

  * Region, Segment, Category → contoh **slice/dice**.

**Page 4 – Forecast / Predictive (opsional)**

* Line chart Sales per Month.
* Gunakan fitur **Analytics → Forecast** (Power BI) untuk memproyeksikan beberapa bulan ke depan.
* Tampilkan juga insight + rekomendasi.

File dashboard disimpan sebagai:

```text
dashboards/superstore_dashboard.pbix
```

---

## 10. Predictive & Prescriptive Analytics (Opsional)

Notebook `notebooks/03_predictive_model.ipynb` dapat digunakan untuk:

1. **Predictive Analytics**

   * Agregasi sales per bulan.
   * Bangun model sederhana (misal linear regression / time-series) untuk memprediksi sales ke depan.
   * Bandingkan nilai aktual vs prediksi.

2. **Prescriptive Analytics**

   * Berdasarkan hasil prediksi + analisis sebelumnya, tuliskan rekomendasi bisnis:

     * Kapan periode dengan tren penjualan tinggi.
     * Kategori/region mana yang paling menguntungkan untuk difokuskan.
     * Strategi pengelolaan diskon dan stok.

---

## 11. Troubleshooting

* **UnicodeDecodeError saat membaca CSV**

  Jika muncul error encoding:

  ```python
  df = pd.read_csv(path, encoding="latin1")
  ```

  atau gunakan blok try/except di `etl_superstore.py`:

  ```python
  try:
      df = pd.read_csv(DATA_RAW_PATH, encoding="utf-8")
  except UnicodeDecodeError:
      df = pd.read_csv(DATA_RAW_PATH, encoding="latin1")
  ```

* **Notebook tidak jalan / kernel error**

  * Pastikan venv aktif.
  * `pip install jupyter ipykernel`.
  * Di VS Code, pilih kernel Python dari environment project ini (`venv`).

---

## 12. Lisensi & Kredit

* Dataset asli: **Superstore Dataset** oleh `vivek468` di Kaggle.
* Proyek ini dibuat untuk keperluan pembelajaran mata kuliah **Business Intelligence**:

  * ETL
  * Data Warehouse & OLAP
  * Descriptive, Diagnostic, Predictive, dan Prescriptive Analytics.

```

::contentReference[oaicite:0]{index=0}
```
