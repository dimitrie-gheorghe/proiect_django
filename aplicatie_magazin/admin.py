from django.contrib import admin
from .models import Categorie, Brand, CompaniePartenera, SediuCompanie, Produs

admin.site.register(Categorie)
admin.site.register(Brand)
admin.site.register(CompaniePartenera)
admin.site.register(SediuCompanie)
admin.site.register(Produs)

admin.site.site_header = "Panou de Administrare Site"
admin.site.site_title = "Admin Site"
admin.site.index_title = "Bine ai venit în panoul de administrare"

