import schedule
import time
import django
import os

# se incarca setarile proiectului
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'proiect_django.settings')
django.setup()


def task1():
    print(f"Bună ziua!")
