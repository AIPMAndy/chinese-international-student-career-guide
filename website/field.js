(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const all = s => [...document.querySelectorAll(s)];
  const bar = $('#deskbar'), drawer = $('.drawer'), nav = $('#deskbar nav');
  const locale = $('[data-locale]'), key = 'chinese-international-student-career-guide:locale';
  const params = new URLSearchParams(location.search);
  let pref;
  try { pref = sessionStorage.getItem(key+':visit') || localStorage.getItem(key); } catch {}
  let en = (['zh','en'].includes(params.get('lang')) ? params.get('lang') :
    pref || (/^zh/i.test(navigator.language) ? 'zh' : 'en')) === 'en';
  const t = (zh,english) => en ? english : zh;
  const lexicon = {
  "主导航": "Navigation",
  "菜单": "Menu",
  "选择国家或地区": "Choose a country or region",
  "阿联酋": "UAE",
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
  "美国": "United States",
  "回国求职": "Returning to China",
  "墨西哥": "Mexico",
  "哥斯达黎加": "Costa Rica",
  "丹麦": "Denmark",
  "挪威": "Norway",
  "意大利": "Italy",
  "西班牙": "Spain",
  "葡萄牙": "Portugal",
  "比利时": "Belgium",
  "奥地利": "Austria",
  "波兰": "Poland",
  "捷克": "Czechia",
  "泰国": "Thailand",
  "越南": "Vietnam",
  "印度尼西亚": "Indonesia",
  "菲律宾": "Philippines",
  "印度": "India",
  "沙特阿拉伯": "Saudi Arabia",
  "卡塔尔": "Qatar",
  "斐济": "Fiji",
  "巴布亚新几内亚": "Papua New Guinea",
  "每个地区，分别判断": "Compare destinations.",
  "覆盖北美、欧洲、亚洲、大洋洲的部分国家与地区及回国。非洲、南美洲不在本册范围。": "Selected markets in North America, Europe, Asia and Oceania, plus returning to China. Africa and South America are outside this edition.",
  "搜索国家或地区": "Search markets",
  "搜索国家、地区或关键词": "Search by country, region or keyword",
  "按大区筛选": "Filter by region",
  "所有大区": "All regions",
  "北美": "North America",
  "欧洲": "Europe",
  "亚洲": "Asia",
  "大洋洲": "Oceania",
  "回国": "Return to China",
  "按核验状态筛选": "Filter by coverage",
  "全部核验状态": "All coverage levels",
  "已核验基础路径": "Basic route reviewed",
  "待补充或部分核验": "More research needed",
  "清空地区搜索和筛选": "Clear destination search and filters",
  "清空筛选": "Clear filters",
  "当前显示 41 个国家或地区。": "Showing 41 locations.",
  "PGWP基本资格与项目分支；语言与CIP专业领域规则": "PGWP pathways, language requirements and subject codes",
  "F-1实习与工作授权基础区别；MIT官方招聘周期与资源示例": "F-1 internship and work authorization, plus MIT recruiting resources",
  "尚未核验。查看待核验项目与补充方法；不能套用邻国规则。": "Coverage pending. Check missing information for this location directly.",
  "待补充": "Pending",
  "瑞士学历毕业生6个月安排；苏黎世州材料和雇主申请职责": "Graduate pathways in Switzerland and employer documentation in Zurich",
  "德国毕业后18个月求职居留基础；官方招聘入口与材料习惯": "Post-study pathways, recruitment and application materials",
  "求职许可最长2年及申请地点；暑期岗位窗口示例": "Job search permits and summer recruitment windows",
  "法国毕业后求职居留入口；部分离境毕业生回法路线": "Graduate pathways and returning to France",
  "Stamp 1G学历分层与阶段期限；Critical Skills基础核验项": "Stamp 1G and Critical Skills routes",
  "orientation year境内外学历分支；排名组合与学历评估要求": "Orientation year and qualification assessment",
  "本硕与博士不同求职期限；境外学历独立求职路线入口": "Graduate routes and foreign degrees",
  "Graduate visa 2027期限变化；Skilled Worker基本核验项": "Graduate and Skilled Worker routes",
  "Jobseeker visit visa 基本入口和条件；访问资格不能替代工作许可": "Job search visits and eligibility",
  "IANG 适用范围与近期/非近期毕业生分类；学校招聘资源与网申流程示例": "IANG routes, university resources and applications",
  "JASSO 2027 求职日程与九月毕业入社衔接；履历书和 Entry Sheet 流程": "JASSO calendar, autumn graduates and applications",
  "法务部 D-10 制度改进及实施日；旧政府介绍页与新规的版本冲突": "D-10 changes and conflicting dates in older sources",
  "外地雇员聘用许可和逗留许可基本顺序；非本地学生无薪活动亦须核验许可": "Employment and stay permissions, including unpaid activity",
  "Graduate Pass 准许领域兼职边界；中国公民当前政策延伸至2026-12-31": "Graduate Pass conditions and policy dates",
  "本地 IHL 毕业生 LTVP 与工作准证区别；EP/COMPASS 及 S Pass 的基本核验框架": "Local graduates, LTVP and work passes",
  "大陆学生在读工作与毕业留台就业的身份边界；与侨外生工作制度的区别": "Student and graduate employment categories",
  "485 Post-Higher Education Work 基本条件核验；VEVO 当前生效签证查询": "Subclass 485 routes",
  "PSWV 学位与非学位资格的区别；工作范围与期限需按条件判断": "Degree and non-degree PSWV pathways",
  "学历认证官方指南；毕业日期与雇主招聘类别分开核验": "Degree recognition, graduation dates and hiring categories",
  "没有符合筛选条件的地区。可以清空关键词，或查看覆盖缺口。": "No locations match. Clear the search or check coverage gaps.",
  "“已核验基础路径”仅说明本版核对了所列官方资料。学校流程、雇主要求和个人资格仍需分别确认。": "Reviewed means the guide checked selected official sources. Confirm your own eligibility with the school and employer.",
  "查看具体覆盖缺口 →": "See coverage gaps →",
  "从选择路线，到拿到结果": "From a shortlist to an offer",
  "打开完整目录 →": "All chapters →",
  "从你现在的位置开始": "Start at your current stage",
  "留当地、去第三地，还是回国": "Stay, relocate or return to China",
  "把四个时钟放进一张时间表": "Put four deadlines on one calendar",
  "逐行读招聘原文，先过资格关": "Read the eligibility criteria",
  "选岗位：从能力证据到目标清单": "Choose target roles from your evidence",
  "用好学校、校友、官网与招聘活动": "Use university, alumni and employer resources",
  "中英文材料：一套事实，多种表达": "Bilingual applications from the same facts",
  "投递、跟进与卡点诊断": "Apply, follow up and diagnose gaps",
  "面试：把经历讲清，把条件问清": "Explain your experience and ask questions",
  "比较 Offer：先可入职，再比较价值": "Compare offers and start dates",
  "四类常见障碍，逐个拆解": "Tackle four common obstacles",
  "回国衔接：招聘、学历材料与到岗": "Returning to China, degrees and start dates",
  "AI辅助：整理、练习、检查": "Organize, rehearse and review with AI",
  "30天行动计划与验收": "A 30-day plan with milestones",
  "怎样使用来源、更新与咨询": "Sources, updates and coaching",
  "地区覆盖缺口与补充方法": "Coverage gaps by region",
  "每一步，都要留下": "Make every step",
  "可以核对的产出。": "easy to check.",
  "准备什么、具体怎么做、得到什么、如何验收、卡住怎么办，按同一套结构往前走。": "See what to prepare, what to produce and how to recover from a setback.",
  "选一个阶段入口，完成事实卡。": "Choose a stage and list key facts.",
  "选择具体地区，核验身份与窗口。": "Check dates and eligibility for your destination.",
  "下载模板，开始真实投递与复盘。": "Use templates to apply and review results.",
  "本册负责通用路线。申请具体岗位可继续阅读三个独立专题：": "Explore the role guides for ",
  "产品岗位": "product management",
  "AI 技术岗位": "AI engineering",
  "商科岗位": "business careers",
  "；各地区资格仍须按官方来源核验。": ". Verify local requirements against current official sources.",
  "完整资料，免费带走": "Free resources",
  "全部下载与源文件 →": "All downloads and source files →",
  "PDF / 完整读本": "PDF / GUIDE",
  "带着走的求职攻略": "A guide to take with you",
  "适合阅读和打印。包含地区导航、行动表、来源与版本日期。": "Printable chapters, maps, action sheets, sources and dates.",
  "免费下载 PDF": "Get the PDF",
  "可以直接填写的工具": "Fill-in tools",
  "路线、日历、资格、材料、联系、申请、面试和Offer，配中英文文字模板。": "Plan timelines, applications, outreach and interviews. Includes bilingual examples.",
  "下载工作簿": "Get the workbook",
  "模板包与全部源文件": "Templates and source files",
  "正文与生成源可编辑。免费资源完整开放，无需先加微信。": "Editable text and source files, freely available.",
  "查看全部文件": "View all files",
  "AI酋长Andy": "Andy",
  "流量 AI 联合创始人、星觉 AI 创始人。提供求职咨询、求职陪跑和 AI 相关服务。上述背景由作者提供。": "Founder of Xingjue AI. Career coaching and application reviews.",
  "星觉科技 · 北京。需要个人路线诊断时，先整理毕业日期、当前条件、目标地区和两条真实岗位。咨询从具体问题开始，不承诺录用、薪资或身份资格。": "Beijing · Include graduation dates, constraints and target roles.",
  "微信": "WeChat",
  "复制": "Copy",
  "公众号": "Official account",
  "个人官网 ↗": "Personal site ↗",
  "公司官网 ↗": "Company site ↗",
  "免费内容完整开放，无需购买服务。公开版本不使用未经核实和授权的学校、客户、Offer、薪资或成功率案例。": "All materials are free. Coaching is optional and offers no hiring guarantee.",
  "© 2026 AI酋长Andy · 2026-11-13": "© 2026 Andy · Nov 13, 2026",
  "覆盖范围与缺口": "Coverage",
  "源文件与模板": "Files and templates",
  "GitHub 开源仓库": "GitHub repository",
  "咨询与陪跑": "Coaching",
  "个人官网": "Personal site",
  "公司官网": "Company site",
  "关于作者": "About Andy"
};
  const title = document.title;
  const fileLabels = {
  "Get the PDF": "Chinese PDF",
  "Get the workbook": "Chinese workbook",
  "Get the workbook and PDF": "Workbook and PDF (Chinese)"
};
  const texts = [], attrs = [];
  const walker = document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  while(walker.nextNode()){
    const node = walker.currentNode, el = node.parentElement, cn = node.data.trim();
    if(!cn || el.closest('script,style,[data-source-text]')) continue;
    const label = el.dataset.en || lexicon[cn];
    const value = Object.hasOwn(fileLabels,label) ? fileLabels[label] : label;
    if(value) texts.push([node,node.data,node.data.replace(cn,()=>value)]);
  }
  for(const el of all('[aria-label],[placeholder],[title]')){
    for(const name of ['aria-label','placeholder','title']){
      const cn = el.getAttribute(name);
      if(cn && lexicon[cn]) attrs.push([el,name,cn,lexicon[cn]]);
    }
  }
  function translate(){
    document.documentElement.lang = t('zh-CN','en');
    try { sessionStorage.setItem(key+':visit', t('zh','en')); } catch {}
    if($('.front')) document.title=t(title,'Career Atlas · Andy');
    for(const [node,zh,english] of texts) node.data=t(zh,english);
    for(const [el,name,zh,english] of attrs) el.setAttribute(name,t(zh,english));
    locale.textContent=t('EN','中文');
    locale.lang=t('en','zh-CN');
    locale.setAttribute('aria-label',t('EN · English','中文'));
    nav.setAttribute('aria-label',t('主导航','Navigation'));
    drawer.setAttribute('aria-label',nav.classList.contains('shown')?t('关闭菜单','Close menu'):t('菜单','Menu'));
    for(const el of all('.wechat[data-id]')) el.setAttribute('aria-label',t('微信 AIPMAndy，点击复制','WeChat AIPMAndy, copy ID'));
    const resetFilter = $('[data-region-reset]');
    if(resetFilter) resetFilter.setAttribute('aria-label', t('清空筛选和地区搜索','Clear filters and destination search'));
    document.dispatchEvent(new Event('guide-language'));
  }
  function toggle(open){
    nav.classList.toggle('shown',open);
    drawer.setAttribute('aria-expanded',String(open));
    drawer.setAttribute('aria-label',open?t('关闭菜单','Close menu'):t('菜单','Menu'));
    drawer.querySelector('path').setAttribute('d',open?'M3 3L17 17M17 3L3 17':'M1 6h18M1 14h18');
  }
  // Keep the drawer and its links adjacent in the keyboard order on small screens.
  const smallScreen=matchMedia('(max-width:1080px)');
  const controls=drawer.parentElement;
  function menuPosition(){
    const inMenu=nav.contains(document.activeElement);
    if(smallScreen.matches) controls.after(nav);
    else controls.before(nav);
    toggle(false);
    if(inMenu)(smallScreen.matches ? drawer : nav.querySelector('a')).focus();
  }
  smallScreen.addEventListener('change',menuPosition);
  menuPosition();
  drawer.addEventListener('click',()=>toggle(!nav.classList.contains('shown')));
  nav.addEventListener('click',()=>toggle(false));
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && nav.classList.contains('shown')){toggle(false);drawer.focus();}
  });
  for(const evt of ['focusin','pointerdown']) document.addEventListener(evt,e=>{
    if(!bar.contains(e.target)) toggle(false);
  });
  locale.addEventListener('click',()=>{
    en=!en;
    try { localStorage.setItem(key,t('zh','en')); } catch {}
    if(params.has('lang')){
      const url=new URL(location.href);
      url.searchParams.delete('lang');
      try { history.replaceState(null,'',url); } catch {}
    }
    translate();
  });
  let timeout;
  async function copy(value,message){
    try {
      await navigator.clipboard.writeText(value);
      const line=$('#notice-line');
      line.textContent=message;
      clearTimeout(timeout);
      timeout=setTimeout(()=>{line.textContent='';},2700);
    } catch {
      const modal=$('#manual'), input=modal.querySelector('input');
      modal.querySelector('span').textContent=t('请长按或选中后手动复制','Select the text and copy it manually');
      input.value=value;
      modal.showModal(); input.focus(); input.select();
    }
  }
  for(const btn of all('[data-id]')) btn.addEventListener('click',()=>copy('AIPMAndy',t('已复制微信号 AIPMAndy','Copied WeChat ID AIPMAndy')));
  const shareState = {};
  for(const btn of all('[data-pass]')) btn.addEventListener('click',()=>{
    const url=new URL('chinese-international-student-career-guide/', 'https://aipmandy.github.io/');
    for(const [k,v] of Object.entries(shareState)) if(v) url.searchParams.set(k,v);
    url.searchParams.set('lang',t('zh','en'));
    copy(url.href,t('已复制当前选择的链接','Link to this selection copied'));
  });
  translate();
    if(!$(".front")) return;
  const switches=all('[data-pick]');
  function switchTo(key){
    const active=switches.find(b=>b.dataset.pick===key)||switches[0];
    for(const b of switches) b.setAttribute('aria-pressed',String(b===active));
    for(const p of all('[data-panel]')) p.hidden=p.dataset.panel!==active.dataset.pick;
    shareState.stage=active.dataset.pick;
    $('.front').dataset.current=active.dataset.pick;
  }
  for(const b of switches) b.addEventListener('click',()=>switchTo(b.dataset.pick));
  switchTo(params.get("stage"));
  const place=$('#place'), dest=$('#place-go'), flag=$('#coverage-flag');
  if([...place.options].some(o=>o.value===params.get('place'))) place.value=params.get('place');
  function locate(){
    const opt=place.selectedOptions[0];
    const ready=opt.dataset.ready==='1';
    dest.href=opt.dataset.url || '#regions';
    dest.textContent=(!place.value?t('比较所有地区','Browse all regions'):ready?t('打开地区指南','Open regional guide'):t('查看待补内容','Review coverage gaps'))+' ↗';
    flag.textContent=place.value&&!ready?t('该地区暂缺完整指南，请先核对资料缺口。','Partial coverage. Review what is missing first.'):t('政策以官方最新信息为准。','Check current official sources. Chapters in Chinese.');
    shareState.place=place.value;
  }
  place.addEventListener('change',locate);
  document.addEventListener('guide-language',()=>{
    locate();
    $('[data-region-query]').dispatchEvent(new Event('input'));
  });
  locate();
  $('[data-region-query]').dispatchEvent(new Event('input'));

})();
