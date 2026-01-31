import yaml

def kurallariYukle(yol: str) -> list:
    with open(yol, "r", encoding="utf-8") as f:
        veri = yaml.safe_load(f) or {}
    return veri.get("Kurallar", [])

def satiriEslestir(kurallar: list, event: dict) -> list:

    raw = str(event.get("raw", ""))
    raw_kucuk = raw.lower()

    eslesenler = []

    for kural in kurallar:
        olay = kural.get("Olay")
        if not isinstance(olay, str) or not olay:
            continue

        if olay.lower() in raw_kucuk:
            eslesenler.append({
                "id": kural.get("id", "KURAL"),
                "Derece": kural.get("Derece", "bilinmiyor"),
                "Etiketler": kural.get("Etiketler", []),
                "Kaynak": event.get("kaynak", "genel"),
            })

    return eslesenler
