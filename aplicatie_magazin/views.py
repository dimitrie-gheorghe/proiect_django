import random
import logging
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render, redirect
from django.http import Http404, HttpResponseForbidden, HttpResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth.models import User, Permission
from django.conf import settings
import datetime as dt
import locale

from aplicatie_magazin.models import Produs, Categorie
from .forms import ProdusForm

locale.setlocale(locale.LC_ALL, 'ro_RO.UTF-8')

logger = logging.getLogger('django')

accesari = []
def actualizeaza_accesari(request):
    global accesari
    a = Accesare(request)
    accesari.append(a)

class Accesare:
    contor = 1
    def __init__(self, request, parametri={}):
        self.id = Accesare.contor
        Accesare.contor += 1
        self.ip_client = request.ip
        self.parametri = parametri
        self.url = request.get_full_path()
        self.data = dt.datetime.now()
        self.pg = request.path[len("/aplicatie_magazin"):]
        #self.request = request
        
    def __str__(self):
        return f"""<ul>
            <li>Accesare. ID: {self.id}</li>
            <li>string_url: {self.url}</li>
            <li>pagina: {self.pg}</li>
            <li>calculeaza_data: {self.data}</li>
            <li>accesari_afisate_parametri: {self.accesari_afisate_parametri()}</li></ul>
        """

    def get_id(self):
        return self.id

    def accesari_afisate_parametri(self):
        return [
            ("id", self.id),
            ("ip_client", self.ip_client),
            ("parametri", self.parametri),
            ("url", self.url),
            ("data", self.data),
        ]
    
    def string_url(self):
        """returneaza /aplicatie_magazin/pag1?a=1"""
        return self.url
    
    def pagina(self):
        """returneaza /pag1"""
        return self.pg
    
    def calculeaza_data(self, data=""):
        #locale.setlocale(locale.LC_ALL, 'ro_RO.UTF-8') Am adaugat asta la inceputul programului
        if data == "":
            return self.data.strftime("%A, %d %B %Y.") # Duminică, 18 Octombrie 2026.
        if data == "zi":
            return self.data.strftime("%d %B %Y.") # 18 Octombrie 2026.
        if data == "timp":
            return self.data.strftime("%H:%M:%S") # ora
        return self.data.strftime("%A, %d %B %Y.") # Duminică, 18 Octombrie 2026.


def trimite_email():
    send_mail(
        subject='Salutare!',
        message='Salut. Ce mai faci?',
        html_message='<h1>Salut</h1><p>Ce mai faci?</p>',
        from_email='electrocasnicedjango@gmail.com',
        recipient_list=['electrocasnicedjango@gmail.com', 'dimitriegh@gmail.com'],
        fail_silently=False,
    )

def index(request):
    #trimite_email()
    actualizeaza_accesari(request)
    a = request.proprietate_noua

    utiliz = User.objects.get(username='dimitrie')
    if utiliz.has_perm('aplicatie_magazin.view_categorie'):
        p1 = "Utilizatorul poate face un produs vizibil pentru clienti."
    else:
        p1 = ""
    if utiliz.has_perms(['aplicatie_magazin.view_categorie', 'aplicatie_magazin.can_add_group']):
        p2 = "Utilizatorul poate face un produs vizibil pentru clienti și poate adăuga un grup."
    else:
        p2 = ""

    return render(request, "aplicatie_magazin/principal.html",
        {
            "param": request.GET.getlist("param"),
            "p1": p1,
            "p2": p2
        }
    )

def pag1(request):
    actualizeaza_accesari(request)
    
    l = len("/aplicatie_magazin")
    p = request.path[l:]
    print(p)
    return render(request, "aplicatie_magazin/diverse/pag1.html", {"response": 2 + 3})


l=[]
def pag2(request):
    actualizeaza_accesari(request)
    global l
    a = request.GET.get("a",10)
    print(request.GET)
    l.append(a)
    return render(request, "aplicatie_magazin/diverse/pag2.html", {"response": l})

def info(request):
    actualizeaza_accesari(request)
    a = Accesare(request)

    descriere = "De la acest magazin online se pot cumpăra diverse electrocasnice (frigidere, mașini de spălat, televizoare, etc.). Site-ul pune la dispoziția utilizatorului diverse metode de căutare a categoriilor, precum și opțiuni de filtrare a rezultatelor. categoriile dorite se adaugă în coșul de cumpărături în vederea achiziționării."
    
    data = request.GET.get("data", "")
    return render(request, "aplicatie_magazin/diverse/info.html",
        {
            "descriere": descriere,
            "a_str": a.__str__(),
            "data_si_ora": a.calculeaza_data(data)
        }
    )

def log(request):
    actualizeaza_accesari(request)
    
    iduri = request.GET.getlist("iduri")
    dubluri = request.GET.get("dubluri", False)
    
    eroare = ""
    accesari_afisate = []
    aux = []
    for id in iduri:
        aux.extend(id.split(","))
    iduri = list(map(int, aux.copy()))
    
    if dubluri is False:
        aux = []
        for id in iduri:
            if id not in aux:
                aux.append(id)
        iduri = aux.copy()
    
    try:
        accesari_afisate = [accesari[i - 1] for i in iduri]
    except IndexError:
        eroare = "EROARE: parametrii sunt gresiti"

    if accesari_afisate == []:
        n = request.GET.get("ultimele", "")
        numar = None
        if n == "":
            numar = len(accesari)
        else:
            try:
                n = int(n)
            except ValueError:
                eroare = "EROARE: parametrul 'ultimele' are valoare gresita"
            else:
                if n > 0:
                    numar = n
                else:
                    eroare = f"nu se pot afisa {n} accesari"
        if numar is not None:
            accesari_afisate = accesari[:numar]
            if n != "" and n > len(accesari):
                eroare = f"Exista doar {len(accesari)} accesari fata de {n} accesari cerute"
    
    param_accesari = request.GET.getlist("accesari", "")
    nr_accesari = len(accesari) if "nr" in param_accesari else ""
    detalii = "detalii" in param_accesari

    table_param = []
    for x in request.GET.getlist("tabel", ""):
        table_param.extend(x.split(","))

    if len(table_param):
        if "tot" in table_param:
            table_param = ("id", "url", "pg", "data")
        else:
            table_param = [x for x in ("id", "url", "pg", "data") if x in table_param] # pastram ordinea

    nume_accesari = [acc.pagina() for acc in accesari]
    dictionar_accesari = {}
    for pagina in set(nume_accesari):
        dictionar_accesari.update({nume_accesari.count(pagina): pagina})

    return render(request, "aplicatie_magazin/diverse/log.html",
        {
            "accesari_afisate": accesari_afisate,
            "eroare": eroare,
            "nr_accesari": nr_accesari,
            "detalii": detalii,
            "table_param": table_param,
            "tabel": len(table_param) != 0,
            "nr parametri": len(request.GET),
            "nume parametri": ", ".join(key for key in request.GET.keys()),
            "pagina_accesata_cel_mai_putin": dictionar_accesari[min(dictionar_accesari.keys())],
            "pagina_accesata_cel_mai_mult": dictionar_accesari[max(dictionar_accesari.keys())]
        }
    )

def istoric(request):
    actualizeaza_accesari(request)
    return render(request, "aplicatie_magazin/istoric.html")

def despre(request):
    actualizeaza_accesari(request)
    return render(request, "aplicatie_magazin/despre.html")

def pagina_accesare(request, id):
    actualizeaza_accesari(request)
    try:
        acc = accesari[int(id) - 1]
        eroare = False
    except IndexError:
        eroare = True

    return render(request, "aplicatie_magazin/diverse/pagina_accesare.html",
        {
            "eroare": eroare,
            "id": id,
            "acc": acc
        }
    )


id_cereri_numere = 1
suma_numere = 0
def aduna_numere(request, nr):
    global id_cereri_numere, suma_numere

    i = len(nr) - 1
    while i >= 0 and "0" <= nr[i] <= "9":
        i -= 1
    id_cereri_numere += 1
    if i == len(nr) - 1:
        response = "eroare"
    else:
        suma_numere += int(nr[i+1:])
        response = f"numar cereri: {id_cereri_numere} suma numere: {suma_numere}"

    return render(request, "aplicatie_magazin/diverse/aduna_numere.html", {"response": response})

def afiseaza_liste(request):
    return render(request, "aplicatie_magazin/diverse/afiseaza_liste.html",
        {
            "lista": [(key, request.GET.getlist(key)) for key in request.GET.keys()]
        }
    )

nume = 0
def numara_nume(request):
    global nume
    nume += 1
    return render(request, "aplicatie_magazin/diverse/numara_nume.html", {"response": nume})

def cauta_subsir(request, s):
    return render(request, "aplicatie_magazin/diverse/cauta_subsir.html", {"response": len(s)})

def afisare_categorii(request):

    nrPagina = request.GET.get("pagina", 1)

    categorii = Categorie.objects.all()
    paginator = Paginator(categorii, 3) # 10
    mesajEroare = None

    try:
        obPagina = paginator.page(nrPagina)
    except EmptyPage:
        obPagina = None
        mesajEroare = "Nu mai sunt categorii"
    except PageNotAnInteger:
        obPagina = None
        mesajEroare = "PageNotAnInteger"

    return render(request, 'aplicatie_magazin/categorii.html',
        {
            "pagina": obPagina,
            "eroare": mesajEroare,
        }
    )

def operatii(request):
    d = {
        "lista": [
            {
                "a":10,
                "b":20,
                "operatie":"suma"
            },
            {
                "a":40,
                "b":20,
                "operatie":"diferenta"
            },
            {
                "a":25,
                "b":30,
                "operatie":"suma"
            },
            {
                "a":40,
                "b":30,
                "operatie":"diferenta"
            },
            {
                "a":100,
                "b":50,
                "operatie":"diferenta"
            }
        ]
    }

    return render(request, 'aplicatie_magazin/operatii.html',
        {
            "d": d,
        }
    )

def taguri(request, p):
    sortare = request.GET.get('sort', None)
    coloana = request.GET.get('col', 'pret')
    taguri_active = request.GET.getlist('tag')

    total_produse = p.count()

    if sortare == 'a':
        p = p.order_by(coloana)
        messages.debug(request, f"Sortare realizată ascendent după coloana {coloana}")
        logger.debug(f"Sortare realizată ascendent după coloana {coloana}")
    elif sortare == 'd':
        p = p.order_by(f'-{coloana}')
        messages.debug(request, f"Sortare realizată descendent după coloana {coloana}")
        logger.debug(f"Sortare realizată descendent după coloana {coloana}")


    toate_tagurile = set()
    for obj in p:
        toate_tagurile.update(obj.taguri)

    params = request.GET.copy()
    params.pop("pagina", None)

    taguri_active_url = []
    for tag in taguri_active:
        pr = params.copy()
        pr.setlist("tag", [t for t in taguri_active if t != tag])
        qs = pr.urlencode()
        taguri_active_url.append({
            "text": tag,
            "url": f"?{qs}" if qs else request.path,
        })

    toate_tagurile_url = []
    for tag in toate_tagurile:
        pr = params.copy()
        updated_tags = taguri_active if tag in taguri_active else taguri_active + [tag]
        pr.setlist("tag", updated_tags)
        toate_tagurile_url.append({
            "text": tag,
            "url": f"?{pr.urlencode()}",
        })

    if taguri_active:
        p = p.filter(taguri__contains=taguri_active)
        if p.count() == 0:
            messages.warning(request, "WARNING: nu există produse care îndeplinesc condițiile")
            logger.warning("nu există produse care îndeplinesc condițiile")


    # paginare
    nrPagina = request.GET.get("pagina", 1)
    try:
        per_pag = int(settings.PROD_PER_PAG)
        if per_pag <= 0:
            raise ValueError("PROD_PER_PAG nu poate fi negativ!")
    except (AttributeError, TypeError, ValueError):
        logger.critical("settings.PROD_PER_PAG este invalid sau inexistent")
        per_pag = 5

    paginator = Paginator(p, per_pag)

    mesajEroare = None

    prev_url = None
    next_url = None
    k = None
    k_plus_n = None

    try:
        obPagina = paginator.page(nrPagina)
        messages.info(request, f"INFO: te afli la pagina {nrPagina} ")
        logger.info(f"INFO: te afli la pagina {nrPagina} ")
        if sortare in ("a", "d") or taguri_active:
            messages.success(request, "Filtrarea și/sau sortarea produselor a fost aplicată cu succes.")
    except EmptyPage:
        obPagina = None
        mesajEroare = "Nu mai sunt produse"
        messages.error(request, mesajEroare)
        logger.error(mesajEroare)
    except PageNotAnInteger:
        obPagina = None
        mesajEroare = "PageNotAnInteger"
        messages.error(request, mesajEroare)
        logger.error(mesajEroare)

    if obPagina is not None:
            parametri = request.GET.copy()
            if obPagina.has_previous():
                prev_params = parametri.copy()
                prev_params["pagina"] = obPagina.previous_page_number()
                prev_url = f"?{prev_params.urlencode()}"
    
            if obPagina.has_next():
                next_params = parametri.copy()
                next_params["pagina"] = obPagina.next_page_number()
                next_url = f"?{next_params.urlencode()}"
    
            k = (obPagina.number - 1) * settings.PROD_PER_PAG + 1
            k_plus_n = min(obPagina.number * settings.PROD_PER_PAG, total_produse)

    return {
        'STOC_MIN': settings.STOC_MIN,
        'toate_tagurile': toate_tagurile_url,
        'taguri_active': taguri_active_url,

        'pagina': obPagina,
        'eroare': mesajEroare,
        'prev_url': prev_url,
        'next_url': next_url,

        'k': k,
        'k_plus_n': k_plus_n,
        'total_produse': total_produse,
    }

def produse(request):

    p = Produs.objects.select_related('brand').prefetch_related('categorii')
    date_comune = taguri(request, p)

    return render(
        request, 'aplicatie_magazin/produse.html',
        date_comune
    )

def categorii(request, nume):

    try:
        categorie = Categorie.objects.get(nume__iexact=nume)
    except Categorie.DoesNotExist:
        logger.critical("Categorie inexistentă")
        raise Http404("Categoria nu există")
    
    p = Produs.objects.filter(categorii__nume__iexact=nume)

    date_comune = taguri(request, p)

    return render(
        request, 'aplicatie_magazin/produse.html',
        date_comune | {
            'cat': categorie,
        }
    )

def pagina_produs(request, pk):
    try:
        p = Produs.objects.get(id=pk)
        categorii = p.categorii.all()
        IDS = list(
            Produs.objects.filter(categorii__in=categorii)
            .exclude(id=p.id)
            .values_list("pk", flat=True)
            .distinct()
        )

        try:
            k = int(settings.K)
            if k < 0:
                raise ValueError("K nu poate fi negativ!")
        except (AttributeError, TypeError, ValueError):
            logger.critical("settings.K este invalid sau inexistent")
            k = 0

        sampled_ids = random.sample(IDS, k=min(k, len(IDS)))

        if len(IDS) < settings.K:
            messages.warning(request, f"WARNING: există mai puțin de {settings.K} produse din aceeași categorie")
            logger.warning(f"există mai puțin de {settings.K} produse din aceeași categorie")


        produse_aceeasi_categorie = Produs.objects.filter(pk__in=sampled_ids)

        messages.info(request, f"INFO Te afli pe pagina produsului cu id-ul {pk}")
        logger.info(f"INFO Te afli pe pagina produsului cu id-ul {pk}")

        messages.debug(request, f"DEBUG Există {len(produse_aceeasi_categorie)} (de) produs(e) din aceeași categorie.")
        messages.success(request, f"SUCCES Pagina produsului cu id-ul {pk} a fost accesată cu succes! :D ")

    except Produs.DoesNotExist:
        messages.error(request, "Produs inexistent")
        logger.error('Produs inexistent.')
        return render(request, 'aplicatie_magazin/produs_inexistent.html', {'id': pk})

    return render(
        request, 'aplicatie_magazin/pagina_produs.html',
        {
            'produs': p,
            'categorii': categorii,
            'produse_aceeasi_categorie': produse_aceeasi_categorie,
        }
    )

def contact(request):
    return render(request, 'aplicatie_magazin/in_lucru.html')

def cos_virtual(request):
    return render(request, 'aplicatie_magazin/in_lucru.html')

def afisare(request):
    # Exemplu de mesaje
    messages.debug(request, "Acesta este un mesaj de depanare. :( ")
    messages.info(request, "Acesta este un mesaj informativ. :) ")
    messages.success(request, "Actiunea a avut succes! :D ")
    messages.warning(request, "Acesta este un avertisment. :| ")
    messages.error(request, "A aparut o eroare! >:((  ")
   
    return render(request, 'aplicatie_magazin/un_template.html')

def redirectionare(request):
    messages.success(request, "Ai fost redirectionat!")
    return redirect('index') #home

nr_403 = {}
def interzis(request):
    global nr_403
    if request.user.is_authenticated:
        key = request.user.username #.get_username()
    else:
        key = "anonim"

    nr_403[key] = nr_403.get(key, 0) + 1

    return render(
        request, 'aplicatie_magazin/403.html',
        {
            'user': request.user,
            'titlu': 'EROARE 403: titlu [TEST]',
            'mesaj_personalizat': 'mesaj_personalizat [TEST]',
            'nr_403': nr_403[key],
            'N_MAX_403': settings.N_MAX_403,
        }
    )

def creare_produs(request):
    if request.method == 'POST':
        form = ProdusForm(request.POST, request.FILES)
        if form.is_valid():
            produs = form.save(commit=False)
            pret_cumparare = form.cleaned_data['pret_cumparare']
            procentaj_adaugat = form.cleaned_data['procentaj_adaugat']
            produs.pret = pret_cumparare + pret_cumparare * (procentaj_adaugat / 100)
            produs.save()
            return redirect('produse')  
    else:
        form = ProdusForm()
    return render(request, 'aplicatie_magazin/creare_produs.html', {'form': form})
