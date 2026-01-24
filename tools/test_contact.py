import os, django, re, sys

# Ensure project path
proj_root = r"m:\django\lab\myenv\hotel_system"
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotel_system.settings')
django.setup()

from django.test import Client

c = Client()
# GET the contact page to obtain CSRF token
resp = c.get('/contact/')
print('GET /contact/ ->', resp.status_code)

content = resp.content.decode(errors='ignore')
match = re.search(r'name=["\']csrfmiddlewaretoken["\'] value=["\']([^"\']+)["\']', content)
if not match:
    print('No CSRF token found in form HTML; cannot POST via client without token.')
    sys.exit(2)

token = match.group(1)
print('Found csrf token:', token[:6] + '...')

post_data = {
    'name': 'Test User',
    'email': 'test@example.com',
    'subject': 'Test from script',
    'message': 'Hello from automated test',
    'csrfmiddlewaretoken': token,
}

post = c.post('/contact/', post_data, follow=True)
print('POST /contact/ ->', post.status_code)
print('Final URL (after redirects):', getattr(post, 'request', {}).get('PATH_INFO', 'N/A'))

# Show brief snippet of returned page to help debug
print('\nResponse snippet:')
print(post.content.decode(errors='ignore')[:800])

# Exit with code 0 on 200/302, else non-zero
if post.status_code in (200, 302):
    sys.exit(0)
else:
    sys.exit(3)
