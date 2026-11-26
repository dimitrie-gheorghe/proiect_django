from django.conf import settings

def procesare(request):
    return {
        "date_firma": settings.DATE_FIRMA
    }
