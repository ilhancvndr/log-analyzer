import csv
import os
from datetime import datetime

# CSV dosyasının başlık satırı
BASLIK = ["Zaman", "Kaynak", "KuralId", "Derece", "Etiketler", "Raw"]

def csvHazirla(csvYolu: str):
    # Eğer klasör yoksa oluşturuyoruz
    klasor = os.path.dirname(csvYolu)
    if klasor:
        os.makedirs(klasor, exist_ok=True)

    # Dosya yoksa başlık satırını yazıyoruz
    if not os.path.exists(csvYolu):
        with open(csvYolu, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(BASLIK)

def csvYaz(csvYolu: str, event: dict, eslesenler: list):
    # CSV dosyasını hazırlıyoruz, yoksa oluşturuyoruz
    csvHazirla(csvYolu)

    kaynak = event.get("kaynak", "genel")
    raw = event.get("raw", "")

    # Her eşleşen kural için bir satır yazıyoruz
    with open(csvYolu, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for e in eslesenler:
            # Etiketleri pipe ile birleştiriyoruz, liste değilse boş string
            etiketler = "|".join(map(str, e.get("Etiketler", []))) if isinstance(e.get("Etiketler", []), list) else ""
            
            w.writerow([
                datetime.now().isoformat(timespec="seconds"),
                kaynak,
                e.get("id", "KURAL"),
                e.get("Derece", "bilinmiyor"),
                etiketler,
                raw
            ])
