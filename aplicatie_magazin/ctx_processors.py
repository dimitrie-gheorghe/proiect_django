from django.conf import settings
from aplicatie_magazin.models import Categorie, Produs

def procesare(request):
    return {
        "date_firma": settings.DATE_FIRMA
    }

def procesare_categorii(request):
    c = list(Categorie.objects.values_list('nume', flat=True))
    for i in range(len(c)):
        p = Produs.objects.filter(categorii__nume__iexact=c[i])
        if p.count() == 0:
            c[i] = None
    return {
        "categorii_meniu": [nume for nume in c if nume is not None],
    }