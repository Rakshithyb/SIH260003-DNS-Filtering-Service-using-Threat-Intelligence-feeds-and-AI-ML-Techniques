import urllib.request
import os
import zipfile
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

DATA_DIR = os.path.join(os.path.dirname(__file__), "app", "ml", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# URLHaus
print("Downloading URLhaus...")
urllib.request.urlretrieve("https://urlhaus.abuse.ch/downloads/csv/", os.path.join(DATA_DIR, "urlhaus.csv"))

# Tranco
print("Downloading Tranco...")
try:
    # Tranco daily top 1M zip
    zip_path = os.path.join(DATA_DIR, "tranco.zip")
    urllib.request.urlretrieve("https://tranco-list.eu/top-1m.csv.zip", zip_path)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(DATA_DIR)
        
    # Find the extracted file and rename to tranco.csv
    for file in os.listdir(DATA_DIR):
        if file.endswith(".csv") and file != "urlhaus.csv" and file != "tranco.csv":
            os.rename(os.path.join(DATA_DIR, file), os.path.join(DATA_DIR, "tranco.csv"))
            break
    print("Tranco downloaded and extracted.")
except Exception as e:
    print(f"Failed to download Tranco: {e}")

print("Done.")
