from .forms import UrunForm, KullaniciKayitFormu
from django.http import JsonResponse
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages # YENİ: BİLDİRİM SİSTEMİ
from .models import Urun, Siparis, Kategori, Yorum

def ana_sayfa(request):
    kategoriler = Kategori.objects.all()
    kategori_id = request.GET.get('kategori')
    aranan_kelime = request.GET.get('q')

    urunler = Urun.objects.all()

    if kategori_id:
        urunler = urunler.filter(kategori_id=kategori_id)

    if aranan_kelime:
        urunler = urunler.filter(isim__icontains=aranan_kelime)

    return render(request, 'index.html', {
        'urunler': urunler, 
        'aranan_kelime': aranan_kelime,
        'kategoriler': kategoriler,
        'secili_kategori': str(kategori_id) if kategori_id else None
    })

def urun_detay(request, id):
    urun = get_object_or_404(Urun, id=id)
    yorumlar = urun.yorumlar.all().order_by('-tarih')

    if request.method == 'POST' and request.user.is_authenticated:
        yorum_metni = request.POST.get('yorum')
        if yorum_metni:
            Yorum.objects.create(urun=urun, kullanici=request.user, metin=yorum_metni)
            messages.success(request, "Yorumunuz başarıyla yayınlandı!") # BİLDİRİM
            return redirect('urun_detay', id=urun.id)

    return render(request, 'urun_detay.html', {'urun': urun, 'yorumlar': yorumlar})

def sepete_ekle(request, id):
    urun = get_object_or_404(Urun, id=id)
    sepet = request.session.get('sepet', {})
    urun_id_str = str(urun.id)
    suanki_miktar = sepet.get(urun_id_str, {}).get('miktar', 0)
    
    if suanki_miktar < urun.stok:
        if urun_id_str in sepet:
            sepet[urun_id_str]['miktar'] += 1
        else:
            sepet[urun_id_str] = {'isim': urun.isim, 'fiyat': str(urun.fiyat), 'resim_url': urun.resim_url, 'miktar': 1}
        request.session['sepet'] = sepet
        messages.success(request, f"{urun.isim} sepete eklendi! 🛒") # BİLDİRİM
    else:
        messages.error(request, "Maalesef stokta daha fazla ürün yok!") # BİLDİRİM
        
    return redirect('sepet_goruntule')

def sepetten_cikar(request, id):
    sepet = request.session.get('sepet', {})
    urun_id_str = str(id)
    if urun_id_str in sepet:
        del sepet[urun_id_str]
        request.session['sepet'] = sepet
        messages.warning(request, "Ürün sepetinizden çıkarıldı. 🗑️") # BİLDİRİM
    return redirect('sepet_goruntule')

def sepet_goruntule(request):
    sepet = request.session.get('sepet', {})
    toplam_tutar = sum(float(item['fiyat']) * item['miktar'] for item in sepet.values())
    return render(request, 'sepet.html', {'sepet': sepet, 'toplam_tutar': toplam_tutar})

def siparis_tamamla(request):
    sepet = request.session.get('sepet', {})
    if not sepet:
        return redirect('ana_sayfa')
        
    toplam_tutar = sum(float(item['fiyat']) * item['miktar'] for item in sepet.values())

    if request.method == 'POST':
        isim = request.POST.get('isim')
        adres = request.POST.get('adres')
        
        Siparis.objects.create(
            kullanici=request.user if request.user.is_authenticated else None,
            isim_soyisim=isim,
            adres=adres,
            toplam_tutar=toplam_tutar
        )
        for item_id, item_data in sepet.items():
            urun = Urun.objects.get(id=int(item_id))
            if urun.stok >= item_data['miktar']:
                urun.stok -= item_data['miktar']
                urun.save()
        request.session['sepet'] = {}
        return render(request, 'tesekkurler.html')

    return render(request, 'siparis_formu.html', {'toplam_tutar': toplam_tutar})

@login_required(login_url='giris_yap')
def profil(request):
    gecmis_siparisler = Siparis.objects.filter(kullanici=request.user).order_by('-siparis_tarihi')
    return render(request, 'profil.html', {'siparisler': gecmis_siparisler})

# --- GÜNCELLENEN KAYIT OLMA FONKSİYONU ---
def kayit_ol(request):
    if request.method == 'POST':
        form = KullaniciKayitFormu(request.POST) # E-posta zorunlu formumuz tetikleniyor
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Aramıza hoşgeldin! Kaydın başarıyla oluşturuldu. 🎉")
            return redirect('ana_sayfa')
    else:
        form = KullaniciKayitFormu() # E-posta zorunlu formumuz tetikleniyor
    return render(request, 'kayit.html', {'form': form})

def giris_yap(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Tekrar hoşgeldin, {user.username}! 🚀") # BİLDİRİM
            return redirect('ana_sayfa')
    else:
        form = AuthenticationForm()
    return render(request, 'giris.html', {'form': form})

def cikis_yap(request):
    logout(request)
    messages.info(request, "Hesabınızdan güvenli bir şekilde çıkış yapıldı. 👋") # BİLDİRİM
    return redirect('ana_sayfa')

# --- YÖNETİCİ (ADMİN) ÖZEL İŞLEMLERİ ---
@staff_member_required(login_url='giris_yap')
def yonetici_paneli(request):
    """Hem raporları hem de ürün listesini gösteren ana yönetim paneli"""
    urunler = Urun.objects.all().order_by('-id')
    siparisler = Siparis.objects.all().order_by('-siparis_tarihi')
    
    # Kriter: Tarih aralığı filtreleme
    zaman = request.GET.get('zaman', 'tum')
    if zaman == 'bugun':
        siparisler = siparisler.filter(siparis_tarihi__date=timezone.now().date())
    elif zaman == 'bu_hafta':
        bir_hafta_once = timezone.now() - timedelta(days=7)
        siparisler = siparisler.filter(siparis_tarihi__gte=bir_hafta_once)

    # Kriter: Görsel Grafik (Pasta/Sütun) için veri hazırlama
    hazirlaniyor = siparisler.filter(durum='Hazırlanıyor').count()
    kargoda = siparisler.filter(durum='Kargoya Verildi').count()
    teslim = siparisler.filter(durum='Teslim Edildi').count()

    return render(request, 'yonetici_paneli.html', {
        'urunler': urunler,
        'siparisler': siparisler,
        'grafik_veri': [hazirlaniyor, kargoda, teslim]
    })

@staff_member_required(login_url='giris_yap')
def urun_ekle(request):
    if request.method == 'POST':
        form = UrunForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Ürün başarıyla eklendi! 🚀")
            return redirect('yonetici_paneli')
    else:
        form = UrunForm()
    return render(request, 'urun_formu.html', {'form': form, 'islem': 'Ekle'})

@staff_member_required(login_url='giris_yap')
def urun_duzenle(request, id):
    urun = get_object_or_404(Urun, id=id)
    if request.method == 'POST':
        form = UrunForm(request.POST, instance=urun)
        if form.is_valid():
            form.save()
            messages.success(request, "Ürün başarıyla güncellendi! 🔄")
            return redirect('yonetici_paneli')
    else:
        form = UrunForm(instance=urun)
    return render(request, 'urun_formu.html', {'form': form, 'islem': 'Düzenle'})

@staff_member_required(login_url='giris_yap')
def urun_sil(request, id):
    urun = get_object_or_404(Urun, id=id)
    urun.delete()
    messages.error(request, "Ürün sistemden silindi. 🗑️")
    return redirect('yonetici_paneli')

# --- MOBİL UYGULAMA API KRİTERİ ---
def api_urunler(request):
    urunler = Urun.objects.all()
    data = [{'id': u.id, 'isim': u.isim, 'fiyat': float(u.fiyat), 'stok': u.stok} for u in urunler]
    return JsonResponse({'urunler': data}, safe=False)