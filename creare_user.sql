CREATE USER dimitrie WITH ENCRYPTED PASSWORD 'dimitrie';
GRANT ALL ON DATABASE django_electrocasnice TO dimitrie;
ALTER ROLE dimitrie SET search_path = django, public;
GRANT ALL ON SCHEMA django to dimitrie;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA django TO dimitrie;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA django TO dimitrie;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA django TO dimitrie;

-- pytho3 manage.py createsuperuser
