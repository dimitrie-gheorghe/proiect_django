from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.utils import timezone

class Categorie(models.Model):
    class Meta:
        ordering = ['nume']
        verbose_name_plural = "Categorii"
        constraints = [
            models.CheckConstraint(
                condition = ~models.Q(culoare__contains=' '),
                name = 'culoare_cu_spatii',
                violation_error_message = 'Culoarea nu poate contine spatii.',
            )
        ]
    nume = models.CharField(max_length=50, unique=True,
        error_messages={
            'unique': "O categorie cu acest nume există deja.",
            'blank': "Te rugăm să introduci un nume, nu poate fi gol.",
            'max_length': "Numele este prea lung (maxim 50 caractere)."
        }
    )
    descriere = models.TextField(null=True, blank=True)
    culoare = models.CharField(max_length=100, null=True, blank=True, help_text='o culoare reprezentativa care va fi folosita in stilizare')
    sigla = models.ImageField(upload_to='aplicatie_magazin/sigle/', help_text='o imagine reprezentativa pentru fiecare categorie')
    data_creare = models.DateTimeField(auto_now_add=True)
   
    def __str__(self):
        return f"{self.nume}: {self.descriere}, {self.culoare}"

class Brand(models.Model):
    class Meta:        
        ordering = ['nume']
        verbose_name_plural = "Branduri"
        constraints = [
            models.CheckConstraint(
                condition = ~models.Q(nume__contains=' '),
                name = 'nume_brand_cu_spatii',
                violation_error_message = 'Numele brandului nu poate contine spatii.',
            )
        ]
    nume = models.CharField(
        max_length=50, unique=True,
        error_messages={
            'unique': "Un brand cu acest nume există deja.",
            'blank': "Te rugăm să introduci un nume, nu poate fi gol.",
            'max_length': "Numele este prea lung (maxim 50 caractere)."
        }
    )
    descriere = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.nume}: {self.descriere}"

class CompaniePartenera(models.Model):
    class Meta:        
        ordering = ['nume']
        verbose_name_plural = "CompaniiPartenere"
        constraints = [
            models.CheckConstraint(
                condition = ~models.Q(numere_telefon__contains=['']),
                name = 'numar_telefon_gol',
                violation_error_message = 'Numerele de telefon nu pot fi goale.',
            )
        ]

    nume = models.CharField(
        max_length=200, unique=True,
        error_messages={
            'unique': "O companie cu acest nume există deja.",
            'blank': "Te rugăm să introduci un nume, nu poate fi gol.",
            'max_length': "Numele este prea lung (maxim 200 caractere)."
        }
    )
    email = models.EmailField(null=True, blank=True)
    numere_telefon = ArrayField(
        models.CharField(max_length=15),
        default=list,
        blank=True,
    )
    def __str__(self):
        return f"{self.nume}: {', '.join(self.numere_telefon)}"

class SediuCompanie(models.Model):
    class Meta:        
        verbose_name_plural = "SediiCompanii"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(numar_angajati__gte=50),
                name='numar_angajati_prea_mic',
                violation_error_message="Nu luam in considerare sediile care au mai putin de 50 de angajati!"
            )
        ]

    adresa = models.CharField(
        max_length=200, unique=True,
        error_messages={
            'unique': "Această adresă există deja.",
            'blank': "Te rugăm să introduci o adresă, nu poate fi goală.",
            'max_length': "Adresa este prea lungă (maxim 200 caractere)."
        }
    )
    numar_angajati = models.PositiveIntegerField()
    data_infiintare = models.DateField(default=None, null=True, blank=True)
    companie = models.ForeignKey(CompaniePartenera, on_delete=models.CASCADE, help_text='compania careia ii apartine sediul')

    def __str__(self):
        return f"Adresa sediului: {self.adresa}. Numar angajati: {self.numar_angajati}"

class Produs(models.Model):
    class Meta:        
        ordering = ['nume']
        verbose_name_plural = "Produse"
        indexes = [
            models.Index(fields=['nume', 'pret', 'eficienta', 'in_stoc'], name='nume_pret_ef_stoc_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                condition = models.Q(pret__gte=50),
                name = 'valoare_pret_prea_mica',
                violation_error_message="Pretul nu poate fi sub 50 de lei!"
            )
        ]


    categorii = models.ManyToManyField(Categorie, related_name='produse')

    nume = models.CharField(
        max_length=50,
        error_messages={
            'unique': "Un produs cu acest nume există deja.",
            'blank': "Te rugăm să introduci un nume, nu poate fi gol.",
            'max_length': "Numele este prea lung (maxim 50 caractere)."
        }
    )
    pret = models.FloatField(default=None)
    companie_furnizatoare = models.ForeignKey(CompaniePartenera, on_delete=models.CASCADE)
    descriere = models.TextField(null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)

    class EficientaChoices(models.TextChoices):
        OPT1 = 'A', 'eficienta A'
        OPT2 = 'B', 'eficienta B'
        OPT3 = 'C', 'eficienta C'
        OPT4 = 'D', 'eficienta D'
        OPT5 = 'E', 'eficienta E'
        OPT6 = 'F', 'eficienta F'
        OPT7 = 'G', 'eficienta G'

    eficienta = models.CharField(
        max_length=5,
        choices=EficientaChoices.choices,
        default=EficientaChoices.OPT7,
        help_text='A este eficienta cea mai mare, G este eficienta cea mai mica'
    )

    in_stoc = models.BooleanField(default=False, help_text='True daca produsul este in stoc, False daca nu este')

    def __str__(self):
        return f"{self.nume}: {self.descriere}"
