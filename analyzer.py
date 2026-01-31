import os
import time

from reporter import csvYaz
from parser import logTuruTahminEt, parseEt
from rules import kurallariYukle, satiriEslestir
from summary import ozetBaslat, ozetGuncelle, ozetYazdir


def batchAnaliz(logYolu: str, rulesYolu: str):
    # Dosyanın var olup olmadığını kontrol ediyoruz
    if not os.path.exists(logYolu):
        print(f"[ERR] Log dosyası bulunamadı: {logYolu}")
        return

    # Kuralları yüklüyoruz ve log türünü tahmin ediyoruz
    kurallar = kurallariYukle(rulesYolu)
    logTuru = logTuruTahminEt(logYolu)

    # İstatistikleri tutmak için sayaçlar
    toplamSatir = 0
    toplamEslesme = 0

    ozet = ozetBaslat()

    # Dosyayı satır satır okuyup her birini analiz ediyoruz
    with open(logYolu, "r", errors="replace") as dosya:
        for satir in dosya:
            satir = satir.rstrip("\n")
            toplamSatir += 1

            # Satırı parse edip event objesine çeviriyoruz
            event = parseEt(logTuru, satir)
            # Kurallara göre eşleşme kontrolü yapıyoruz
            eslesenler = satiriEslestir(kurallar, event)

            ozetGuncelle(ozet, event, eslesenler)

            # Eğer kural eşleşmesi varsa alarm gösterip CSV'ye yazıyoruz
            if eslesenler:
                toplamEslesme += len(eslesenler)
                for e in eslesenler:
                    print(f"[ALERT][{e['Derece'].upper()}][{e['Kaynak']}] {e['id']} | {event['raw']}")
                    csvYaz("outputs/events.csv", event, eslesenler)
    
    # Analiz bittiğinde özet raporu yazdırıyoruz
    ozetYazdir(ozet, topKural=5)

    print(f"\n[OK] Batch analiz bitti | satır={toplamSatir} | eşleşme={toplamEslesme}")


def canliIzle(logYolu: str, rulesYolu: str, bekleme: float = 0.25):
    # Dosya kontrolü
    if not os.path.exists(logYolu):
        print(f"[ERR] Log dosyası bulunamadı: {logYolu}")
        return

    kurallar = kurallariYukle(rulesYolu)
    logTuru = logTuruTahminEt(logYolu)

    print(f"[TAIL] İzleniyor: {logYolu} (tür={logTuru}) | çıkış Ctrl+C")

    # Dosyayı açıp sonuna gidiyoruz
    with open(logYolu, "r", errors="replace") as dosya:
        dosya.seek(0, os.SEEK_END)

        # Dosya rotate kontrolü için inode ve pozisyon bilgisini saklıyoruz
        sonInode = os.fstat(dosya.fileno()).st_ino
        sonPozisyon = dosya.tell()

        while True:
            # Yeni satır var mı kontrol ediyoruz
            satir = dosya.readline()

            if satir:
                satir = satir.rstrip("\n")

                # Yeni satırı parse edip kurallara göre kontrol ediyoruz
                event = parseEt(logTuru, satir)
                eslesenler = satiriEslestir(kurallar, event)

                # Eşleşme varsa alarm gösterip kaydediyoruz
                if eslesenler:
                    for e in eslesenler:
                        print(f"[ALERT][{e['Derece'].upper()}][{e['Kaynak']}] {e['id']} | {event['raw']}")
                        csvYaz("outputs/events.csv", event, eslesenler)

                # Pozisyonu güncelliyoruz
                sonPozisyon = dosya.tell()
                continue

            # Yeni satır yoksa bir süre bekliyoruz
            time.sleep(bekleme)

            # Log dosyası rotate veya truncate olmuş mu kontrol ediyoruz
            try:
                durum = os.stat(logYolu)
            except FileNotFoundError:
                # Dosya geçici olarak silinmiş olabilir, bekleyip tekrar deniyoruz
                time.sleep(1)
                continue

            # İnode değişmişse dosya rotate olmuş demektir, yeni dosyayı açıyoruz
            if durum.st_ino != sonInode:
                dosya.close()
                dosya = open(logYolu, "r", errors="replace")
                sonInode = os.fstat(dosya.fileno()).st_ino
                sonPozisyon = 0
                print("[TAIL] Log rotate oldu, yeni dosyaya geçildi.")
                continue

            # Dosya boyutu küçülmüşse truncate olmuş demektir, başa dönüyoruz
            if durum.st_size < sonPozisyon:
                dosya.seek(0)
                sonPozisyon = dosya.tell()
                print("[TAIL] Dosya truncate oldu, başa dönüldü.")
