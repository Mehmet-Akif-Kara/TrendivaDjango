from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from magaza.views import (
    ana_sayfa, urun_detay, sepete_ekle, sepetten_cikar, sepet_goruntule, 
    siparis_tamamla, kayit_ol, giris_yap, cikis_yap, profil,
    yonetici_paneli, urun_ekle, urun_duzenle, urun_sil, api_urunler
)

urlpatterns = [
    path('admin/', admin.site.urls), # Orijinal admin durabilir, zararı yok
    path('', ana_sayfa, name='ana_sayfa'), 
    path('urun/<int:id>/', urun_detay, name='urun_detay'), 
    path('sepete-ekle/<int:id>/', sepete_ekle, name='sepete_ekle'), 
    path('sepetten-cikar/<int:id>/', sepetten_cikar, name='sepetten_cikar'),
    path('sepetim/', sepet_goruntule, name='sepet_goruntule'),      
    path('siparis-tamamla/', siparis_tamamla, name='siparis_tamamla'),
    path('kayit-ol/', kayit_ol, name='kayit_ol'),
    path('giris-yap/', giris_yap, name='giris_yap'),
    path('cikis-yap/', cikis_yap, name='cikis_yap'),
    path('profil/', profil, name='profil'), 

    # --- SİTE İÇİ ÖZEL YÖNETİM PANELİ (CRUD VE RAPORLAR) ---
    path('yonetim/', yonetici_paneli, name='yonetici_paneli'),
    path('yonetim/urun-ekle/', urun_ekle, name='urun_ekle'),
    path('yonetim/urun-duzenle/<int:id>/', urun_duzenle, name='urun_duzenle'),
    path('yonetim/urun-sil/<int:id>/', urun_sil, name='urun_sil'),

    # --- MOBİL API ---
    path('api/urunler/', api_urunler, name='api_urunler'),

    # --- ŞİFRE SIFIRLAMA KRİTERİ ---
    path('sifre-sifirla/', auth_views.PasswordResetView.as_view(template_name='sifre_sifirla.html'), name='password_reset'),
    path('sifre-sifirla/basarili/', auth_views.PasswordResetDoneView.as_view(template_name='sifre_sifirla_basarili.html'), name='password_reset_done'),
    path('sifre-sifirla-onay/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='sifre_sifirla_onay.html'), name='password_reset_confirm'),
    path('sifre-sifirla-tamam/', auth_views.PasswordResetCompleteView.as_view(template_name='sifre_sifirla_tamam.html'), name='password_reset_complete'),
]