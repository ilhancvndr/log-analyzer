from analyzer import batchAnaliz, canliIzle

# Kurallar dosyasının yolu, buradan hangi log satırlarının alarm üreteceğini belirliyoruz
KURAL_YOLU = "rules.yaml"

def menu():
    print("\n=== LOG ANALYZER ===")
    print("1) Batch Analiz (dosyayı baştan oku)")
    print("2) Canlı İzleme (tail)")
    print("3) Çıkış")
    return input("Seçim: ").strip()

def main():
    while True:
        secim = menu()

        if secim == "1":
            # Batch modda tüm dosyayı baştan sona tarayıp analiz ediyoruz
            logYolu = input("Log yolu (örn /var/log/auth.log): ").strip()
            batchAnaliz(logYolu, KURAL_YOLU)

        elif secim == "2":
            # Canlı izleme modu, dosyaya yeni satırlar eklendikçe kontrol ediyor
            logYolu = input("Log yolu (örn /var/log/auth.log): ").strip()
            try:
                canliIzle(logYolu, KURAL_YOLU)
            except KeyboardInterrupt:
                # Ctrl+C ile çıkış yapıldığında düzgün bir mesaj gösteriyoruz
                print("\n[OK] Canlı izleme durduruldu.")

        elif secim == "3":
            print("[OK] Çıkış.")
            break

        else:
            print("[ERR] Yanlış seçim.")

if __name__ == "__main__":
    main()
