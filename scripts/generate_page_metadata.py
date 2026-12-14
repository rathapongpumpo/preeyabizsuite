"""Build crawler-readable metadata for PHP and Vercel's static demo routes."""
import html
import json
import re
from datetime import date
from pathlib import Path
from generate_agent_resources import JOB_MIN, PRICE_INTRO, INFO_PAGES, CONFIG as AGENT_CONFIG, head as agent_head, footer as info_footer, generate as generate_agent_resources

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT/'src/SiteConfig.json').read_text(encoding='utf-8'))
BASE = SITE['origin']

def tags(path, meta):
    e = lambda value: html.escape(value, quote=True)
    meta = dict(meta, title=meta['title'].replace('{brand}', SITE['brand']))
    image = BASE + SITE['shareImage']
    rows = [f'<title>{e(meta["title"])}</title>',
            f'<meta name="description" content="{e(meta["description"])}">',
            f'<meta name="robots" content="{"index, follow" if meta["index"] else "noindex, follow"}">',
            f'<link rel="canonical" href="{BASE}{path}">']
    og = {'type':'website','url':BASE+path,'title':meta['title'],'description':meta['description'],
          'image':image,'image:width':'1200','image:height':'630','image:alt':SITE['brand']+' '+SITE['descriptor'],
          'site_name':SITE['brand'],'locale':'th_TH'}
    rows += [f'<meta property="og:{key}" content="{e(value)}">' for key,value in og.items()]
    twitter = {'card':'summary_large_image','title':meta['title'],'description':meta['description'],
               'image':image,'image:alt':og['image:alt']}
    rows += [f'<meta name="twitter:{key}" content="{e(value)}">' for key,value in twitter.items()]
    extra = agent_head(path, meta['title'])
    return '\n'.join(rows) + ('\n' + extra if extra else '')

def generate():
    estimate = json.loads((ROOT/'src/EstimateConfig.json').read_text(encoding='utf-8'))
    (ROOT/'public/assets/estimate-config.js').write_text('// Generated from src/EstimateConfig.json\nwindow.ESTIMATE_CONFIG = Object.freeze('+json.dumps(estimate, ensure_ascii=False)+');\n',encoding='utf-8')
    # One vector source keeps the favicon, header and hero monogram consistent.
    mark = (ROOT/'src/BrandMark.svg').read_text(encoding='utf-8')
    paths = re.search(r'<svg[^>]*>(.*?)</svg>',mark,re.S)[1].strip()
    favicon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#3155f5"/><g transform="translate(10.88 7.36) scale(.88)" fill="#fff">'+paths+'</g></svg>\n'
    for name in ['assets/portfolio/favicon.svg','assets/icon.svg','favicon.svg']:
        (ROOT/'public'/name).write_text(favicon,encoding='utf-8')
    # This is generated public data only: never put credentials in SiteConfig.
    (ROOT/'public/assets/site-config.js').write_text('// Generated from src/SiteConfig.json\nwindow.SITE_CONFIG = Object.freeze('+json.dumps(SITE, ensure_ascii=False)+');\n',encoding='utf-8')
    pages = json.loads((ROOT/'src/PageMetadata.json').read_text(encoding='utf-8'))
    pages['/']['description']=PRICE_INTRO+' · '+pages['/']['description']
    pages.update({path:{'title':title+' | {brand}','description':description,'index':True} for path,(title,description) in INFO_PAGES.items()})
    home = ROOT/'public/index.html'
    text = home.read_text(encoding='utf-8')
    # Keep the static featured cards and the interactive estimator on the same rates.
    def featured(match):
        job = estimate['smallJobs'][match[1]]
        card = match[0] if 'data-card-title' in match[0] else re.sub(r'<h3>.*?</h3>', lambda _: '<h3>'+html.escape(job['name'])+'</h3>', match[0])
        card = re.sub(r'<p>.*?</p>', lambda _: '<p>'+html.escape(job['scope'])+'</p>', card)
        rate = f"<strong>{job['price']:,}</strong> บาท <span>{job['days']} วันทำการ</span>"
        card = re.sub(r'<strong>.*?</span>', lambda _: rate, card)
        message = html.escape(job['message']).replace('\n','&#10;')
        return re.sub(r'data-message="[^"]*"', lambda _: 'data-message="'+message+'"', card)
    text = re.sub(r'<article class="quick-card" data-job="(.*?)">.*?</article>',featured,text,flags=re.S)
    text = re.sub(r'(data-job-min>)[0-9,]+',lambda m:m[1]+f'{JOB_MIN:,}',text)
    text = re.sub(r'(งานแก้บั๊กเริ่มต้น <strong>)[0-9,]+',lambda m:m[1]+f"{estimate['smallJobs']['bug']['price']:,}",text)
    text = re.sub(r'<symbol id="b-mark".*?</symbol>',lambda _:'<symbol id="b-mark" viewBox="0 0 48 56">'+paths+'</symbol>',text,flags=re.S)
    text = re.sub(r'(data-site-brand>)[^<]*',lambda m:m[1]+html.escape(SITE['brand']),text)
    text = re.sub(r'(data-site-descriptor>)[^<]*',lambda m:m[1]+html.escape(SITE['descriptor']),text)
    text = re.sub(r'(data-site-email>)[^<]*',lambda m:m[1]+html.escape(SITE['email']),text)
    text = re.sub(r'(data-site-mailto[^>]*href=")[^"]*',lambda m:m[1]+'mailto:'+html.escape(SITE['email'],quote=True),text)
    text = re.sub(r'(class="brand"[^>]*aria-label=")[^"]*',lambda m:m[1]+html.escape(SITE['brand'])+' หน้าแรก',text)
    block = '<!-- PAGE METADATA -->\n' + tags('/',pages['/']) + '\n<!-- /PAGE METADATA -->'
    if '<!-- PAGE METADATA -->' in text:
        text = re.sub(r'<!-- PAGE METADATA -->.*?<!-- /PAGE METADATA -->',lambda _:block,text,flags=re.S)
    else:
        text = re.sub(r'\s*<meta name="description"[^>]+>', '',text,count=1)
        text = re.sub(r'<title>.*?</title>',lambda _:block,text,count=1,flags=re.S)
    def information_links(match):
        value=re.sub(r'<!-- INFORMATION LINKS -->.*?<!-- /INFORMATION LINKS -->','',match[0],flags=re.S)
        return value.replace('</footer>','<!-- INFORMATION LINKS -->'+info_footer()+'<!-- /INFORMATION LINKS --></footer>')
    text=re.sub(r'<footer class="page-footer">.*?</footer>',information_links,text,flags=re.S)
    home.write_text(text,encoding='utf-8')
    template = ROOT/'public/demo.html'
    text = template.read_text(encoding='utf-8')
    def registry_config(match):
        registry = json.loads(match[1])
        registry['/']['title'] = SITE['brand'] + ' | ' + SITE['descriptor']
        registry['/']['short'] = SITE['brand']
        return 'window.DEMO_PROJECTS = ' + json.dumps(registry, ensure_ascii=False, indent=2) + ';'
    text = re.sub(r'window\.DEMO_PROJECTS = (\{.*?\});', registry_config, text, count=1, flags=re.S)
    # Replace legacy SEO and the unverified Person entity in the old bootstrap.
    text = re.sub(r'\s*<script type="application/ld\+json">.*?</script>','',text,flags=re.S)
    if '<!-- PAGE METADATA -->' not in text:
        a=text.index('    <!-- Primary SEO Meta Tags -->');b=text.index('    <!-- Favicons -->',a)
        text=text[:a]+'<!-- PAGE METADATA -->\n<!-- /PAGE METADATA -->\n<meta name="theme-color" content="#f7f8fa">\n'+text[b:]
    fallback = {'title':'ตัวอย่างระบบ | {brand}','description':'ตัวอย่างระบบธุรกิจ ข้อมูลจำลองเก็บในเบราว์เซอร์','index':False}
    text = re.sub(r'<!-- PAGE METADATA -->.*?<!-- /PAGE METADATA -->',lambda _:'<!-- PAGE METADATA -->\n'+tags('/demo.html',fallback)+'\n<!-- /PAGE METADATA -->',text,flags=re.S)
    template.write_text(text,encoding='utf-8')
    out = ROOT/'public/route-pages';out.mkdir(exist_ok=True)
    rules=generate_agent_resources(tags)
    for path,meta in pages.items():
        if path=='/' or path in INFO_PAGES:continue
        filename = path.strip('/').replace('/','--')+'.html'
        page=re.sub(r'<!-- PAGE METADATA -->.*?<!-- /PAGE METADATA -->',lambda _:'<!-- PAGE METADATA -->\n'+tags(path,meta)+'\n<!-- /PAGE METADATA -->',text,flags=re.S)
        (out/filename).write_text(page,encoding='utf-8')
        rules += [{'source':path,'destination':'/route-pages/'+filename}]
    configpath=ROOT/'vercel.json';config=json.loads(configpath.read_text(encoding='utf-8'))
    remaining=[r for r in config['rewrites'] if not r['destination'].startswith(('/route-pages/','/info-pages/'))]
    insertion=next(i for i,r in enumerate(remaining) if r['source']=='/(.*)')
    config['rewrites']=remaining[:insertion]+rules+remaining[insertion:]
    configpath.write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    urls='\n'.join(f'  <url><loc>{BASE}{path}</loc><lastmod>{date.today().isoformat()}</lastmod></url>' for path,meta in pages.items() if meta['index'])
    (ROOT/'public/sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'\n</urlset>\n',encoding='utf-8')
    (ROOT/'public/robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /admin\nContent-Signal: '+AGENT_CONFIG['contentSignal']+'\n\nSitemap: '+BASE+'/sitemap.xml\n',encoding='utf-8')

if __name__=='__main__':generate()
