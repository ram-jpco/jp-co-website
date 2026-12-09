"""Rebuild homepage JSON-LD (FAQPage, services ItemList, Organization extras) from home.md."""
import re, json
SITE = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','site','index.html')
SRC = __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'content','home.md')
O = 'https://www.jpandcotech.com'
md = open(SRC).read()
qs = []
strip = lambda t: re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', t.strip())
faq = None and {"@type": "FAQPage", "@id": O + "/#faq", "mainEntity": [{"@type": "Question", "name": q.strip(), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qs]}
svc = [("AI Agents & Workflow Automation", "ai-workflow-automation"), ("Product Design & UX", "product-design-ux"),
       ("Integration & Software Engineering", "saas-software-engineering"), ("Product & AI Strategy", "product-strategy")]
items = {"@type": "ItemList", "@id": O + "/#services", "name": "Services offered by JP & Co. Technologies",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "url": f"{O}/services/{s}/"} for i, (n, s) in enumerate(svc)]}
h = open(SITE).read()
def rep(m):
    d = json.loads(m.group(1)); g = d.get('@graph', [d])
    g[:] = [n for n in g if n.get('@type') not in ('FAQPage',) and n.get('@id') != O + '/#services']
    for n in g:
        if n.get('@type') == 'Organization' and n.get('@id', '').endswith('#organization'):
            n['areaServed'] = ["India", "United States", "Canada", "United Kingdom", "European Union", "United Arab Emirates", "Saudi Arabia"]
            n['email'] = 'info@jpandcotech.com'
            n['contactPoint'] = {"@type": "ContactPoint", "contactType": "sales", "email": "info@jpandcotech.com", "availableLanguage": ["English"]}
        if n.get('@type') == 'WebPage' and n.get('@id') == O + '/#webpage':
            n['mainEntity'] = {"@id": O + "/#organization"}
            n['hasPart'] = [{"@id": O + "/#services"}]
    g += [items]
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', rep, h, count=1, flags=re.S)
open(SITE, 'w').write(h)
print('home schema: services list, no FAQ')
