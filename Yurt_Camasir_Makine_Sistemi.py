import sqlite3
from datetime import datetime

print("Yurt Çamaşır Makinesi Sıra ve Rezervasyon Takip Sistemi")

baglanti = sqlite3.connect("yurt_camasir.db")
imlec = baglanti.cursor()

imlec.execute("""
CREATE TABLE IF NOT EXISTS kullanicilar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_adi TEXT,
    sifre TEXT,
    rol TEXT
)
""")

imlec.execute("""
CREATE TABLE IF NOT EXISTS makineler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    makine_adi TEXT,
    durum TEXT
)
""")

imlec.execute("""
CREATE TABLE IF NOT EXISTS rezervasyonlar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici TEXT,
    makine TEXT,
    saat TEXT,
    tarih TEXT
)
""")

baglanti.commit()

imlec.execute("SELECT * FROM kullanicilar")
kullanicilar = imlec.fetchall()

if len(kullanicilar) == 0:
    imlec.execute("INSERT INTO kullanicilar (kullanici_adi, sifre, rol) VALUES (?, ?, ?)",
                  ("ogrenci1", "1234", "ogrenci"))
    imlec.execute("INSERT INTO kullanicilar (kullanici_adi, sifre, rol) VALUES (?, ?, ?)",
                  ("admin", "admin123", "gorevli"))

    baglanti.commit()

imlec.execute("SELECT * FROM makineler")
makineler = imlec.fetchall()

if len(makineler) == 0:
    imlec.execute("INSERT INTO makineler (makine_adi, durum) VALUES (?, ?)",
                  ("Makine1", "Boş"))
    imlec.execute("INSERT INTO makineler (makine_adi, durum) VALUES (?, ?)",
                  ("Makine2", "Boş"))
    imlec.execute("INSERT INTO makineler (makine_adi, durum) VALUES (?, ?)",
                  ("Makine3", "Boş"))

    baglanti.commit()


class Kullanici:
    def __init__(self, kullanici_adi, rol):
        self.kullanici_adi = kullanici_adi
        self.rol = rol

def log_yaz(mesaj):
    with open("log.txt", "a", encoding="utf-8") as dosya:
        dosya.write(f"{datetime.now()} -> {mesaj}\n")

def makineleri_goster():
    imlec.execute("SELECT * FROM makineler")
    makineler = imlec.fetchall()

    print("\n--- MAKİNELER ---")

    for makine in makineler:
        print(f"{makine[1]} -> {makine[2]}")


def rezervasyon_yap(kullanici_adi):
    makineleri_goster()

    makine_sec = input("Makine seçiniz: ").strip()
    saat = input("Saat giriniz (örn: 14:00): ").strip()
    imlec.execute("SELECT durum FROM makineler WHERE makine_adi = ?", (makine_sec,))
    sonuc = imlec.fetchone()

    if sonuc is None:
        print("Böyle bir makine bulunamadı.")
        return

    durum = sonuc[0]

    if durum == "Dolu":
        print("Bu makine dolu.")
        return

    if durum == "Arızalı":
        print("Bu makine arızalı.")
        return

    tarih = datetime.now().strftime("%d-%m-%Y")

    imlec.execute("""
    INSERT INTO rezervasyonlar (kullanici, makine, saat, tarih)
    VALUES (?, ?, ?, ?)
    """, (kullanici_adi, makine_sec, saat, tarih))

    imlec.execute("""
    UPDATE makineler
    SET durum = ?
    WHERE makine_adi = ?
    """, ("Dolu", makine_sec))

    baglanti.commit()
    print("Rezervasyon başarıyla oluşturuldu.")
    log_yaz(f"{kullanici_adi} kullanıcısı rezervasyon oluşturdu.")

def rezervasyonlarimi_goster(kullanici_adi):
    imlec.execute("""
    SELECT * FROM rezervasyonlar
    WHERE kullanici = ?
    """, (kullanici_adi,))

    rezervasyonlar = imlec.fetchall()

    print("\n--- REZERVASYONLARIM ---")

    if len(rezervasyonlar) == 0:
        print("Rezervasyon bulunamadı.")
    else:
        for r in rezervasyonlar:
            print(f"Makine: {r[2]} | Saat: {r[3]} | Tarih: {r[4]}")


def rezervasyon_iptal(kullanici_adi):
    rezervasyonlarimi_goster(kullanici_adi)

    makine = input("İptal etmek istediğiniz makineyi giriniz: ").strip()

    imlec.execute("""
    DELETE FROM rezervasyonlar
    WHERE kullanici = ? AND makine = ?
    """, (kullanici_adi, makine))

    imlec.execute("""
    UPDATE makineler
    SET durum = ?
    WHERE makine_adi = ?
    """, ("Boş", makine))

    baglanti.commit()
    print("Rezervasyon iptal edildi.")
    log_yaz(f"{kullanici_adi} rezervasyon iptal etti.")


def tum_rezervasyonlari_goster():
    imlec.execute("SELECT * FROM rezervasyonlar")
    rezervasyonlar = imlec.fetchall()

    print("\n--- TÜM REZERVASYONLAR ---")

    if len(rezervasyonlar) == 0:
        print("Rezervasyon bulunmamaktadır.")
    else:
        for r in rezervasyonlar:
            print(f"Kullanıcı: {r[1]} | Makine: {r[2]} | Saat: {r[3]} | Tarih: {r[4]}")


def makine_durumu_guncelle():
    makineleri_goster()

    makine = input("Makine adı giriniz: ").strip()
    yeni_durum = input("Yeni durum giriniz (Boş / Dolu / Arızalı): ").strip().capitalize()

    if yeni_durum not in ["Boş", "Dolu", "Arızalı"]:
        print("Geçersiz durum girdiniz.")
        return

    imlec.execute("""
    UPDATE makineler
    SET durum = ?
    WHERE makine_adi = ?
    """, (yeni_durum, makine))

    baglanti.commit()
    print("Makine durumu güncellendi.")
    log_yaz(f"{makine} durumu {yeni_durum} olarak güncellendi.")

while True:

    print("\n--- ANA MENÜ ---")
    print("1 - Öğrenci Girişi")
    print("2 - Görevli Girişi")
    print("3 - Çıkış")

    try:
        secim = int(input("Seçim yapınız: "))
    except:
        print("Lütfen sayı giriniz.")
        continue

    if secim == 1:

        kullanici_adi = input("Kullanıcı adı: ").strip().lower()
        sifre = input("Şifre: ").strip()

        imlec.execute("""
        SELECT * FROM kullanicilar
        WHERE kullanici_adi = ? AND sifre = ? AND rol = ?
        """, (kullanici_adi, sifre, "ogrenci"))

        kullanici = imlec.fetchone()

        if kullanici:

            aktif_kullanici = Kullanici(kullanici_adi, "ogrenci")

            print("Öğrenci girişi başarılı.")

            log_yaz(f"{kullanici_adi} giriş yaptı.")

            while True:
                print("\n--- ÖĞRENCİ PANELİ ---")
                print("1 - Makineleri Görüntüle")
                print("2 - Rezervasyon Yap")
                print("3 - Rezervasyonlarım")
                print("4 - Rezervasyon İptal")
                print("5 - Çıkış")

                try:
                    ogr_secim = int(input("Seçim: "))
                except:
                    print("Lütfen sayı giriniz.")
                    continue

                if ogr_secim == 1:
                    makineleri_goster()
                elif ogr_secim == 2:
                    rezervasyon_yap(aktif_kullanici.kullanici_adi)
                elif ogr_secim == 3:
                    rezervasyonlarimi_goster(aktif_kullanici.kullanici_adi)
                elif ogr_secim == 4:
                    rezervasyon_iptal(aktif_kullanici.kullanici_adi)
                elif ogr_secim == 5:
                    print("Çıkış yapıldı.")
                    break
                else:
                    print("Hatalı seçim.")

        else:
            print("Kullanıcı adı veya şifre yanlış.")

    elif secim == 2:

        kullanici_adi = input("Kullanıcı adı: ").strip().lower()
        sifre = input("Şifre: ").strip()

        imlec.execute("""
        SELECT * FROM kullanicilar
        WHERE kullanici_adi = ? AND sifre = ? AND rol = ?
        """, (kullanici_adi, sifre, "gorevli"))

        kullanici = imlec.fetchone()

        if kullanici:

            aktif_kullanici = Kullanici(kullanici_adi, "gorevli")
            print("Görevli girişi başarılı.")
            log_yaz(f"{kullanici_adi} giriş yaptı.")

            while True:
                print("\n--- GÖREVLİ PANELİ ---")
                print("1 - Makineleri Görüntüle")
                print("2 - Tüm Rezervasyonları Gör")
                print("3 - Makine Durumu Güncelle")
                print("4 - Çıkış")

                try:
                    gorevli_secim = int(input("Seçim: "))
                except:
                    print("Lütfen sayı giriniz.")
                    continue

                if gorevli_secim == 1:
                    makineleri_goster()
                elif gorevli_secim == 2:
                    tum_rezervasyonlari_goster()
                elif gorevli_secim == 3:
                    makine_durumu_guncelle()
                elif gorevli_secim == 4:
                    print("Çıkış yapıldı.")
                    break
                else:
                    print("Hatalı seçim.")

        else:
            print("Kullanıcı adı veya şifre yanlış.")

    elif secim == 3:
        print("Program kapatıldı.")
        break
    else:
        print("Hatalı seçim yaptınız.")

baglanti.close()