from collections import Counter

def ozetBaslat() -> dict:
    # Analiz sırasında toplayacağımız tüm istatistikleri tutacak yapıyı hazırlıyoruz
    # Counter kullanarak her bir değerin kaç kez geçtiğini sayıyoruz
    return {
        "toplamSatir": 0,
        "toplamEslesme": 0,
        "dereceSayac": Counter(),
        "kuralSayac": Counter(),
        "kaynakSayac": Counter(),
        "ipSayac": Counter(),
        "userSayac": Counter(),
        "pathSayac": Counter(),
        "statusSayac": Counter(),
    }

def ozetGuncelle(ozet: dict, event: dict, eslesenler: list):
    # Her log satırı işlendiğinde bu fonksiyon çağrılıyor
    # İstatistikleri güncelliyoruz
    ozet["toplamSatir"] += 1

    # Eşleşme yoksa sadece satır sayısını artırıp çıkıyoruz
    if not eslesenler:
        return
    
    # Parse edilmiş alanları alıyoruz
    alanlar = event.get("alanlar", {}) or {}

    ip = alanlar.get("ip")
    user = alanlar.get("user")
    path = alanlar.get("path")
    status = alanlar.get("status")

    # Sadece alarm üreten satırlardaki bilgileri sayıyoruz
    # Bu sayede en çok sorun çıkaran IP'leri, kullanıcıları vs. görebiliyoruz
    if ip:
        ozet["ipSayac"][str(ip)] += len(eslesenler)
    if user:
        ozet["userSayac"][str(user)] += len(eslesenler)
    if path:
        ozet["pathSayac"][str(path)] += len(eslesenler)
    if status is not None:
        ozet["statusSayac"][str(status)] += len(eslesenler)

    # Kaynak ve genel istatistikleri güncelliyoruz
    kaynak = event.get("kaynak", "genel")
    ozet["kaynakSayac"][kaynak] += len(eslesenler)
    ozet["toplamEslesme"] += len(eslesenler)

    # Her eşleşen kural için derece ve kural ID sayılarını artırıyoruz
    for e in eslesenler:
        derece = str(e.get("Derece", "bilinmiyor")).lower()
        kuralId = str(e.get("id", "KURAL"))

        ozet["dereceSayac"][derece] += 1
        ozet["kuralSayac"][kuralId] += 1

def ozetYazdir(ozet: dict, topKural: int = 5):
    # Analiz bittiğinde tüm istatistikleri güzel bir formatta yazdırıyoruz
    print("\n========== ÖZET RAPOR ==========")
    print(f"Toplam satır      : {ozet['toplamSatir']}")
    print(f"Toplam eşleşme    : {ozet['toplamEslesme']}")

    # Derece dağılımını gösteriyoruz (kritik, yüksek, orta, düşük gibi)
    if ozet["dereceSayac"]:
        print("\n[Derece Dağılımı]")
        for derece, adet in ozet["dereceSayac"].most_common():
            print(f"- {derece}: {adet}")
    else:
        print("\n[Derece Dağılımı]\n- eşleşme yok")

    # Hangi log kaynaklarından ne kadar alarm geldiğini gösteriyoruz
    if ozet["kaynakSayac"]:
        print("\n[Kaynak Dağılımı]")
        for kaynak, adet in ozet["kaynakSayac"].most_common():
            print(f"- {kaynak}: {adet}")
    else:
        print("\n[Kaynak Dağılımı]\n- eşleşme yok")

    # En çok tetiklenen kuralları listeliyoruz
    if ozet["kuralSayac"]:
        print(f"\n[Top {topKural} Kural]")
        for kural, adet in ozet["kuralSayac"].most_common(topKural):
            print(f"- {kural}: {adet}")
    else:
        print(f"\n[Top {topKural} Kural]\n- eşleşme yok")

    # En çok görülen IP, kullanıcı, path ve status kodlarını gösteriyoruz
    def _topYaz(baslik, sayac, n=5):
        print(f"\n[{baslik}]")
        if sayac:
            for x, a in sayac.most_common(n):
                print(f"- {x}: {a}")
        else:
            print("- veri yok")

    _topYaz("Top 5 IP", ozet.get("ipSayac"), 5)
    _topYaz("Top 5 User", ozet.get("userSayac"), 5)
    _topYaz("Top 5 Path", ozet.get("pathSayac"), 5)
    _topYaz("Status Dağılımı", ozet.get("statusSayac"), 10)

    print("================================\n")