(() => {
  const readerMenu = document.querySelector('[data-reader-menu]');
  if (readerMenu && window.matchMedia('(min-width: 761px)').matches) readerMenu.open = true;
  const menu = document.querySelector('[data-menu]:not(.drawer)');
  const nav = document.querySelector('.nav');
  if (menu && nav) {
    const mobile = window.matchMedia('(max-width: 760px)');
    const setMenu = (open, restoreFocus = false) => {
      nav.classList.toggle('open', open);
      menu.setAttribute('aria-expanded', String(open));
      menu.textContent = open ? '关闭' : '导航';
      if (restoreFocus && mobile.matches) menu.focus();
    };
    menu.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && mobile.matches && nav.classList.contains('open')
          && (event.target === menu || nav.contains(event.target))) {
        event.preventDefault();
        setMenu(false, true);
      }
    });
    document.addEventListener('focusin', event => {
      if (mobile.matches && nav.classList.contains('open') && event.target !== menu
          && !nav.contains(event.target)) setMenu(false);
    });
    mobile.addEventListener('change', () => {
      const wasFocused = nav.contains(document.activeElement);
      setMenu(false, wasFocused);
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  }
  const query = document.querySelector('[data-region-query]');
  const group = document.querySelector('[data-region-group]');
  const status = document.querySelector('[data-region-status]');
  const cards = [...document.querySelectorAll('[data-region]')];
  const matchStatus=document.querySelector('[data-region-count]');
  if (matchStatus) {
    matchStatus.setAttribute('role','status');
    matchStatus.setAttribute('aria-atomic','true');
  }
  const filter = () => {
    const q = (query?.value || '').trim().toLocaleLowerCase();
    let count = 0;
    cards.forEach(card => {
      const matched = (!q || (card.dataset.search+' '+card.querySelector('h4').textContent).toLocaleLowerCase().includes(q))
        && (!group?.value || card.dataset.group === group.value)
        && (!status?.value || card.dataset.status === status.value);
      card.hidden = !matched;
      count += Number(matched);
    });
    document.querySelectorAll('.region-group').forEach(section => {
      section.hidden = ![...section.querySelectorAll('[data-region]')].some(card => !card.hidden);
    });
    const text = matchStatus;
    if (text && !count) text.textContent=document.documentElement.lang==='en'?'0 of '+cards.length+' destinations':'当前显示 0 / '+cards.length+' 个地区。';
    else if (text) text.textContent = document.documentElement.lang==="en" ? `Showing ${count} locations. Open a location to check coverage.` : `当前显示 ${count} 个国家或地区。核验深度与缺口见各地区正文。`;
    const empty = document.querySelector('[data-region-empty]');
    if (empty) empty.hidden = count !== 0;
  };
  [query,group,status].forEach(control => control?.addEventListener('input', filter));
  const resetFilters = document.querySelector('[data-region-reset]');
  resetFilters?.addEventListener('click', () => {
    if (query) query.value = '';
    if (group) group.value = '';
    if (status) status.value = '';
    filter();
    query?.focus();
  });
  if (cards.length) filter();
  // Historical source review: dynamic freshness priority is not a live policy check.
  const sourceCards = [...document.querySelectorAll('[data-source]')];
  const sourceQuery = document.querySelector('[data-source-query]');
  const sourceMode = document.querySelector('[data-source-filter]');
  const sourceExport = document.querySelector('[data-source-export]');
  const requiresReview = card => {
    if (card.dataset.sourceStatus !== 'verified') return true;
    const value = card.dataset.sourceDate || '';
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return true;
    const date = Date.parse(value + 'T00:00:00Z');
    const now = Date.now();
    return !Number.isFinite(date) || new Date(date).toISOString().slice(0, 10) !== value
      || date > now || now - date > 30 * 86400000;
  };
  const filterSources = () => {
    if (!sourceCards.length) return [];
    const q = (sourceQuery?.value || '').trim().toLocaleLowerCase();
    const mode = sourceMode?.value || 'all';
    const visible = sourceCards.filter(card => {
      const match = (!q || (card.dataset.search || '').toLocaleLowerCase().includes(q))
        && (mode === 'all' || (mode === 'partial' ? card.dataset.sourceStatus !== 'verified' : requiresReview(card)));
      card.hidden = !match;
      return match;
    });
    const count = document.querySelector('[data-source-count]');
    if (count) count.textContent = '当前显示 ' + visible.length + ' / ' + sourceCards.length + ' 条；其中 ' + visible.filter(requiresReview).length + ' 条建议复核。';
    const empty = document.querySelector('[data-source-empty]');
    if (empty) empty.hidden = visible.length > 0;
    if (sourceExport) sourceExport.disabled = visible.length === 0;
    return visible;
  };
  [sourceQuery, sourceMode].forEach(input => input?.addEventListener('input', filterSources));
  document.querySelector('[data-source-reset]')?.addEventListener('click', () => {
    if (sourceQuery) sourceQuery.value = '';
    if (sourceMode) sourceMode.value = 'all';
    filterSources();
    sourceQuery?.focus();
  });
  sourceExport?.addEventListener('click', () => {
    const visible = filterSources();
    if (!visible.length) return;
    const lines = [
      '中国留学生求职：来源复核清单（历史台账，非最新规则认证）',
      '生成日期：' + new Date().toISOString().slice(0, 10),
      '导出条数：' + visible.length,
      '注意：以官网最新岗位/官方资格原文为准；不得据此推断申请一定成功。',
      '微信：AIPMAndy  个人官网：https://metaver.vip/  公司官网：https://www.a6no1.cn/  服务：https://metaver.vip/services',
      '',
      ...visible.flatMap(card => [
        card.id + ' | ' + (card.dataset.sourceTitle || ''),
        '历史核验日期：' + (card.dataset.sourceDate || '未记录') + ' | 状态：' + (card.dataset.sourceStatus || '未知'),
        '官方原文：' + (card.dataset.sourceUrl || '未记录'),
        '复核：□ 页面可访问 □ 适用年份/地区 □ 资格 □ 当前职位状态 □ 更新记录日期',
        '',
      ]),
    ];
    const blob = new Blob(['\uFEFF' + lines.join('\n')], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'career-source-review-list.txt';
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  if (sourceCards.length) filterSources();
  document.querySelectorAll('[data-copy-wechat]').forEach(button => button.addEventListener('click', async () => {
    const target = document.querySelector('[data-copy-status]');
    try {
      await navigator.clipboard.writeText('AIPMAndy');
      if (target) target.textContent = document.documentElement.lang==='en'?'Copied WeChat ID AIPMAndy':'已复制微信号 AIPMAndy';
    } catch {
      if (target) target.textContent = document.documentElement.lang==='en'?'Select and copy AIPMAndy':'微信号：AIPMAndy。可长按选择并复制。';
    }
  }));
  document.querySelectorAll('[data-print]').forEach(button => button.addEventListener('click', () => window.print()));
})();

// Reading companion
// Bilingual reading guide. Keep the original article, citations and downloads intact.
(() => {
  'use strict';
  const $ = (sel, scope=document) => scope.querySelector(sel);
  const all = (sel, scope=document) => Array.from(scope.querySelectorAll(sel));
  const main = $('main');
  if (!main || $('.front') || $('.reading-tools')) return;
  const records = {
  "contents": [
    "Browse all chapters",
    "Start with a decision, then choose a region or open the worksheets. Original chapters and worksheets are in Chinese.",
    "guide-00-start.html",
    "Start at chapter 00"
  ],
  "coverage": [
    "Destination coverage",
    "The map lists 41 destinations. Twenty have no dedicated guide yet. Use the coverage notes to identify missing research before relying on a route.",
    "sources.html",
    "Check the source list"
  ],
  "downloads": [
    "Take the worksheets with you",
    "Choose the Chinese PDF for offline reading or the workbook for tracking applications. The ZIP contains editable files. Use a separate copy for each employer.",
    "contents.html",
    "Explore the guide"
  ],
  "guide-00-start": [
    "Find your starting point",
    "Write down your expected graduation date, earliest start date and two possible destinations. Mark any unknowns before comparing routes.",
    "",
    ""
  ],
  "guide-01-routes": [
    "Compare locations",
    "Put staying, relocating and returning home side by side. For each route, list timing, budget, target jobs and questions that still need an answer.",
    "",
    ""
  ],
  "guide-02-calendar": [
    "Build a calendar",
    "Plot course completion, graduation, hiring deadlines and possible start dates separately. Work backwards from the earliest confirmed deadline.",
    "",
    ""
  ],
  "guide-03-eligibility": [
    "Check eligibility",
    "Copy each requirement from the current listing. Distinguish facts you can document from questions for the employer or relevant authority.",
    "",
    ""
  ],
  "guide-04-target-role": [
    "Shortlist roles",
    "Look for a recurring task across three postings. For each one, identify the work sample that best shows you can do it.",
    "",
    ""
  ],
  "guide-05-resources": [
    "Campus and alumni resources",
    "Look up your university career service and one employer event. Ask a graduate how their team assesses a specific job skill.",
    "",
    ""
  ],
  "guide-06-materials": [
    "Application materials",
    "Use the same dates and facts in both languages. Keep a separate version for each target role.",
    "",
    ""
  ],
  "guide-07-application": [
    "Applications and follow-up",
    "Save the job description, version sent and confirmation number. Set a date to check progress.",
    "",
    ""
  ],
  "guide-08-interview": [
    "Interviews",
    "Prepare a brief account of a decision you made. Practise explaining your evidence and an alternative you considered.",
    "",
    ""
  ],
  "guide-09-offer": [
    "Compare offers",
    "List confirmed terms side by side. Keep unresolved questions separate and record where each answer came from.",
    "",
    ""
  ],
  "guide-10-obstacles": [
    "Diagnose obstacles",
    "Separate a missed eligibility condition from weak evidence or an interview gap. Choose a single change to try next.",
    "",
    ""
  ],
  "guide-11-return-china": [
    "Returning to China",
    "Check each employer’s definition of a recent graduate. Align school paperwork, interviews and your return date on one calendar.",
    "",
    ""
  ],
  "guide-12-ai": [
    "Using AI responsibly",
    "Ask for feedback on a redacted draft. Check every claim and keep a copy of your own original work.",
    "",
    ""
  ],
  "guide-13-action-plan": [
    "Action plan",
    "Choose three actions for this week. Give each an owner, a deadline and a concrete outcome.",
    "",
    ""
  ],
  "guide-14-method-and-contact": [
    "Research method and contact",
    "Review the scope and dates of the guide. Prepare the two listings you want to compare before asking for feedback.",
    "",
    ""
  ],
  "guide-15-coverage-gaps": [
    "Coverage gaps",
    "Find the question the source leaves open and record the next official source you plan to check.",
    "",
    ""
  ],
  "region-ae": [
    "United Arab Emirates",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-au": [
    "Australia",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-ca": [
    "Canada",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-ch": [
    "Switzerland",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-de": [
    "Germany",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-fi": [
    "Finland",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-fr": [
    "France",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-hk": [
    "Hong Kong",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-ie": [
    "Ireland",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-jp": [
    "Japan",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-kr": [
    "South Korea",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-mo": [
    "Macao",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-my": [
    "Malaysia",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-nl": [
    "Netherlands",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-nz": [
    "New Zealand",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-se": [
    "Sweden",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-sg": [
    "Singapore",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-tw": [
    "Taiwan",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-uk": [
    "United Kingdom",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "region-us": [
    "United States",
    "Start with a specific listing. Copy its location, graduation window and start date. Use the dated sources below to identify which conditions still need confirmation.",
    "guide-03-eligibility.html",
    "Open the eligibility checklist"
  ],
  "sources": [
    "Source directory",
    "Compare the source date, jurisdiction and intended audience with your situation. Follow the original link to check for updates.",
    "",
    ""
  ],
  "stage-graduated": [
    "After graduation",
    "Review your remaining time and decide when to change course.",
    "downloads.html",
    "Get the worksheets"
  ],
  "stage-graduating": [
    "Before graduation",
    "Match recruiting deadlines to your documents and earliest start date.",
    "downloads.html",
    "Get the worksheets"
  ],
  "stage-returned": [
    "Returning to China",
    "Coordinate graduate hiring, degree documents and interviews across time zones.",
    "downloads.html",
    "Get the worksheets"
  ],
  "stage-studying": [
    "While you study",
    "Explore roles early and leave time for a work sample.",
    "downloads.html",
    "Get the worksheets"
  ]
};
  const labels = {
  "跳到正文": "Skip to content",
  "跳转到正文": "Skip to content",
  "主导航": "Navigation",
  "主要导航": "Navigation",
  "菜单": "Menu",
  "目录": "Menu",
  "首页": "Home",
  "个人官网": "Personal site",
  "公司官网": "Company site",
  "搜索": "Search",
  "清空筛选": "Clear filters",
  "全部类型": "All types",
  "核验来源": "Sources",
  "验证记录": "Verification notes",
  "复制微信号": "Copy WeChat ID",
  "微信 AIPMAndy": "WeChat AIPMAndy",
  "可编辑模板": "Editable templates",
  "下载 PDF ↗": "PDF ↗",
  "下载 PDF ↓": "PDF ↓",
  "下载": "Download",
  "打开章节导航": "Browse chapters",
  "章节导航": "Chapters",
  "阅读目录": "Contents",
  "复制": "Copy",
  "上一步": "Previous",
  "下一步": "Next",
  "标记已读": "Mark as read",
  "已读 · 取消标记": "Mark as unread",
  "已读": "Read",
  "下载可编辑源文件": "Download editable source",
  "搜索关键词": "Search terms",
  "示例": "Example",
  "AI酋长Andy": "Andy",
  "导航": "Menu",
  "从这里开始": "Start",
  "完整攻略": "Guide",
  "地区导航": "Destinations",
  "免费资源": "Downloads",
  "来源与核验": "Sources",
  "阅读导航": "In this guide",
  "地区攻略": "Destination guide",
  "阅读对应步骤 →": "Open chapter →",
  "打开可编辑模板": "Open worksheets",
  "选择目标地区": "Pick a destination",
  "完整攻略目录": "All chapters",
  "通用章节按顺序阅读。地区页按你的目标地点进入；模板可以直接下载填写。": "Read in order or jump to a destination. Download the worksheets to keep your notes.",
  "适用条件、核验深度和待补充内容以本页正文为准。": "The Chinese source below includes scope and limitations.",
  "下载工作簿": "Workbook",
  "免费下载 PDF": "PDF",
  "下载完整模板包": "Template ZIP",
  "下载项目源文件": "Source ZIP",
  "全部地区": "All destinations",
  "返回地区导航": "Back to destinations",
  "返回目录": "Back to contents",
  "本页目录": "On this page",
  "阿联酋": "United Arab Emirates",
  "澳大利亚": "Australia",
  "加拿大": "Canada",
  "瑞士": "Switzerland",
  "德国": "Germany",
  "芬兰": "Finland",
  "法国": "France",
  "香港": "Hong Kong",
  "爱尔兰": "Ireland",
  "日本": "Japan",
  "韩国": "South Korea",
  "澳门": "Macao",
  "马来西亚": "Malaysia",
  "荷兰": "Netherlands",
  "新西兰": "New Zealand",
  "瑞典": "Sweden",
  "新加坡": "Singapore",
  "台湾": "Taiwan",
  "英国": "United Kingdom",
  "美国": "United States"
};
  const siteKey = 'chinese-international-student-career-guide';
  const file = location.pathname.split('/').pop().replace(/\.html$/, '');
  const note = records[file];
  const back = $('header a[href*="index.html"]');
  const base = back ? back.getAttribute('href').split('#')[0] : 'index.html';
  const target = '#start';
  const languageKey = siteKey + ':locale';
  const shared = new URLSearchParams(location.search).get('lang');
  let preference;
  try { preference = sessionStorage.getItem(languageKey+':visit') || localStorage.getItem(languageKey); } catch {}
  let english = (['en','zh'].includes(shared) ? shared : preference || (/^zh/i.test(navigator.language)?'zh':'en')) === 'en';
  function node(tag, cls, text) {
    const e=document.createElement(tag);
    if (cls) e.className=cls;
    if (text) e.textContent=text;
    return e;
  }
  const words=[], attrs=[];
  // The brand name, byline and filter text already supply the visible control names.
  for(const el of all('header a.brand[aria-label],header a.wordmark[aria-label],button#filter-reset[aria-label]')){
    if (el.textContent.trim()) el.removeAttribute('aria-label');
  }
  const edit = (n, text) => { if (n && text && n.data.trim()!==text) words.push([n,n.data,n.data.replace(n.data.trim(),()=>text)]); };
  const translated = new Map();
  const save = (n,text) => {if (n) translated.set(n,text);};
  const firstText = el => el && Array.from(el.childNodes).find(n=>n.nodeType===3 && n.data.trim());
  function collect(scope) {
    const walk = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const n=walk.currentNode, label=n.data.trim();
      if(!label || n.parentElement.closest('script,style,code,pre,.reading-tools,[data-source-text]'))continue;
      if(n.parentElement.closest('article.prose,.reading-main .prose,article.article,article.reader') &&
         !n.parentElement.closest('nav,summary,.page-tools,.mobile-contents,.mobile-chapters,.chapter-nav,.page-links,.reader-next,button,label,select,.audit-controls'))continue;
      if(Object.hasOwn(labels,label)) save(n,labels[label]);
    }
  }
  collect(document.body);
  for(const el of all('[placeholder],[aria-label],button[title],a[title]')){
    for (const key of ['aria-label','placeholder','title']) {
      const zh=el.getAttribute(key);
      if (zh && Object.hasOwn(labels,zh)) attrs.push([el,key,zh,labels[zh]]);
    }
  }
  const chapterLinks = 'aside a,.mobile-chapters a,.mobile-contents a,.chapter-nav a,.chapter-list a,.pager a,.page-links a,.chapter-pagination a,.reader-next a';
  for (const link of all(chapterLinks)){
    if(!link.hasAttribute('href') || link.origin!==location.origin)continue;
    const slug=link.pathname.split('/').pop().replace(/\.html$/, '');
    const title=records[slug]?.[0];
    if(!title)continue;
    const n=firstText($('strong',link)||link);
    if(!n)continue;
    const num=n.data.trim().match(/^\d{2}/)?.[0];
    const marker=n.data.includes('←')?'← ':'';
    save(n,marker+(num?num+' · ':'')+title+(n.data.includes('→')?' →':''));
  }
  const extra = [];
  function summary(title,action,href,cta) {
    const card=node('section','reading-task');
    card.lang='en';
    card.append(node('div','reading-title',title), node('p','',action));
    if(href && cta){
      const next=node('a','reading-next',cta+' →');
      next.setAttribute('href',href);card.append(next);
    }
    return card;
  }
  const home = node('a','reading-home');
  home.setAttribute('href',base+target);
  const tools=node('div','reading-tools');
  const bar=node('div','reading-bar');
  const language=node('button','reading-switch');
  language.type='button';
  bar.append(home,language);
  const source=node('span','reading-source','Original text and files in Chinese.');
  source.lang='en';
  const intro=note && !file.startsWith('stage-') && summary(...note);
  tools.append(bar);
  if(intro)tools.append(intro);
  tools.append(source);
  const parent=main;
  parent.prepend(tools);
  for (const article of all('article.prose,.reading-main .prose,.article,#reading,.prose .content')) article.lang='zh-CN';

  const stages={
  "studying": [
    "While you study",
    "Explore roles early and leave time for a work sample.",
    "Record your key dates",
    "Write down your course end date, graduation date and availability. Identify who can confirm any missing details.",
    "Pick two routes",
    "Compare staying, relocating and returning home. Choose a first option and a backup using dates, budget and requirements.",
    "Use your university network",
    "Check career services and employer events. Ask an alumnus about a specific task in your target role."
  ],
  "graduating": [
    "Before graduation",
    "Match recruiting deadlines to your documents and earliest start date.",
    "Put deadlines on a calendar",
    "Track university, employer and eligibility dates separately. Work backwards from the earliest confirmed deadline.",
    "Check each requirement",
    "Compare the graduation window, work requirements, location and start date. Treat anything unstated as an open question.",
    "Keep a submission record",
    "Tailor your materials to one listing, save the version you sent and its receipt, then schedule a follow-up."
  ],
  "graduated": [
    "After graduation",
    "Review your remaining time and decide when to change course.",
    "Revisit your constraints",
    "Check your current circumstances, budget, travel plans and the time you can devote to applications.",
    "Find the bottleneck",
    "Separate eligibility issues, unanswered applications, interviews and offer terms. Look for evidence before changing direction.",
    "Show what you did",
    "Describe coursework, research or personal projects accurately. Make your own contribution easy to identify."
  ],
  "returned": [
    "Returning to China",
    "Coordinate graduate hiring, degree documents and interviews across time zones.",
    "Check hiring windows",
    "Compare graduate and experienced roles. Confirm how each employer defines graduation dates and start requirements.",
    "Build one timeline",
    "Include travel, university paperwork, interview time zones and the first day you can start.",
    "Confirm the latest details",
    "Use the current employer notice and official document sources. Save a dated copy of each requirement."
  ]
};
  const selected=stages[file.replace('stage-','')];
  if(selected){
    const elements=all('.page-heading h1,.page-heading>p,.step h2,.step p');
    elements.forEach((el,i)=>save(firstText(el),selected[i]));
    const crumb=$('.breadcrumb');
    if(crumb && crumb.lastChild.nodeType===3)save(crumb.lastChild,'/ '+selected[0]);
    source.textContent='Each step links to a Chinese chapter with an English introduction.';
    if(intro)intro.remove();
  } else if(file.startsWith('region-') && note){
    save(firstText($('.page-heading h1')),note[0]);
    const crumb=$('.breadcrumb');
    if(crumb && crumb.lastChild.nodeType===3)save(crumb.lastChild,'/ '+note[0]);
  }

  for(const [n,text] of translated)edit(n,text);
  const show=()=>{
    tools.lang=english?'en':'zh-CN';
    home.textContent=english?'← Career map':'← 返回求职地图';
    language.lang=english?'zh-CN':'en';
    language.textContent=english?'中文':'EN · English';
    source.hidden=!english || !source.textContent;
    if(intro)intro.hidden=!english;
    for(const [n,zh,en] of words) {
      n.data=english?en:zh;
    }
    for(const [el,key,zh,en] of attrs)el.setAttribute(key,english?en:zh);
    for(const part of extra)part(english);
    for(const el of all('header,aside,nav,.mobile-chapters,.mobile-contents,.step,.page-heading,.page-head,.chapter-list,.reading-top,.reading-tools,.mobile-cta,.reader-next,.reading-banner,form:not([method="dialog"])'))el.lang=english?'en':'zh-CN';
    for(const el of all('a[download],a[href$=".pdf"],a[href$=".zip"],a[href$=".xlsx"],a[href$=".csv"],a[href$=".md"]')){
      if(!el.href || el.origin!==location.origin || el.classList.contains('reading-next') || el.closest('header') && el.textContent.includes('PDF') && !el.hasAttribute('download')) continue;
      const hint=$('.file-language',el);
      if(hint){hint.hidden=!english;continue;}
      const ext=el.pathname.toLowerCase();
      if(!/\.(pdf|zip|xlsx|csv|md)$/.test(ext)) continue;
      const info=node('span','file-language', /resume-en\.md/.test(ext)?'English':/source|src\.zip/.test(ext)?'Code + Chinese docs':/\.zip/.test(ext)?'Includes Chinese files':'Chinese');
      info.lang='en';info.hidden=!english;
      el.append(info);
    }
  };
  language.addEventListener('click',()=>{
    english=!english;
    try {
      localStorage.setItem(languageKey, english?'en':'zh');
      sessionStorage.setItem(languageKey+':visit',english?'en':'zh');
    } catch {}
    if(shared){
      const url=new URL(location.href);url.searchParams.delete('lang');history.replaceState(history.state,'',url);
    }
    show();
  });
  show();
})();
