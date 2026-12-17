from django.core.exceptions import ValidationError
from django import forms
from .models import Produs

def valideaza_incepe_cu_litera_mare(text):
    if text and not text[0].isupper():
        raise ValidationError("Textul trebuie să înceapă cu literă mare.")

def valideaza_fara_cuvinte_interzise(text):
    if not text:
        return
    cuvinte_interzise = {"test", "demo", "sample", "fake"}
    tokens = {cuv.strip(".,!?;:\"'()[]").lower() for cuv in text.split()}
    if tokens & cuvinte_interzise:
        raise ValidationError("Textul conține un cuvânt nepermis.")

class ProdusForm(forms.ModelForm):

    pret_cumparare = forms.FloatField(
        required=True, help_text='Prețul cu care a fost cumpărat produsul',
        error_messages={
            'required': 'Te rugăm să introduci prețul de cumpărare.',
            'invalid': 'Introduceți un număr valid pentru prețul de cumpărare.',
        },
    )
    procentaj_adaugat = forms.IntegerField(
        required=True, help_text='Procentul cu care se mărește prețul de cumpărare',
        error_messages={
            'required': 'Te rugăm să introduci procentajul adăugat.',
            'invalid': 'Introduceți un număr întreg valid pentru procentaj.',
        },
    )

    nume = forms.CharField(
        max_length=50,
        validators=[
            valideaza_incepe_cu_litera_mare,
            valideaza_fara_cuvinte_interzise,
        ],
        error_messages={
            "unique": "Un produs cu acest nume există deja.",
            "blank": "Te rugăm să introduci un nume, nu poate fi gol.",
            "max_length": "Numele este prea lung (maxim 50 caractere).",
        },
    )

    descriere = forms.CharField(
        required=False,
        widget=forms.Textarea,
        validators=[valideaza_fara_cuvinte_interzise,],
    )

    class Meta:
        model = Produs
        fields = ['nume', 'descriere', 'pret_cumparare', 'procentaj_adaugat', 'companie_furnizatoare', 'brand', 'eficienta', 'categorii', 'stoc', 'imagine', 'taguri']
        labels = {
            'nume': 'Numele produsului',
            'descriere': 'Descrierea produsului',
            'pret_cumparare': 'Prețul de cumpărare (în RON)',
            'procentaj_adaugat': 'Procentaj adăugat la preț (număr natural)',
        }
        error_messages = {
            'nume': {
                'max_length': 'Numele este prea lung!',
                'required': 'Numele produsului este obligatoriu.'
            },
            'pret_cumparare': {
                'invalid': 'Introduceți un număr valid pentru prețul de cumpărare.'
            }
        }

    def clean_pret_cumparare(self):
        pret_cumparare = self.cleaned_data.get('pret_cumparare')
        if pret_cumparare is not None and pret_cumparare <= 0:
            raise forms.ValidationError("Prețul de cumpărare trebuie să fie pozitiv.")
        return pret_cumparare

    def clean_procentaj_adaugat(self):
        procentaj_adaugat = self.cleaned_data.get('procentaj_adaugat')
        if procentaj_adaugat is not None:
            if procentaj_adaugat <= 0:
                raise forms.ValidationError("Procentajul adăugat trebuie să fie pozitiv.")
            if procentaj_adaugat >= 400:
                raise forms.ValidationError("Prețul final nu poate fi de 5 ori mai scump.")
        return procentaj_adaugat

    def clean_descriere(self):
        descriere = self.cleaned_data.get('descriere')
        if descriere:
            has_letters = any(ch.isalpha() for ch in descriere)
            has_lowercase = any(ch.islower() for ch in descriere)
            if has_letters and not has_lowercase:
                    raise forms.ValidationError("Descrierea nu poate conține doar litere mari.")
        return descriere
    
    def clean(self):
        cleaned_data = super().clean()
        pret_cumparare = cleaned_data.get("pret_cumparare")
        procentaj_adaugat = cleaned_data.get("procentaj_adaugat")

        if pret_cumparare is not None and procentaj_adaugat is not None:
            if pret_cumparare + pret_cumparare * (procentaj_adaugat / 100) < 50:
                raise forms.ValidationError("Prețul produsului nu poate fi mai mic de 50 de lei.")

        return cleaned_data




