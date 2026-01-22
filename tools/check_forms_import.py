import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','hotel_system.settings')
import django
django.setup()
import importlib
fm = importlib.import_module('Hotel.forms')
print('module loaded, attrs:', [a for a in dir(fm) if not a.startswith('_')])
print('ContactForm in module?', hasattr(fm, 'ContactForm'))
