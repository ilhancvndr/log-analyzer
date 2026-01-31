import re

def logTuruTahminEt(logYolu: str) -> str:
    # Dosya yoluna bakarak log türünü tahmin ediyoruz
    p = logYolu.lower()
    if "auth.log" in p or "secure" in p:
        return "auth"
    if "nginx" in p and ("access" in p or "error" in p):
        return "nginx"
    if "ufw" in p:
        return "ufw"
    if "syslog" in p or "messages" in p:
        return "syslog"
    return "genel"


def parseEt(logTuru: str, satir: str) -> dict:
    # Her zaman raw satırı saklıyoruz, mümkünse önemli alanları da çıkarıyoruz
    event = {
        "kaynak": logTuru,
        "raw": satir,
        "alanlar": {}
    }

    # Log türüne göre regex ile önemli bilgileri çıkarıyoruz
    if logTuru == "auth":
        # Auth loglarında başarısız giriş denemelerini yakalıyoruz
        m = re.search(r"Failed password for (invalid user )?(?P<user>\S+) from (?P<ip>\d+\.\d+\.\d+\.\d+)", satir)
        if m:
            event["alanlar"]["user"] = m.group("user")
            event["alanlar"]["ip"] = m.group("ip")

    elif logTuru == "nginx":
        # Nginx access log formatından IP, method, path ve status code çıkarıyoruz
        m = re.search(r'^(?P<ip>\d+\.\d+\.\d+\.\d+).+"(?P<method>GET|POST|PUT|DELETE|HEAD|OPTIONS|PATCH) (?P<path>[^ ]+) [^"]+" (?P<status>\d{3})', satir)
        if m:
            event["alanlar"]["ip"] = m.group("ip")
            event["alanlar"]["method"] = m.group("method")
            event["alanlar"]["path"] = m.group("path")
            event["alanlar"]["status"] = int(m.group("status"))

    elif logTuru == "ufw":
        # UFW loglarından kaynak IP ve hedef port bilgisini alıyoruz
        m = re.search(r"SRC=(?P<src>\d+\.\d+\.\d+\.\d+)", satir)
        if m:
            event["alanlar"]["ip"] = m.group("src")
        m = re.search(r"DPT=(?P<dpt>\d+)", satir)
        if m:
            event["alanlar"]["dpt"] = int(m.group("dpt"))

    return event 
