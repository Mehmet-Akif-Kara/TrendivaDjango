from django.db import models
from django.contrib.auth.models import User

class Kategori(models.Model):
    isim = models.CharField(max_length=100, verbose_name="Kategori Adı")
    def __str__(self): return self.isim

class Urun(models.Model):
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Kategori")
    isim = models.CharField(max_length=200, verbose_name="Ürün Adı")
    aciklama = models.TextField(verbose_name="Ürün Açıklaması")
    fiyat = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Fiyat (TL)")
    resim_url = models.URLField(blank=True, null=True, verbose_name="Resim Linki")
    stok = models.PositiveIntegerField(default=5, verbose_name="Stok Adedi")
    def __str__(self): return self.isim

class Siparis(models.Model):
    # YENİ: SİPARİŞ DURUM SEÇENEKLERİ
    DURUM_SECENEKLERI = (
        ('Hazırlanıyor', '📦 Hazırlanıyor'),
        ('Kargoya Verildi', '🚚 Kargoya Verildi'),
        ('Teslim Edildi', '✅ Teslim Edildi'),
    )
    kullanici = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Müşteri Hesabı")
    isim_soyisim = models.CharField(max_length=150, verbose_name="Teslimat İsmi")
    adres = models.TextField(verbose_name="Teslimat Adresi")
    toplam_tutar = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Ödenen Tutar")
    durum = models.CharField(max_length=50, choices=DURUM_SECENEKLERI, default='Hazırlanıyor', verbose_name="Sipariş Durumu") # YENİ EKLENDİ
    siparis_tarihi = models.DateTimeField(auto_now_add=True, verbose_name="Sipariş Tarihi")
    def __str__(self): return f"{self.isim_soyisim} - {self.toplam_tutar} TL"

class Yorum(models.Model):
    urun = models.ForeignKey(Urun, on_delete=models.CASCADE, related_name='yorumlar', verbose_name="Ürün")
    kullanici = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Kullanıcı")
    metin = models.TextField(verbose_name="Yorum")
    tarih = models.DateTimeField(auto_now_add=True, verbose_name="Yorum Tarihi")
    def __str__(self): return f"{self.kullanici.username} - {self.urun.isim}"