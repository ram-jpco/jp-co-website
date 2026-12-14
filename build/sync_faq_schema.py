"""Make each page's FAQPage JSON-LD match the FAQ questions visible on the page."""
import json, re, sys, pathlib, html as H

def strip(s):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s))).strip()

def visible_faq(doc):
    items = []
    for m in re.finditer(r'<div class="faq-item"><h3>(.*?)</h3>(.*?)</div>', doc, re.S):
        ans = " ".join(strip(p) for p in re.findall(r'<p>(.*?)</p>', m.group(2), re.S))
        items.append((strip(m.group(1)), ans))
    sec = re.search(r'<section class="legal-section[^"]*" id="common-questions".*?</section>', doc, re.S)
    if sec:
        for q, a in re.findall(r'<h3>(.*?)</h3>((?:<p>.*?</p>)+)', sec.group(0), re.S):
            items.append((strip(q), " ".join(strip(p) for p in re.findall(r'<p>(.*?)</p>', a, re.S))))
    return items

root = pathlib.Path(sys.argv[1])
for f in sorted(root.rglob('*.html')):
    doc = f.read_text()
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', doc, re.S)
    if not m: continue
    data = json.loads(m.group(2))
    graph = data.get('@graph', [])
    faq = visible_faq(doc)
    node = next((n for n in graph if n.get('@type') == 'FAQPage'), None)
    if not faq:
        if node: print('WARN schema FAQ but none visible:', f)
        continue
    page_url = next((n['url'] for n in graph if n.get('@type') == 'WebPage'), None)
    entity = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]
    if node is None:
        node = {"@type": "FAQPage", "@id": f"{page_url}#faq"}
        graph.append(node)
    if node.get('mainEntity') == entity: continue
    node['mainEntity'] = entity
    new = m.group(1) + json.dumps(data, ensure_ascii=False) + m.group(3)
    f.write_text(doc[:m.start()] + new + doc[m.end():])
    print('synced', f.relative_to(root), len(entity), 'questions')
