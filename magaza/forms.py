from django import forms
from .models import Urun
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

# --- YÖNETİCİ ÜRÜN EKLEME/DÜZENLEME FORMU ---
class UrunForm(forms.ModelForm):
    class Meta:
        model = Urun
        fields = ['kategori', 'isim', 'aciklama', 'fiyat', 'stok', 'resim_url']
        widgets = {
            'isim': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ürün Adı'}),
            'aciklama': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Açıklama'}),
            'fiyat': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stok': forms.NumberInput(attrs={'class': 'form-control'}),
            'resim_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'kategori': forms.Select(attrs={'class': 'form-control'}),
        }

# --- YENİ EKLENEN: E-POSTA ZORUNLU KAYIT FORMU ---
class KullaniciKayitFormu(UserCreationForm):
    # E-posta alanını zorunlu hale getiriyoruz
    email = forms.EmailField(required=True, help_text='Şifre sıfırlama işlemleri için geçerli bir e-posta giriniz.')

    class Meta(UserCreationForm.Meta):
        model = User
        # Sadece username değil, email'i de forma dahil ediyoruz
        fields = UserCreationForm.Meta.fields + ('email',)