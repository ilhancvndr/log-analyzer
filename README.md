# Log Analyzer

Log dosyalarını analiz eden ve kurallara göre alarm üreten bir Python uygulaması.

## Genel Mantık

Uygulama log dosyalarını okuyup, tanımlı kurallara göre eşleşme kontrolü yapar. Eşleşen satırlar alarm olarak gösterilir ve CSV dosyasına kaydedilir. Analiz sonunda özet istatistikler sunulur.

## Özellikler

- **Batch Analiz**: Log dosyasını baştan sona tarayarak analiz eder
- **Canlı İzleme**: Dosyaya yeni satırlar eklendikçe gerçek zamanlı kontrol yapar (tail benzeri)
- **Kural Tabanlı Eşleştirme**: YAML dosyasında tanımlı kurallara göre log satırlarını kontrol eder
- **CSV Raporlama**: Eşleşen olayları CSV formatında kaydeder
- **Özet İstatistikler**: Analiz sonunda IP, kullanıcı, path, status kodları gibi metrikleri gösterir

## Desteklenen Log Türleri

- Auth log (SSH giriş denemeleri)
- Nginx access/error log
- UFW firewall log
- Syslog
- Genel log formatları

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
python main.py
```

Program menü üzerinden çalışır:
1. Batch Analiz: Tüm dosyayı analiz eder
2. Canlı İzleme: Dosyayı gerçek zamanlı izler (Ctrl+C ile çıkış)
3. Çıkış

## Yapılandırma

Kurallar `rules.yaml` dosyasında tanımlanır. Her kural bir olay metni, derece (kritik, yüksek, orta, düşük) ve etiketler içerir.

## Çıktılar

- Ekranda alarm mesajları gösterilir
- `outputs/events.csv` dosyasına eşleşen olaylar kaydedilir
- Analiz sonunda özet rapor yazdırılır
