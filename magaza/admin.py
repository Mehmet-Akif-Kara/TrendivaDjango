from django.contrib import admin
from .models import Urun, Siparis, Kategori, Yorum

@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    search_fields = ('isim',)

@admin.register(Urun)
class UrunAdmin(admin.ModelAdmin):
    list_display = ('isim', 'kategori', 'fiyat', 'stok') # Panelde fiyat ve stok sütunları görünecek
    list_filter = ('kategori',)                          # Sağ tarafa kategori filtresi gelecek
    search_fields = ('isim',)                            # Arama çubuğu
    list_editable = ('fiyat', 'stok')                    # Ürünün içine girmeden fiyat ve stok güncelleyebileceksin!

@admin.register(Siparis)
class SiparisAdmin(admin.ModelAdmin):
    list_display = ('isim_soyisim', 'toplam_tutar', 'durum', 'siparis_tarihi')
    list_filter = ('durum', 'siparis_tarihi')
    search_fields = ('isim_soyisim', 'adres')
    list_editable = ('durum',)                           # Müşterinin siparişini panelden tek tıkla "Kargolandı" yapabileceksin!

@admin.register(Yorum)
class YorumAdmin(admin.ModelAdmin):
    list_display = ('kullanici', 'urun', 'tarih')
    list_filter = ('tarih',)