#!/usr/bin/env python3
"""Build the complete, dependency-free static Chinese career guide website.

Usage: python3 scripts/build_site.py [--base-url URL] [--repo-url VERIFIED_URL]
Markdown sources remain authoritative. No external assets or network calls.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
VERSION = '2026-11-13'
TITLE = '中国留学生求职全局保姆级攻略'
E = html.escape


def slug(text):
    return re.sub(r'[^\w\u3400-\u9fff-]+', '-', text.lower()).strip('-') or 'section'


def title_of(text, fallback):
    m = re.search(r'^#\s+(.+)$', text, re.M)
    return m.group(1).strip() if m else fallback


def plain(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    return re.sub(r'[#*`_>\[\]]', '', text).strip()


def safe_url(url):
    url = html.unescape(url).strip()
    return url if not re.match(r'(?i)\s*(javascript|data|vbscript):', url) else '#'


def inline(text, resolve=lambda u: u):
    tokens = []
    def hold(s):
        tokens.append(s)
        return '\x00%d\x00' % (len(tokens)-1)
    text = re.sub(r'`([^`]+)`', lambda m: hold('<code>'+E(m.group(1))+'</code>'), text)
    text = re.sub(r'\[([^\]]+)\]\(([^\s)]+)(?:\s+"[^"]*")?\)', lambda m: hold('<a href="'+E(safe_url(resolve(m.group(2))),quote=True)+'">'+E(m.group(1))+'</a>'), text)
    text = re.sub(r'https?://[^\s<>\x00]+', lambda m: hold('<a href="'+E(m.group(0).rstrip('。，；、）)'),quote=True)+'">'+E(m.group(0).rstrip('。，；、）)'))+'</a>'+E(m.group(0)[len(m.group(0).rstrip('。，；、）)')):])), text)
    text = E(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', text)
    for i,t in enumerate(tokens): text = text.replace('\x00%d\x00'%i,t)
    return text


def markdown(text, resolve=lambda u:u, skip_title=True):
    lines=text.replace('\r\n','\n').split('\n');out=[];headings=[];used={};i=0
    def cells(line): return [x.strip() for x in line.strip().strip('|').split('|')]
    def heading_id(t):
        s=slug(plain(t));used[s]=used.get(s,0)+1
        return s if used[s]==1 else f'{s}-{used[s]}'
    while i<len(lines):
        line=lines[i]
        if not line.strip(): i+=1;continue
        if line.startswith('```'):
            lang=line[3:].strip();body=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):body.append(lines[i]);i+=1
            out.append('<pre><code'+(' class="language-'+E(lang,quote=True)+'"' if lang else '')+'>'+E('\n'.join(body))+'</code></pre>');i+=1;continue
        h=re.match(r'^(#{1,6})\s+(.+)$',line)
        if h:
            level=len(h.group(1));t=h.group(2).strip();hid=heading_id(t)
            if not (skip_title and level==1):
                out.append(f'<h{level} id="{E(hid,quote=True)}">{inline(t,resolve)}</h{level}>')
                if level in (2,3):headings.append((level,t,hid))
            i+=1;continue
        if i+1<len(lines) and '|' in line and re.match(r'^\s*\|?\s*:?-{3,}',lines[i+1]):
            header=cells(line);rows=[];i+=2
            while i<len(lines) and '|' in lines[i] and lines[i].strip():rows.append(cells(lines[i]));i+=1
            body='<table><thead><tr>'+''.join('<th scope="col">'+inline(x,resolve)+'</th>' for x in header)+'</tr></thead><tbody>'
            for row in rows:
                row=(row+['']*len(header))[:len(header)];body+='<tr>'+''.join('<td>'+inline(x,resolve)+'</td>' for x in row)+'</tr>'
            out.append('<div class="table-scroll" role="region" aria-label="可横向滚动的表格" tabindex="0">'+body+'</tbody></table></div>');continue
        if re.match(r'^\s*([-*_])(?:\s*\1){2,}\s*$',line):out.append('<hr>');i+=1;continue
        if re.match(r'^\s*>',line):
            quote=[]
            while i<len(lines) and re.match(r'^\s*>',lines[i]):quote.append(re.sub(r'^\s*>\s?','',lines[i]));i+=1
            rendered,_=markdown('\n'.join(quote),resolve,False);out.append('<blockquote>'+rendered+'</blockquote>');continue
        lm=re.match(r'^\s*(?:([-+*])|(\d+)[.)])\s+(.+)$',line)
        if lm:
            ordered=bool(lm.group(2));tag='ol' if ordered else 'ul';items=[]
            while i<len(lines):
                m=re.match(r'^\s*(?:([-+*])|(\d+)[.)])\s+(.+)$',lines[i])
                if not m or bool(m.group(2))!=ordered:break
                item=m.group(3);i+=1
                while i<len(lines) and lines[i].startswith('  ') and lines[i].strip() and not re.match(r'^\s*(?:[-+*]|\d+[.)])\s+',lines[i]):item+=' '+lines[i].strip();i+=1
                check=re.match(r'^\[([ xX])\]\s*(.*)',item)
                if check:items.append('<li class="check-item">'+('☑ ' if check.group(1).strip() else '☐ ')+inline(check.group(2),resolve)+'</li>')
                else:items.append('<li>'+inline(item,resolve)+'</li>')
            out.append('<'+tag+'>'+''.join(items)+'</'+tag+'>');continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip():
            if re.match(r'^(#{1,6}\s|```|\s*>|\s*(?:[-+*]|\d+[.)])\s+)',lines[i]):break
            if i+1<len(lines) and '|' in lines[i] and re.match(r'^\s*\|?\s*:?-{3,}',lines[i+1]):break
            para.append(lines[i]);i+=1
        out.append('<p>'+'<br>'.join(inline(x.strip(),resolve) for x in para)+'</p>')
    return '\n'.join(out),headings


def read_json_lists(pattern):
    result=[]
    for file in sorted((ROOT/'data').glob(pattern)):
        try:
            data=json.loads(file.read_text('utf-8'))
            if isinstance(data,list):result.extend(data)
            elif isinstance(data,dict):result.extend(data.get('sources',data.get('regions',[])))
        except (ValueError,OSError):pass
    return result


def build(base_url='',repo_url=''):
    OUT.mkdir(exist_ok=True);(OUT/'assets').mkdir(exist_ok=True)
    # Root llms.txt is the authoritative curated machine-readable index.
    # Always publish it from source, including when dist starts empty.
    shutil.copyfile(ROOT/'llms.txt', OUT/'llms.txt')
    for asset in ['for-agents.html', 'for-agents.md', 'task.json', 'example-note.css']:
        shutil.copyfile(ROOT/asset,OUT/asset)
    shutil.copyfile(ROOT/'website/style.css',OUT/'assets/style.css');shutil.copyfile(ROOT/'website/app.js',OUT/'assets/app.js')
    for asset in ('field.css','field.js'):
        shutil.copyfile(ROOT/'website'/asset,OUT/'assets'/asset)
    social_src = ROOT / 'assets' / 'social-preview.png'
    if social_src.is_file():
        shutil.copyfile(social_src, OUT / 'assets' / 'social-preview.png')
    shutil.copytree(ROOT/'templates',OUT/'templates',dirs_exist_ok=True)
    if (ROOT/'downloads').exists():shutil.copytree(ROOT/'downloads',OUT/'downloads',dirs_exist_ok=True)
    pages=[]
    for kind,folder,prefix in [('core',ROOT/'content/core','guide'),('region',ROOT/'content/regions','region'),('template',ROOT/'templates','template')]:
        for file in sorted(folder.glob('*.md')):
            text=file.read_text('utf-8');pages.append({'kind':kind,'file':file,'text':text,'title':title_of(text,file.stem),'url':prefix+'-'+file.stem.lower()+'.html'})
    pathmap={p['file'].resolve():p['url'] for p in pages};core=[p for p in pages if p['kind']=='core'];regions=[p for p in pages if p['kind']=='region'];templatepages=[p for p in pages if p['kind']=='template']
    allcov=read_json_lists('coverage-*.json');cov_by_id={c.get('id'):c for c in allcov}
    for c in allcov:
        if not c.get('file'):continue
        candidate=(ROOT/'content/regions'/c['file']).resolve()
        if candidate in pathmap and not any(p['file'].resolve()==candidate for p in regions):
            source_page=next(p for p in pages if p['file'].resolve()==candidate)
            regions.append({**source_page,'id':c.get('id',candidate.stem),'title':c.get('name',source_page['title'])})
    fallback_groups={'us':'北美','ca':'北美','uk':'欧洲','ie':'欧洲','de':'欧洲','fr':'欧洲','nl':'欧洲','se':'欧洲','fi':'欧洲','ch':'欧洲','au':'大洋洲','nz':'大洋洲','cn':'回国','china':'回国','return-china':'回国'}
    for p in regions:
        id=p.get('id',p['file'].stem);c=cov_by_id.get(id,{})
        # Honour the actual file field if the coverage id and file basename differ.
        if not c:c=next((x for x in allcov if Path(x.get('file') or '').stem==id),{})
        m=re.search(r'状态[：:]\s*([^。\n]+)',p['text']);status=c.get('status',m.group(1).strip() if m else '正文标注为准')
        p.update(id=id,group=c.get('group',fallback_groups.get(id,'亚洲')),status=status,verified=c.get('verified',[]),gaps=c.get('gaps',[]),has_article=True)
    region_article_count=len(regions)
    known_ids={p['id'] for p in regions}
    for c in allcov:
        if not c.get('id') or c['id'] in known_ids:continue
        # A gap entry has no invented country page or transferred policy rules.
        regions.append({'id':c['id'],'title':c.get('name',c['id']),'group':c.get('group','待分类'),'status':c.get('status','待补充'),'verified':c.get('verified',[]),'gaps':c.get('gaps',[]),'has_article':False,'url':'coverage.html#'+slug(c['id'])})
        known_ids.add(c['id'])
    pending_navigation_count=len(regions)-region_article_count
    sources=read_json_lists('sources-*.json');seen=set();sources=[s for s in sources if s.get('id') and not (s['id'] in seen or seen.add(s['id']))]
    verified=sum('已核验' in p['status'] for p in regions)
    def resolve_for(page):
        def resolve(url):
            if re.match(r'^(?:https?:|mailto:|tel:|#)',url):return url
            u,sep,fragment=url.partition('#');target=(page['file'].parent/u).resolve()
            if target in pathmap:return pathmap[target]+('#'+fragment if sep else '')
            try:return str(target.relative_to(ROOT)).replace('\\','/')+('#'+fragment if sep else '')
            except ValueError:return url
        return resolve
    def dl(filename,label,cls='button'):
        return f'<a class="{cls}" href="downloads/{E(filename,quote=True)}" download>{E(label)} <span aria-hidden="true">↓</span></a>' if (OUT/'downloads'/filename).exists() else '<span class="pending-download">文件正在制作，完成后开放下载</span>'
    def header():
        return '<a class="skip" href="#main">跳转到正文</a><header class="topbar"><div class="topbar-inner"><a class="brand" href="index.html"><span class="brandmark" aria-hidden="true">A</span><span><strong>AI酋长Andy</strong><small>GLOBAL CAREER FIELD GUIDE</small></span></a><button class="menu" data-menu aria-expanded="false" aria-controls="main-nav">导航</button><nav class="nav" id="main-nav" aria-label="主导航"><a href="index.html#start">从这里开始</a><a href="contents.html">完整攻略</a><a href="index.html#regions">地区导航</a><a href="downloads.html">免费资源</a><a href="sources.html">来源与核验</a></nav></div></header>'
    def footer():
        repo=f'<a href="{E(repo_url,quote=True)}">GitHub 开源仓库</a>' if repo_url else '<span>GitHub 发布状态见交付说明</span>'
        return '<footer class="footer"><div>© 2026 AI酋长Andy · '+VERSION+'</div><div class="footer-links"><a href="coverage.html">覆盖范围与缺口</a><a href="downloads.html">源文件与模板</a>'+repo+'<a href="https://metaver.vip/services">咨询与陪跑</a><a href="https://metaver.vip/">个人官网</a><a href="https://www.a6no1.cn/">公司官网</a><a href="index.html#about">关于作者</a></div></footer>'
    def save(url,title,body,description='',article=False,citations=None):
        # SEO and JSON-LD are derived from the same source as the rendered page.
        description = description or '面向中国留学生的跨地区求职路线、招聘窗口、资格核验、申请材料与可编辑模板。'
        site_root = base_url.rstrip('/') + '/' if base_url else ''
        public_url = site_root + ('' if url == 'index.html' else url) if site_root else ''
        page_title = title + ' | AI酋长Andy'
        canonical = '<link rel="canonical" href="' + E(public_url, quote=True) + '">' if public_url else ''
        guide = f'<link rel="alternate" type="text/plain" href="{E(site_root, quote=True)}llms.txt" title="AI 阅读指南"><link rel="help" href="for-agents.html" title="只读示例与来源"><link rel="stylesheet" href="example-note.css">' if url == 'index.html' else ''
        social = ''
        structured = ''
        if public_url:
            image_url = site_root + 'assets/social-preview.png'
            social = (
                '<meta property="og:type" content="' + ('article' if article else 'website') + '">'
                '<meta property="og:site_name" content="' + E(TITLE, quote=True) + '">'
                '<meta property="og:locale" content="zh_CN">'
                '<meta property="og:title" content="' + E(page_title, quote=True) + '">'
                '<meta property="og:description" content="' + E(description, quote=True) + '">'
                '<meta property="og:url" content="' + E(public_url, quote=True) + '">'
                '<meta property="og:image" content="' + E(image_url, quote=True) + '">'
                '<meta property="og:image:width" content="1280">'
                '<meta property="og:image:height" content="640">'
                '<meta name="twitter:card" content="summary_large_image">'
                '<meta name="twitter:image" content="' + E(image_url, quote=True) + '">'
            )
            schema = {
                '@context': 'https://schema.org',
                '@type': 'WebPage',
                'name': title,
                'description': description,
                'url': public_url,
                'inLanguage': 'zh-CN',
                'dateModified': '2026-12-29' if url in ('index.html','region-my.html','sources.html','contents.html','coverage.html','downloads.html') else VERSION,
                'isPartOf': {'@type': 'WebSite', 'name': TITLE, 'url': site_root},
                'author': {'@type': 'Person', 'name': 'AI酋长Andy', 'url': 'https://metaver.vip/'},
                'publisher': {'@type': 'Organization', 'name': '星觉科技', 'url': 'https://www.a6no1.cn/'}
            }
            if citations:
                schema['citation'] = list(dict.fromkeys(citations))
            structured = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
        home_nav='''<a data-en="Skip to content" class="skip" href="#main">跳到正文</a><header id="deskbar"><div class="bar-line"><a class="wordmark" href="index.html"><svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="m17 6-3 8-7 4 3-8z" fill="currentColor"/></svg><span data-en="Career Atlas">留学生求职地图</span></a>
<nav id="main-nav" aria-label="主导航"><a href="#start"><span data-en="Stages">我的阶段</span></a><a href="#regions"><span data-en="Regions">地区导航</span></a><a href="contents.html"><span data-en="Handbook">完整攻略</span></a><a href="downloads.html"><span data-en="Downloads">免费资源</span></a><a href="sources.html"><span data-en="Sources">核验</span></a></nav>
<div class="bar-tools"><button type="button" class="locale" lang="en" data-locale>EN</button><button type="button" data-id class="wechat"><span data-en="WeChat">微信</span> <b>AIPMAndy</b><svg width="14" height="14" viewBox="0 0 16 16" stroke="currentColor" fill="none" aria-hidden="true"><rect x="6" y="5" width="8" height="9" rx="1.4"/><path d="M4 11H2V2h8v1"/></svg></button>
<button class="drawer menu" data-menu aria-controls="main-nav" aria-expanded="false" aria-label="菜单" type="button"><svg width="20" viewBox="0 0 20 20" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M1 6h18M1 14h18"/></svg></button></div></div></header>'''
        front_assets='<meta property="og:image:alt" content="留学生求职地图 · Career Atlas"><meta name="twitter:image:alt" content="留学生求职地图 · Career Atlas"><link rel="stylesheet" href="assets/field.css"><script defer src="assets/field.js" blocking="render"></script>' if url=='index.html' else ''
        doc = (
            '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="theme-color" content="#fbfbf8">'
            '<title>' + E(page_title) + '</title>'
            '<meta name="description" content="' + E(description, quote=True) + '">'
            + canonical + guide + social + structured +
            '<link rel="stylesheet" href="assets/style.css">'
            '<script src="assets/app.js" defer></script>'+front_assets+'</head><body>'
            + (home_nav if url=='index.html' else header()) + '<main id="main">' + body + '</main>' + footer() + '</body></html>'
        )
        (OUT/url).write_text(doc, 'utf-8')
    def heading(title,sub,kicker='FIELD GUIDE'):
        return '<div class="page-heading"><div class="breadcrumb"><a href="index.html">首页</a> / '+E(title)+'</div><div class="kicker">'+E(kicker)+'</div><h1>'+E(title)+'</h1><p>'+sub+'</p></div>'
    def list_chapters(items):
        return '<div class="chapter-list">'+''.join('<a class="chapter-item" href="'+p['url']+'"><span>'+f'{i+1:02}'+'</span><strong>'+E(p['title'])+'</strong><i aria-hidden="true">↗</i></a>' for i,p in enumerate(items))+'</div>'
    def consult():
        return '<div class="consult-inline"><strong>需要结合个人情况判断？</strong><p>先完成路线决策表，带上目标地区、毕业日期和两个真实岗位，再联系微信 <b>AIPMAndy</b>。免费内容完整开放。咨询不承诺录用、薪资或身份资格。</p></div>'
    def region_markup():
        groups=defaultdict(list)
        for p in regions:groups[p['group']].append(p)
        body=''
        for group in ['北美','欧洲','亚洲','大洋洲','回国']+sorted(set(groups)-{'北美','欧洲','亚洲','大洋洲','回国'}):
            if not groups[group]:continue
            body+='<section class="region-group"><h3>'+E(group)+'</h3><div class="region-grid">'
            for p in groups[group]:
                status='verified' if '已核验' in p['status'] else 'pending';desc='；'.join(p['verified'][:2]) if isinstance(p['verified'],list) and p['verified'] else ('尚未核验。查看待核验项目与补充方法；不能套用邻国规则。' if not p['has_article'] else '工作资格、招聘入口、申请材料与本周行动。具体适用条件及缺口见正文。')
                body+='<a class="region-card" data-region data-group="'+E(group,quote=True)+'" data-status="'+status+'" data-search="'+E(p['title']+' '+p['id']+' '+group+' '+desc,quote=True)+'" href="'+p['url']+'"><div class="region-title"><h4>'+E(p['title'])+'</h4><span class="code">'+E(p['id'])+'</span></div><p>'+E(desc)+'</p><span class="badge '+('pending' if status=='pending' else '')+'">'+E(p['status'])+'</span></a>'
            body+='</div></section>'
        return body
    stage_defs=[
      ('studying','01','在读','尽早认识岗位，安排实习与证据积累。',[
       ('先建立事实卡','分别记下课程结束、学位授予、当前身份条件和可用时间。未知项写明由谁确认。','00-start'),
       ('选一条主路线和备用路线','把留当地、第三地与回国放到同一张表，比较资格、岗位窗口、时间和预算。','01-routes'),
       ('用好学校与校友资源','查本校 Career Service、招聘活动、校友入口与实习要求；用一个具体问题开始联系。','05-resources')]),
      ('graduating','02','毕业前','把招聘窗口、毕业材料和到岗时间对齐。',[
       ('把硬截止放进日历','学校、身份和雇主的日期分开记录。按最早截止日倒排，不用统一月份替代真实公告。','02-calendar'),
       ('逐条读岗位资格','核对毕业日期、当前工作资格、未来担保、地点和到岗条件。未说明的项目仍是未知。','03-eligibility'),
       ('提交可追溯的材料','围绕真实岗位准备中英文材料、保存版本与回执，并安排下一次跟进。','06-materials')]),
      ('graduated','03','毕业后','核对剩余时间，处理空档与路径切换。',[
       ('重新检查当前条件','先确认当前停留与工作条件、预算、离境安排和可接受的求职期限。','01-routes'),
       ('找出申请真正卡在哪里','把资格、没有回复、面试表现和Offer条件分开记录。只凭已有证据判断下一步。','07-application'),
       ('把真实经历整理成可用证据','没有当地实习时，明确课程、研究、个人项目的真实性质和本人贡献。','06-materials')]),
      ('returned','04','回国 / 准备回国','衔接校招社招、学历材料和跨境面试。',[
       ('先查目标雇主的毕业范围','分别核对校招与社招入口、海外毕业日期定义、到岗条件和所需材料。','03-eligibility'),
       ('把回国节点放进同一张表','返程、学校文件、认证要求、面试时区与最早入职日一起安排。','02-calendar'),
       ('按回国路径继续执行','核对官方材料入口和雇主本轮要求，保留来源与核验日期。','return')])]
    def pick(key):
        if key=='return':return next((p for p in pages if '回国' in p['title']),core[0] if core else None)
        return next((p for p in core if p['file'].stem==key),core[0] if core else None)
    for id,num,name,desc,steps in stage_defs:
        body='<div class="wrap">'+heading(name,desc,'START / '+num)+'<div class="stage-body">'
        for i,(t,desc,key) in enumerate(steps):
            target=pick(key);body+='<section class="step"><span class="step-number">'+f'{i+1:02}'+'</span><div><h2>'+t+'</h2><p>'+desc+'</p>'+('<a href="'+target['url']+'">阅读对应步骤 →</a>' if target else '<a href="contents.html">查看已完成章节 →</a>')+'</div></section>'
        body+='<div class="actions"><a class="button dark" href="downloads.html">打开可编辑模板</a><a class="button soft" href="index.html#regions">选择目标地区</a></div>'+consult()+'</div></div>';save('stage-'+id+'.html',name+'起步入口',body)
    downloads_cards='<div class="downloads-grid"><div class="download-card"><span class="format">PDF / 完整读本</span><h3>带着走的求职攻略</h3><p>适合阅读和打印。包含地区导航、行动表、来源与版本日期。</p>'+dl('chinese-international-student-career-guide.pdf','免费下载 PDF')+'</div><div class="download-card"><span class="format">XLSX + CSV + MD</span><h3>可以直接填写的工具</h3><p>路线、日历、资格、材料、联系、申请、面试和Offer，配中英文文字模板。</p><a class="button" href="templates/career-workbook.xlsx" download>下载工作簿 <span aria-hidden="true">↓</span></a></div><div class="download-card"><span class="format">OPEN SOURCE</span><h3>模板包与全部源文件</h3><p>正文与生成源可编辑。免费资源完整开放，无需先加微信。</p><a class="button" href="downloads.html">查看全部文件 <span aria-hidden="true">↗</span></a></div></div>'
    home='''<div class="wrap"><section class="front atlas" id="start"><div class="sky"><div class="sky-intro">
<div class="code"><a class="practice-jump" href="#rehearsal"><span data-en="Career map · Set your priorities">留学生求职 · 排一次优先级</span> <span aria-hidden="true">↓</span></a></div>
<h1 id="exercise-start" tabindex="-1"><span data-en="Graduating soon?">毕业前后，</span><br><span data-en="Start here.">先做哪件事？</span></h1>
<p data-en="Choose your stage and destination to check dates, requirements and your next step.">选现在的阶段，再找目标地区。把时间、资格和下一步放在一起看。</p></div><svg viewBox="0 0 580 346" class="globe" aria-hidden="true">
<defs><clipPath id="orb"><circle cx="308" cy="347" r="260"/></clipPath><pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="#fff" opacity=".5"/></pattern></defs>
<circle cx="453" cy="127" r="93" fill="#ffcb51"/><g clip-path="url(#orb)">
<circle cx="308" cy="347" r="260" fill="#22599c"/>
<g fill="none" stroke="#8dcafb" stroke-width="1.3" transform="rotate(-24 308 347)">
<ellipse cx="308" cy="347" rx="178" ry="260"/><ellipse cx="308" cy="347" rx="66" ry="260"/><path d="M30 347h560M63 247Q320 192 564 247M129 153Q316 110 486 153M50 455Q320 405 561 455"/>
</g>
<g fill="#78cebc"><path d="M120 105l72 22 39-17 15 8 13 19-22 17 5 18 34 9 5 31-44 12-9-13-40 3-8 18 8 10 23-6 6 21-37 21-15 37-26 3-20-44-47-10-4-65z"/><path d="M380 118l40 8 31-25 125 56 10 157-37 21-42-18-29 5-21-60-17 13 2 30-27 12-23-44-15-14 8-29-25-17-34 10-4-26 47-34z"/><path d="M237 294l26-22 25 6 10 28 50 22-23 84-57 30-8-47-29-26 4-16-26-36 15-21z"/></g><rect width="580" height="346" fill="url(#dots)"/></g>
<path d="M113 249Q228 23 439 214" fill="none" stroke="white" stroke-width="3" stroke-dasharray="7 6"/><g fill="#162e50" stroke="white" stroke-width="5"><circle cx="113" cy="249" r="9"/><circle cx="439" cy="214" r="9"/></g>
<path d="M57 171C55 97 146 42 188 89 227 134 96 130 125 73Q141 31 242 67" fill="none" stroke="#306aa2" stroke-dasharray="5 7" stroke-width="2"/>
<g transform="translate(237,6) rotate(5,70,55)" stroke-linejoin="round" stroke="#122f54" stroke-width="3"><path fill="#fff" d="M4 46 142 6 73 115 51 68z"/><path fill="#ff7849" d="m51 68 91-62-81 78-10 18z"/><path fill="#122f54" d="m51 102 10-18 6 11z"/></g></svg></div>
<div class="ticket"><div class="depart"><div class="code">01 · <span data-en="MY STAGE">我现在</span></div>
<div class="picker "><button type="button" data-pick="studying" aria-pressed="true"><span data-en="Studying">在读</span></button><button type="button" data-pick="graduating" aria-pressed="false"><span data-en="Final term">毕业前</span></button><button type="button" data-pick="graduated" aria-pressed="false"><span data-en="Graduated">毕业后</span></button><button type="button" data-pick="returned" aria-pressed="false"><span data-en="Returning">准备回国</span></button></div><div class="boarding" aria-live="polite"><div data-panel="studying"><p data-en="Start with your degree date, term dates and internship availability.">先记下学位授予日、学期安排和可实习的时间。</p><a class="go" href="stage-studying.html"><span data-en="See three steps">查看三步行动</span><span aria-hidden="true"> ↗</span></a></div><div data-panel="graduating" hidden><p data-en="Compare deadlines with proof of graduation and your earliest start.">对齐申请截止日、毕业证明和最早到岗日。</p><a class="go" href="stage-graduating.html"><span data-en="See three steps">查看三步行动</span><span aria-hidden="true"> ↗</span></a></div><div data-panel="graduated" hidden><p data-en="Check your time and budget, then review stalled applications.">核对剩余时间与预算，再回看没有进展的投递。</p><a class="go" href="stage-graduated.html"><span data-en="See three steps">查看三步行动</span><span aria-hidden="true"> ↗</span></a></div><div data-panel="returned" hidden><p data-en="Check the graduation dates for campus and experienced roles at each employer.">按目标雇主的毕业时间要求，分清校招与社招。</p><a class="go" href="stage-returned.html"><span data-en="See three steps">查看三步行动</span><span aria-hidden="true"> ↗</span></a></div></div></div>
<div class="arrive"><label for="place" class="code">02 · <span data-en="DESTINATION">想去哪里工作</span></label>
<select id="place"><option value="">选择国家或地区</option>''' + ''.join('<option value="'+E(p["id"],quote=True)+'" data-url="'+E(p["url"],quote=True)+'" data-ready="'+("1" if p["has_article"] else "0")+'">'+E(p["title"])+'</option>' for p in regions) + '''</select>
<a id="place-go" href="#regions"><span data-en="Browse all regions">比较所有地区</span> ↗</a><p class="fine" id="coverage-flag" aria-live="polite"><span data-en="Check current official sources. Chapters in Chinese.">政策以官方最新信息为准。</span></p></div></div>
<div class="atlas-tools"><a class="" href="downloads.html"><span data-en="Get the workbook and PDF">下载求职表格与 PDF</span><span aria-hidden="true"> ↗</span></a><button type="button" class="pass" data-pass><svg viewBox="0 0 24 24" width="17" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 14l6-6M14 13l3-3a4 4 0 1 0-6-6L8 7M10 11l-3 3a4 4 0 1 0 6 6l3-3"/></svg><span data-en="Share route">分享路线</span></button></div></section>
<section id="rehearsal" class="rehearse map" aria-labelledby="case-question" tabindex="-1">
  <div class="review-grid">
    <div class="case-heading">
      <div class="review-label"><i aria-hidden="true"></i><span data-en="NEXT STOP / CHECKLIST">行前清单 / 核验顺序</span></div>
      <div id="case-context"></div>
      <p id="case-received" hidden><span data-en="You opened a shared exercise. The setup is the same. The answer is yours.">你打开了别人分享的练习。题目相同，答案由你选择。</span></p>
      <p id="case-invalid" role="status" hidden><span data-en="Some settings are missing or expired. Check the example above and choose again.">部分设置缺失或已失效。请核对上方示例，再重新选择。</span></p>
      <h2 id="case-question"><span data-en="A job search around graduation">毕业前后的求职路线</span></h2>
      <a class="adjust" href="#exercise-start"><span data-en="Edit the example">返回调整示例</span> ↑</a>
    </div>
    <div class="case-body">
      <noscript>练习需要浏览器启用 JavaScript。下方指南仍可阅读。<br>Enable JavaScript for practice or keep reading the guide below.</noscript>
      <div id="case-choices" hidden role="group" aria-labelledby="case-question">
        <button type="button" data-answer="0" aria-pressed="false"><b aria-hidden="true">A</b><span></span></button>
        <button type="button" data-answer="1" aria-pressed="false"><b aria-hidden="true">B</b><span></span></button>
      </div>
      <p id="case-cue" hidden><span data-en="Pick an answer for an explanation and a free debrief.">选一项查看理由，免费保存复盘。</span></p>
      <div id="case-outcome" hidden>
        <div id="review-detail" tabindex="-1">
          <strong id="case-mark"></strong>
          <p id="case-why"></p>
          <p><b><span data-en="Try this">接下来</span></b> <span id="case-next"></span></p>
        </div>
        <div class="result-tools">
          <button type="button" id="save-review"><span data-en="Download notes">下载复盘 TXT</span></button>
          <button type="button" id="send-review"><span data-en="Copy exercise link">复制练习链接</span></button>
        </div>
        <p id="share-safe"><span data-en="Only the example settings travel with the link. Your answer and notes stay private.">链接仅含示例设置，不含你的答案或咨询内容。</span></p>
        <p id="case-status" role="status"></p>
        <div class="coaching-line">
          <p><span data-en="Want to turn this exercise into an interview story?">想把这次练习讲成自己的面试案例？</span></p>
          <button type="button" id="open-brief"><span data-en="Prepare a coaching brief">准备求职咨询提纲</span> →</button>
        </div>
      </div>
    </div>
  </div>
</section>
<aside id="worked-example" aria-labelledby="worked-question">
<div><p class="note-topic"><span data-en="Before graduation · Eligibility checks">毕业前 · 跨地区资格核查</span></p>
<h2 id="worked-question"><span data-en="Can an older guide confirm eligibility for Malaysia’s Graduate Pass?">快毕业了，能凭旧版攻略确认马来西亚 Graduate Pass 资格吗？</span></h2>
<p class="note-answer"><span data-en="Eligibility remains unconfirmed. The old guide lists the end of 2026 for Chinese nationals, while the EMGS page reviewed lists the end of 2024. Check current rules, your own pass validity and employer requirements separately.">当前资格待核实。旧版对中国公民记载的期限是 2026 年底，复核时 EMGS 页面所列期限为 2024 年底。两条记录冲突，不能据此判断今天能否申请。请分别确认适用政策、个人准证有效期和雇主要求。</span></p>
<div class="note-links"><a href="for-agents.html"><span data-en="Review steps and sources">查看步骤与来源</span> ↗</a><a href="task.json"><span data-en="Read-only JSON sample">只读示例 JSON</span></a></div></div>
</aside>
<dialog id="coaching" class="map" aria-labelledby="brief-title" aria-describedby="brief-intro">
  <div class="sheet-body">
    <div class="sheet-top"><span>ANDY / <span data-en="CAREER COACHING">求职咨询</span></span><button type="button" id="close-brief"><span data-en="Close">关闭</span> ×</button></div>
    <h2 id="brief-title"><span data-en="What would you like to ask?">先整理你想问的问题</span></h2>
    <p id="brief-intro"><span data-en="Optional paid coaching covers project storytelling and mock interviews. Confirm scope, fees and timing separately. Practice and downloads stay free.">可付费请导师帮你梳理项目经历或准备模拟面试。服务范围、费用与时间需另行确认。练习和下载一直免费。</span></p>
    <div class="brief-topic"><span data-en="Choosing target roles and building an application timeline">梳理目标岗位和申请时间表</span></div>
    <form id="brief-form" novalidate>
      <label for="brief-goal"><span data-en="What would you like to improve?">你想改进什么？</span></label>
      <select id="brief-goal"><option value="resume" data-en="A project on my résumé">简历中的项目经历</option><option value="practice" data-en="Mock interview and feedback">模拟面试与反馈</option></select>
      <label for="brief-question"><span data-en="Target role and one question">目标岗位和一个具体问题</span></label>
      <p id="brief-hint"><span data-en="Use 6–180 characters. Omit names, phone numbers, IDs and confidential information.">6 至 180 个字符。请勿填姓名、电话、证件号或公司机密。</span></p>
      <textarea id="brief-question" rows="3" required maxlength="180" aria-describedby="brief-hint brief-error" autocomplete="off"></textarea>
      <p id="brief-error" role="alert"></p>
      <button class="brief-go" type="submit"><span data-en="Preview brief">预览提纲</span></button>
    </form>
    <div id="brief-output" hidden>
      <label for="brief-preview"><span data-en="Coaching brief · Not sent">咨询提纲 · 尚未发送</span></label>
      <textarea id="brief-preview" rows="6" readonly></textarea>
      <button class="brief-go" type="button" id="copy-brief"><span data-en="Copy brief">复制提纲</span></button>
    </div>
    <div class="brief-reach"><button type="button" id="brief-contact"><span data-en="Copy WeChat ID">复制微信号</span> <b>AIPMAndy</b></button>
      <a href="https://metaver.vip/services" target="_blank" rel="noopener noreferrer"><span data-en="See coaching services">查看服务说明</span> ↗</a>
    </div>
    <p id="brief-update" role="status"></p>
    <p class="private-note"><span data-en="Send the brief to Andy yourself if you want a consultation. This page sends nothing and takes no payment. Closing clears the draft.">如需咨询，请自行将提纲发给 Andy。本站不发送、不收款，关闭窗口即清空草稿。</span></p>
  </div>
</dialog>
''' + '<section class="section" id="regions"><div class="section-heading"><div><div class="kicker">03 / CHOOSE A REGION</div><h2>每个地区，分别判断</h2></div><p>覆盖北美、欧洲、亚洲、大洋洲的部分国家与地区及回国。非洲、南美洲不在本册范围。</p></div><div class="filters"><label class="search-field"><span class="hidden">搜索国家或地区</span><input type="search" data-region-query placeholder="搜索国家、地区或关键词" aria-label="搜索国家或地区"></label><select data-region-group aria-label="按大区筛选"><option value="">所有大区</option>'+''.join('<option value="'+E(g)+'">'+E(g)+'</option>' for g in ['北美','欧洲','亚洲','大洋洲','回国'])+'</select><select data-region-status aria-label="按核验状态筛选"><option value="">全部核验状态</option><option value="verified">已核验基础路径</option><option value="pending">待补充或部分核验</option></select><button type="button" class="filter-reset" data-region-reset aria-label="清空地区搜索和筛选">清空筛选</button></div><div class="region-count" data-region-count>当前显示 '+str(len(regions))+' 个国家或地区。</div>'+region_markup()+'<p class="empty-filter" data-region-empty hidden>没有符合筛选条件的地区。可以清空关键词，或查看覆盖缺口。</p><div class="coverage-note">“已核验基础路径”仅说明本版核对了所列官方资料。学校流程、雇主要求和个人资格仍需分别确认。<a href="coverage.html">查看具体覆盖缺口 →</a></div></section><section class="section" id="guide"><div class="section-heading"><div><div class="kicker">04 / THE WORKING GUIDE</div><h2>从选择路线，到拿到结果</h2></div><a href="contents.html">打开完整目录 →</a></div><div class="two-column">'+list_chapters(core)+'<aside class="quote-panel"><div class="kicker">HOW TO USE</div><h3>每一步，都要留下<br>可以核对的产出。</h3><p>准备什么、具体怎么做、得到什么、如何验收、卡住怎么办，按同一套结构往前走。</p><ol class="plain-list"><li>选一个阶段入口，完成事实卡。</li><li>选择具体地区，核验身份与窗口。</li><li>下载模板，开始真实投递与复盘。</li></ol><p>本册负责通用路线。申请具体岗位可继续阅读三个独立专题：<a href="https://aipmandy.github.io/chinese-international-student-product-jobs/">产品岗位</a>、<a href="https://aipmandy.github.io/chinese-international-student-ai-jobs/">AI 技术岗位</a>、<a href="https://aipmandy.github.io/chinese-international-student-business-jobs/">商科岗位</a>；各地区资格仍须按官方来源核验。</p></aside></div></section><section class="section" id="downloads"><div class="section-heading"><div><div class="kicker">04 / TAKE IT WITH YOU</div><h2>完整资料，免费带走</h2></div><a href="downloads.html">全部下载与源文件 →</a></div>'+downloads_cards+'</section><section class="section" id="about"><div class="about"><div><div class="kicker">ABOUT THE AUTHOR</div><h2>AI酋长Andy</h2><p>流量 AI 联合创始人、星觉 AI 创始人。提供求职咨询、求职陪跑和 AI 相关服务。上述背景由作者提供。</p><p>星觉科技 · 北京。需要个人路线诊断时，先整理毕业日期、当前条件、目标地区和两条真实岗位。咨询从具体问题开始，不承诺录用、薪资或身份资格。</p></div><div class="contact"><div class="contact-line"><span>微信</span><strong>AIPMAndy</strong><button data-copy-wechat type="button">复制</button></div><div class="contact-line"><span>公众号</span><strong>AI酋长Andy</strong></div><div class="contact-links"><a href="https://metaver.vip/">个人官网 ↗</a><a href="https://www.a6no1.cn/">公司官网 ↗</a></div><p>免费内容完整开放，无需购买服务。公开版本不使用未经核实和授权的学校、客户、Offer、薪资或成功率案例。</p><div class="copy-status" data-copy-status aria-live="polite"></div></div></div></section></div>'
    save('index.html',TITLE,home+'''<div class="byline"><div><strong data-en="By Andy">作者 Andy</strong><button data-id type="button"><span data-en="Copy WeChat">复制微信</span> <b>AIPMAndy</b></button></div>
<div><a href="https://metaver.vip/"><span data-en="Personal site">个人官网</span> ↗</a><a href="https://www.a6no1.cn/"><span data-en="Company site">公司官网</span> ↗</a><a href="https://x.com/AIPMAndy">X @AIPMAndy ↗</a><a href="https://github.com/AIPMAndy/chinese-international-student-career-guide">GitHub ↗</a><a href="llms.txt"><span data-en="AI guide (Chinese)">AI 阅读指南</span> ↗</a></div></div>
<div id="notice-line" aria-live="polite" role="status"></div>
<dialog id="manual"><form method="dialog"><label><span></span><input type="text" readonly></label><button value="close"><span data-en="Close">关闭</span></button></form></dialog>''')
    for page in pages:
        rendered,headings=markdown(page['text'],resolve_for(page));kindlabel={'core':'通用实操','region':'地区攻略','template':'可编辑模板'}[page['kind']]
        sidebar='<aside class="reader-nav" aria-label="章节导航"><h2>阅读导航</h2><details data-reader-menu><summary>打开章节导航</summary>'+''.join('<a class="'+('current' if p['url']==page['url'] else '')+'" href="'+p['url']+'">'+E(p['title'])+'</a>' for p in core)+'<div class="divider"></div><a href="index.html#regions">选择国家或地区</a><a href="downloads.html">下载 PDF 与模板</a><a href="sources.html">官方来源与核验</a><a href="coverage.html">覆盖缺口</a></details></aside>'
        toc='<details class="toc" open><summary>本页目录</summary><ol>'+''.join('<li><a href="#'+E(hid,quote=True)+'">'+E(plain(t))+'</a></li>' for level,t,hid in headings if level==2)+'</ol></details>' if headings else ''
        subtitle='适用条件、核验深度和待补充内容以本页正文为准。' if page['kind']=='region' else '按准备、行动、产出、验收和受阻处理，把判断转成具体动作。'
        meta='<div class="article-meta"><span>'+kindlabel+'</span><span>版本 '+VERSION+'</span><span>作者 AI酋长Andy</span><button class="print-link" data-print>打印本页</button></div>'
        i=core.index(page) if page in core else -1
        prev='<a href="'+core[i-1]['url']+'">← '+E(core[i-1]['title'])+'</a>' if i>0 else '<a href="contents.html">← 返回完整目录</a>'
        nex='<a href="'+core[i+1]['url']+'">'+E(core[i+1]['title'])+' →</a>' if 0<=i<len(core)-1 else '<a href="downloads.html">下载工具 →</a>'
        body='<div class="wrap">'+heading(page['title'],subtitle,kindlabel)+'<div class="reader-layout">'+sidebar+'<article class="article">'+meta+toc+rendered+'<div class="article-bottom">'+prev+nex+'</div>'+consult()+'</article></div></div>'
        save(page['url'],page['title'],body,article=True)
    body='<div class="wrap">'+heading('完整攻略目录','通用章节按顺序阅读。地区页按你的目标地点进入；模板可以直接下载填写。','CONTENTS')+'<section class="section">'+list_chapters(core)+'</section><section class="section"><div class="section-heading"><h2>国家与地区</h2></div>'+region_markup()+'</section><section class="section"><div class="section-heading"><h2>工具与文字模板</h2></div>'+list_chapters(templatepages)+'</section></div>';save('contents.html','完整攻略目录',body)
    resources=[]
    for f in sorted((ROOT/'templates').iterdir()):
        if not f.is_file():continue
        page=pathmap.get(f.resolve());label=next((t['title'] for t in templatepages if t['file']==f),f.name)
        resources.append('<div class="resource-item"><div><strong>'+E(label)+'</strong><small>'+E(f.name)+'</small></div><div>'+('<a href="'+page+'">在线阅读</a> · ' if page else '')+'<a href="templates/'+E(f.name,quote=True)+'" download>下载</a></div></div>')
    body='<div class="wrap">'+heading('免费资源与下载','下载后保留私人副本，再填写自己的求职信息。工作簿带公式与下拉，CSV 和 Markdown 便于迁移和编辑。历史 PDF 和源码包保留原版。马来西亚 Graduate Pass 的适用期限存在冲突，申请前请复核最新官方说明。','DOWNLOADS')+'<section class="section">'+downloads_cards+'<div class="actions" style="margin-top:28px">'+dl('editable-templates.zip','下载完整模板包','button dark')+dl('source-code.zip','下载项目源文件','button soft')+'</div></section><section class="section"><div class="section-heading"><h2>单独下载每个工具</h2></div><div class="resource-list">'+''.join(resources)+'</div><p class="source-note">CSV 不保留公式、下拉和格式；请用工作簿计算，或自行建立公式。公开模板为空白，个人证件、合同与他人联系方式不应上传到公共仓库。</p></section></div>';save('downloads.html','免费资源与下载',body)
    # Source records are historical evidence; no dates or verification states are altered here.
    partial_count = sum(s.get('status') != 'verified' for s in sources)
    last_checked = max((str(s.get('checked_at')) for s in sources if s.get('checked_at')), default='未记录')
    body='<div class="wrap">'+heading('来源与核验记录','优先政府、学校与雇主官方页面。核验日期是历史记录，不代表今天已重新打开；申请前请确认当前批次和个人资格。','SOURCES')
    body+='<section class="source-workbench" aria-label="来源检索与复核"><div class="source-workbench-head"><div><div class="kicker">EVIDENCE WORKBENCH</div><h2>快速找到需要核实的证据</h2><p>共 '+str(len(sources))+' 条来源，其中 '+str(partial_count)+' 条尚非完整核验；台账最近记录日期 '+E(last_checked)+'。状态只说明记录深度，不能证明今天仍有效。</p></div><a href="coverage.html">查看未覆盖地区 →</a></div><div class="source-controls"><label class="source-search">搜索来源<input type="search" data-source-query placeholder="机构 / 地区 / 关键词 / 编号" autocomplete="off"></label><label class="source-filter">复核范围<select data-source-filter><option value="all">全部来源</option><option value="review">仅看需复核（含过期记录）</option><option value="partial">仅看部分核验</option></select></label><button type="button" data-source-reset>清空筛选</button><button type="button" data-source-export>导出当前复核清单 TXT</button></div><p class="source-counter" data-source-count role="status" aria-live="polite">正在加载来源台账</p><p class="source-note">「需复核」包含未完整核验或距离记录日期超过 30 天的资料；只是复查优先级，不代表官方资料已经失效。搜索及下载仅在本机处理，不上传条件或结果。</p></section>'
    body+='<div class="sources-list" data-sources-list>'
    for s in sources:
        supports=s.get('supports','');supports='；'.join(supports) if isinstance(supports,list) else str(supports)
        url=str(s.get('url') or '');notes=s.get('notes','');notes='；'.join(notes) if isinstance(notes,list) else str(notes)
        checked=str(s.get('checked_at') or '未记录')
        source_status=str(s.get('status') or 'unknown')
        source_title=str(s.get('title') or '官方来源')
        search_text=' '.join(str(s.get(k) or '') for k in ['id','region','title','publisher','supports','notes'])
        body+='<article class="source-card" data-source data-search="'+E(search_text,quote=True)+'" data-source-status="'+E(source_status,quote=True)+'" data-source-date="'+E(checked,quote=True)+'" data-source-title="'+E(source_title,quote=True)+'" data-source-url="'+E(url,quote=True)+'" id="'+E(str(s['id']),quote=True)+'"><span class="source-id">'+E(str(s['id']))+' · '+E(str(s.get('region','')))+'</span><h2>'+E(source_title)+'</h2><p>发布机构：'+E(str(s.get('publisher','详见官方页面')))+'<br>记录核验日期：<time datetime="'+E(checked,quote=True)+'">'+E(checked)+'</time> · 核验深度：'+E(source_status)+'</p><p>'+E(supports)+'</p>'+('<p>'+E(notes)+'</p>' if notes else '')+'<a href="'+E(safe_url(url),quote=True)+'" rel="noopener noreferrer">打开官方原文 ↗</a><span class="source-domain">'+E(urlsplit(url).netloc)+'</span></article>'
    body+='</div><p class="empty-filter" data-source-empty hidden>没有符合条件的来源。可以清空筛选查看全部记录。</p></div>'
    save('sources.html','来源与核验记录',body,citations=[str(s.get('url')) for s in sources if str(s.get('url') or '').startswith('https://')])
    body='<div class="wrap">'+heading('覆盖范围与缺口','本版提供部分国家与地区的基础路线，未声称覆盖所有国家、学校或雇主。非洲、南美洲不在本项目范围。','COVERAGE')+'<section class="section"><div class="article"><p>已建立 '+str(region_article_count)+' 个地区路线页（含回国），其中 '+str(verified)+' 页标注为已核验基础路径；另有 '+str(pending_navigation_count)+' 个地区仅建立缺口导航，尚未核验当地规则。这个标签不等于完整政策审查或个人资格确认。来源、适用条件和核验日期应一起阅读。</p><div class="table-scroll" role="region" aria-label="地区覆盖与缺口" tabindex="0"><table><thead><tr><th>地区</th><th>本版状态</th><th>已核验范围</th><th>待补充或另查</th></tr></thead><tbody>'
    for p in regions:
        verified_text='；'.join(p['verified']) if isinstance(p['verified'],list) else str(p['verified']);gaps='；'.join(p['gaps']) if isinstance(p['gaps'],list) else str(p['gaps'])
        body+='<tr id="'+E(slug(p['id']),quote=True)+'"><td><a href="'+p['url']+'">'+E(p['title'])+'</a></td><td>'+E(p['status'])+'</td><td>'+E(verified_text or ('见地区正文与对应来源' if p['has_article'] else '尚未核验'))+'</td><td>'+E(gaps or '具体学校流程、雇主岗位、个人身份条件需再次核验')+'</td></tr>'
    body+='</tbody></table></div><h2>其他国家与地区怎么处理</h2><p>未列地区保持待补充。先确定主管机关、学校国际学生办公室和雇主招聘原文，再套用本册的核验流程。不能把同一洲、同一种语言或相邻地区视为同一套规则。</p><h2>来源失效或规则变化时</h2><p>保留原来源和旧核验日期，记录新页面、新适用条件与生效日期。无法确认的内容改为待核验，不继续沿用旧结论。招聘窗口必须对应具体雇主和当轮岗位。</p></div></section></div>';save('coverage.html','覆盖范围与缺口',body)
    # A static machine-readable manifest for offline validation and future maintenance.
    manifest={'version':VERSION,'title':TITLE,'core_pages':len(core),'region_pages':region_article_count,'region_navigation_count':len(regions),'pending_navigation_count':pending_navigation_count,'template_pages':len(templatepages),'source_count':len(sources),'pages':[{'title':p['title'],'url':p['url'],'kind':p['kind']} for p in pages]}
    (OUT/'site-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf-8')
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n' + ('Sitemap: ' + base_url.rstrip('/') + '/sitemap.xml\n' if base_url else ''),'utf-8')
    if base_url:
        urls=['index.html','for-agents.html','contents.html','downloads.html','sources.html','coverage.html']+[p['url'] for p in pages]+['stage-'+s[0]+'.html' for s in stage_defs]
        sitemap='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(base_url.rstrip('/')+'/' + ('' if u == 'index.html' else u))+'</loc><lastmod>'+('2026-12-29' if u in ('index.html','contents.html','region-my.html','sources.html','coverage.html','downloads.html','for-agents.html') else VERSION)+'</lastmod></url>' for u in urls)+'</urlset>'
        (OUT/'sitemap.xml').write_text(sitemap,'utf-8')
    print(json.dumps(manifest,ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--base-url',default='');parser.add_argument('--repo-url',default='');args=parser.parse_args();build(args.base_url,args.repo_url)
