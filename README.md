# Setup

## Django
1. Copy `DHT/` over your app (keep your own serializers.py / apps.py / __init__.py).
2. Add the lines from `settings_additions.py` to settings.py.
3. `python manage.py makemigrations DHT && python manage.py migrate`
4. `python manage.py createsuperuser`  (superusers = admin role)
5. Log in, open the "Comptes" tab and create the 3 agent accounts.

## Capacitor (app loads your Django site)
    cd capacitor
    npm init -y
    npm i @capacitor/core @capacitor/cli @capacitor/android @capacitor/ios
    # edit server.url in capacitor.config.json
    npx cap add android      # and/or: npx cap add ios
    npx cap sync
    npx cap open android

Dev on an Android emulator: use "url": "http://10.0.2.2:8000" and "cleartext": true.
