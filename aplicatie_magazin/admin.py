from django.contrib import admin
from .models import Categorie, Brand, CompaniePartenera, SediuCompanie, Produs
from django.http import HttpResponse
from django.utils.html import format_html


class CategorieAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Date generale', {
            'fields': ('nume', 'sigla')
        }),
        ('Date specifice', {
            'fields': ('descriere', 'culoare'),
            'classes': ('collapse',),
        }),
    )

    search_fields = ('nume', 'descriere')
    search_help_text = 'HELP TEXT: căutarea se face în nume și în descriere.'


class BrandAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'descriere')
    search_help_text = 'HELP TEXT: căutarea se face în nume și în descriere.'

class CompanieParteneraAdmin(admin.ModelAdmin):
    search_fields = ('nume', 'email')
    search_help_text = 'HELP TEXT: căutarea se face în nume și în email.'

class SediuCompanieAdmin(admin.ModelAdmin):
    search_fields = ('adresa', 'numar_angajati')
    search_help_text = 'HELP TEXT: căutarea se face în adresă și în numărul de angajați.'

class ProdusAdmin(admin.ModelAdmin):
    @admin.display(
        description = 'Nume formatat',
        ordering = 'nume',
        empty_value = 'Numele nu are cum sa fie empty'
    )
    def nume_formatat(self, obj):
        if obj.nume:
            return format_html(
                "<b style='color: orange;'>{}</b>",
                obj.nume,
            )
        return None

    @admin.display(
        description = 'Nume brand',
        ordering = 'nume',
        empty_value = 'Numele nu are cum sa fie empty'
    )
    def nume_brand(self, obj):
        if obj.brand.nume:
            return format_html(
                "<b>{}</b>",
                obj.brand.nume,
            )
        return None
    
    list_display = ('nume_formatat', 'descriere', 'nume_brand', 'pret')

    search_fields = ('nume', 'descriere')
    search_help_text = 'HELP TEXT: căutarea se face în nume și în descriere.'
   
    ordering = ('-pret',)

    list_filter = ('brand', 'pret')

    list_per_page = 5

    actions = ['aplica_micsorare_pret', 'aplica_marire_pret']    

    @admin.action(description="Micșorează prețul cu 15%%")
    def aplica_micsorare_pret(modeladmin, request, queryset):
        for obj in queryset:
            obj.pret = round(obj.pret - 0.15 * obj.pret, 2)
            obj.save(update_fields=["pret"])

    @admin.action(description="Mărește prețul cu 15%%")
    def aplica_marire_pret(modeladmin, request, queryset):
        for obj in queryset:
            obj.pret = round(obj.pret + 0.15 * obj.pret, 2)
            obj.save(update_fields=["pret"])

admin.site.site_title = "Admin Site"
admin.site.site_header = "Panou de Administrare Site"
admin.site.index_title = "Bine ai venit în panoul de administrare"

admin.site.site_url = '/aplicatie_magazin/'

admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(CompaniePartenera, CompanieParteneraAdmin)
admin.site.register(SediuCompanie, SediuCompanieAdmin)
admin.site.register(Produs, ProdusAdmin)
