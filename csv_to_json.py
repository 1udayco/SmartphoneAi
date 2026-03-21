"""
Convert CSV datasets to JSON files used by the React frontend.
Run: python scripts/csv_to_json.py

Reads from ./data/*.csv  →  writes to ./client/src/data/*.json
"""
import pandas as pd
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_IN  = os.path.join(BASE, 'data')
DATA_OUT = os.path.join(BASE, 'client', 'src', 'data')
os.makedirs(DATA_OUT, exist_ok=True)

PHONE_IMAGES = {
    "Apple": ["https://fdn2.gsmarena.com/vv/pics/apple/apple-iphone-15-pro-max-1.jpg","https://fdn2.gsmarena.com/vv/pics/apple/apple-iphone-15-1.jpg","https://fdn2.gsmarena.com/vv/pics/apple/apple-iphone-14-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/apple/apple-iphone-14-1.jpg"],
    "Samsung": ["https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s24-ultra-1.jpg","https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s24-1.jpg","https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-a55-5g-1.jpg","https://fdn2.gsmarena.com/vv/pics/samsung/samsung-galaxy-s23-1.jpg"],
    "Xiaomi": ["https://fdn2.gsmarena.com/vv/pics/xiaomi/xiaomi-14-ultra-1.jpg","https://fdn2.gsmarena.com/vv/pics/xiaomi/xiaomi-14-1.jpg","https://fdn2.gsmarena.com/vv/pics/xiaomi/xiaomi-redmi-note-13-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/xiaomi/xiaomi-poco-x6-1.jpg"],
    "OnePlus": ["https://fdn2.gsmarena.com/vv/pics/oneplus/oneplus-12-1.jpg","https://fdn2.gsmarena.com/vv/pics/oneplus/oneplus-nord-ce4-1.jpg","https://fdn2.gsmarena.com/vv/pics/oneplus/oneplus-11-1.jpg","https://fdn2.gsmarena.com/vv/pics/oneplus/oneplus-nord-3-1.jpg"],
    "Oppo": ["https://fdn2.gsmarena.com/vv/pics/oppo/oppo-find-x7-ultra-1.jpg","https://fdn2.gsmarena.com/vv/pics/oppo/oppo-reno11-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/oppo/oppo-a79-1.jpg","https://fdn2.gsmarena.com/vv/pics/oppo/oppo-reno10-1.jpg"],
    "Vivo": ["https://fdn2.gsmarena.com/vv/pics/vivo/vivo-x100-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/vivo/vivo-v30-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/vivo/vivo-y200-1.jpg","https://fdn2.gsmarena.com/vv/pics/vivo/vivo-v29-1.jpg"],
    "Realme": ["https://fdn2.gsmarena.com/vv/pics/realme/realme-gt-5-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/realme/realme-12-pro-plus-1.jpg","https://fdn2.gsmarena.com/vv/pics/realme/realme-c67-1.jpg","https://fdn2.gsmarena.com/vv/pics/realme/realme-11-pro-plus-1.jpg"],
    "Nokia": ["https://fdn2.gsmarena.com/vv/pics/nokia/nokia-xr21-1.jpg","https://fdn2.gsmarena.com/vv/pics/nokia/nokia-g42-1.jpg","https://fdn2.gsmarena.com/vv/pics/nokia/nokia-c32-1.jpg","https://fdn2.gsmarena.com/vv/pics/nokia/nokia-g22-1.jpg"],
    "Motorola": ["https://fdn2.gsmarena.com/vv/pics/motorola/motorola-edge-40-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/motorola/motorola-razr-40-ultra-1.jpg","https://fdn2.gsmarena.com/vv/pics/motorola/motorola-moto-g84-1.jpg","https://fdn2.gsmarena.com/vv/pics/motorola/motorola-moto-g54-1.jpg"],
    "Sony": ["https://fdn2.gsmarena.com/vv/pics/sony/sony-xperia-1-v-1.jpg","https://fdn2.gsmarena.com/vv/pics/sony/sony-xperia-5-v-1.jpg","https://fdn2.gsmarena.com/vv/pics/sony/sony-xperia-10-v-1.jpg","https://fdn2.gsmarena.com/vv/pics/sony/sony-xperia-1-iv-1.jpg"],
    "Google": ["https://fdn2.gsmarena.com/vv/pics/google/google-pixel-8-pro-1.jpg","https://fdn2.gsmarena.com/vv/pics/google/google-pixel-8-1.jpg","https://fdn2.gsmarena.com/vv/pics/google/google-pixel-7-pro-1.jpg"],
}
LAPTOP_IMAGES = {
    "Apple": ["https://store.storeimages.cdn-apple.com/4982/as-images.apple.com/is/mbp14-spacegray-select-202310?wid=904&hei=840&fmt=jpeg&qlt=90","https://store.storeimages.cdn-apple.com/4982/as-images.apple.com/is/mba13-midnight-select-202402?wid=904&hei=840&fmt=jpeg&qlt=90"],
    "Dell": ["https://i.dell.com/sites/csimages/App-Merchandizing_Images/all/xps-15-9530-laptop.png","https://i.dell.com/sites/csimages/App-Merchandizing_Images/all/xps-13-9315-laptop.png"],
    "HP": ["https://ssl-product-images.www8-hp.com/digmedialib/prodimg/knowledgebase/c08398389.png","https://ssl-product-images.www8-hp.com/digmedialib/prodimg/knowledgebase/c08161979.png"],
    "Lenovo": ["https://psref.lenovo.com/syspool/Sys/Image/ThinkPad/ThinkPad_X1_Carbon_Gen_11/ThinkPad_X1_Carbon_Gen_11_CT1_01.png","https://psref.lenovo.com/syspool/Sys/Image/Legion/Legion_5_Gen_8_(15__AMD)/Legion_5_Gen_8_15__AMD_CT1_01.png"],
    "Asus": ["https://dlcdnwebimgs.asus.com/gain/C4E43E7F-D920-4E12-8A31-49D50A2B7E3B/w800/h600","https://dlcdnwebimgs.asus.com/gain/0F7B8C3D-4E2F-4B8D-9C0A-1F2E3D4C5B6A/w800/h600"],
    "Acer": ["https://static.acer.com/up/Resource/Acer/Laptops/Predator_Helios_300/Images/20220209/Predator-Helios-300-PH315-55-KSP-01.png","https://static.acer.com/up/Resource/Acer/Laptops/Aspire_5_A515-57/Images/20220712/Aspire-5-A515-57-KSP-01.png"],
    "MSI": ["https://asset.msi.com/resize/image/global/product/product_17_20230421162543_6445b52736e10.png62405b38c58fe0cb72.png","https://asset.msi.com/resize/image/global/product/product_17_20220805150337_62ecefb94a624.png62405b38c58fe0cb72.png"],
}

def assign_images(df, images_map, offset=0):
    counters = {}
    urls = []
    for _, row in df.iterrows():
        brand = row['brand']
        imgs  = images_map.get(brand, list(images_map.values())[0])
        idx   = counters.get(brand, 0)
        urls.append(imgs[(idx + offset) % len(imgs)])
        counters[brand] = idx + 1
    return urls

def process_phones(csv_path):
    df = pd.read_csv(csv_path)
    df['price_inr'] = (df['price_usd'] * 83).round(0).astype(int)
    df['category'] = 'phone'
    df['type'] = 'new'
    df['image_url'] = assign_images(df, PHONE_IMAGES)
    return df.to_dict(orient='records')

def process_laptops(csv_path):
    df = pd.read_csv(csv_path)
    df['price_inr'] = (df['price_usd'] * 83).round(0).astype(int)
    df['category'] = 'laptop'
    df['type'] = 'new'
    df['image_url'] = assign_images(df, LAPTOP_IMAGES)
    return df.to_dict(orient='records')

def process_used_phones(csv_path):
    df = pd.read_csv(csv_path)
    df['category'] = 'phone'
    df['type'] = 'used'
    df['trust_score'] = (
        (df['battery_health_percent'] / 100 * 30) +
        ((1 - df['repair_history']) * 25) +
        (df['has_charger'] * 15) +
        (df['has_box'] * 15) +
        (df['has_bill'] * 15)
    ).round(1)
    df['image_url'] = assign_images(df, PHONE_IMAGES, offset=2)
    return df.to_dict(orient='records')

def process_used_laptops(csv_path):
    df = pd.read_csv(csv_path)
    df['category'] = 'laptop'
    df['type'] = 'used'
    df['has_bill'] = 0
    df['trust_score'] = (
        (df['battery_health_percent'] / 100 * 30) +
        ((1 - df['repair_history']) * 25) +
        (df['has_charger'] * 20) +
        (df['has_box'] * 25)
    ).round(1)
    df['image_url'] = assign_images(df, LAPTOP_IMAGES, offset=1)
    return df.to_dict(orient='records')

if __name__ == '__main__':
    tasks = [
        ('phones_3000_dataset.csv',         'phones.json',        process_phones),
        ('laptops_2000_dataset.csv',         'laptops.json',       process_laptops),
        ('used_phones_ml_dataset_5000.csv',  'used_phones.json',   process_used_phones),
        ('used_laptops_ml_dataset_5000.csv', 'used_laptops.json',  process_used_laptops),
    ]
    for csv_name, json_name, fn in tasks:
        csv_path = os.path.join(DATA_IN, csv_name)
        out_path = os.path.join(DATA_OUT, json_name)
        if os.path.exists(csv_path):
            records = fn(csv_path)
            with open(out_path, 'w') as f:
                json.dump(records, f, separators=(',', ':'))
            print(f"✅ {json_name}: {len(records):,} records")
        else:
            print(f"⚠️  {csv_name} not found in data/ — skipping")
    print("\nDone! JSON files written to client/src/data/")
