import pathlib,json,hashlib
OUT=pathlib.Path(__file__).resolve().parent.parent
# CSS/JS are cached for a year, so every build stamps their URLs with a content hash.
V=lambda f:hashlib.md5((OUT/'assets'/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()[:10]  # line-ending neutral
VOICE_AGENT_ID='agent_4501m89wekzhe6ys4kedff6spmjn'   # ElevenLabs agent id (printed by tools/elevenlabs_agent.py); empty hides the voice button
WHATSAPP_NUMBER='15551847712'  # WhatsApp business number, digits only with country code (e.g. 91XXXXXXXXXX); empty hides the link
# Branch switch. True on skills-lab-v2-ai (numentis1.vercel.app): floating WhatsApp/call circles, AI voice and WhatsApp buttons.
# False on skills-lab-v2 (numentis.vercel.app, the client review site): none of them. Keep each branch's value when merging.
CONTACT_FEATURES=True
if not CONTACT_FEATURES: VOICE_AGENT_ID=WHATSAPP_NUMBER=''
# Phone line (skills-lab-v2-call / numentis2.vercel.app only). The number is answered by the ElevenLabs phone agent
# agent_3701mabpvttwe4qrx4tph8204ypr. E.164 with +, e.g. '+914954000000'. Empty = the number is not bought yet:
# the call buttons then open the call panel, which offers the in-browser call instead.
PHONE_LINE=True
PHONE_NUMBER=''
def fmt_phone(n):
    d=n.replace('+','')
    if d.startswith('91') and len(d)==12: return f'+91 {d[2:7]} {d[7:]}'
    if d.startswith('1') and len(d)==11: return f'+1 {d[1:4]} {d[4:7]} {d[7:]}'
    return n
FONTS="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..600&family=JetBrains+Mono:wght@400;500&family=Onest:wght@300..600&display=swap"

def head(title,desc,page):
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#FAFAF7">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/fraunces-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/onest.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={V('site.css')}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"></div>
{header(page)}
'''

def header(page):
    cur=lambda k:' aria-current="page"' if k==page else ''
    return f'''<header class="head">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Numentis Skills Lab, home"><img src="/assets/logo-skills-lab-horizontal-ink.svg" width="226" height="52" alt="Numentis Skills Lab"></a>
    <nav class="nav" aria-label="Main">
      <a href="/"{cur('home')}>Home</a>
      <a href="/programme"{cur('programme')}>The programme</a>
      <a href="/programme#admissions">Admissions</a>
      <a href="/programme#questions">Questions</a>
      <a class="btn btn--primary" href="#" data-counsel>Book counselling</a>
    </nav>
    <button class="burger" id="menuOpen" aria-label="Open menu" aria-expanded="false" aria-controls="menu"><i></i></button>
  </div>
</header>
<div class="menu dark" id="menu" aria-hidden="true">
  <div class="menu__top"><img src="/assets/logo-skills-lab-horizontal-white.svg" width="192" height="44" alt="Numentis Skills Lab"><button class="menu__x" id="menuX" aria-label="Close menu">&times;</button></div>
  <nav aria-label="Mobile">
    <a href="/">Home</a>
    <a href="/programme">The programme</a>
    <a href="/programme#admissions">Admissions</a>
    <a href="/programme#questions">Questions</a>
  </nav>
  <a class="btn btn--primary" href="#" data-counsel>Book counselling</a>
</div>
'''

DIALOG='''<dialog id="counsel" aria-labelledby="dlgT">
  <div class="dlg">
    <form novalidate data-endpoint="/api/lead">
      <div class="dlg__top"><div><p class="label">Counselling</p><h2 id="dlgT">Book a counselling <em>session.</em></h2></div><button type="button" class="x" data-close aria-label="Close">&times;</button></div>
      <p class="s">Leave your number and a counsellor will call or WhatsApp you, in English or Malayalam.</p>
      <div class="field"><label class="label" for="fullname">Your name</label><input id="fullname" name="fullname" autocomplete="name" required></div>
      <div class="field"><label class="label" for="mobile">Mobile number (WhatsApp)</label><input id="mobile" name="mobile" type="tel" inputmode="tel" autocomplete="tel" placeholder="Mobile number (WhatsApp), +91" required></div>
      <div class="field field--c"><input type="checkbox" id="consent" name="consent"><label for="consent">I agree that Numentis may contact me about this enquiry by phone, WhatsApp or email.</label></div>
      <p class="err" role="alert"></p>
      <button class="btn btn--primary" type="submit">Book counselling</button>
    </form>
    {TALK}
    <div class="done" hidden>
      <div class="dlg__top"><div><p class="label">Counselling</p><h2>Thank you.</h2></div><button type="button" class="x" data-close aria-label="Close">&times;</button></div>
      <p class="s">Preview: this form is not yet connected to the lead system, so nothing was sent.</p>
    </div>
  </div>
</dialog>
'''

def talk():
    b=[]
    if VOICE_AGENT_ID:b.append(f'<button type="button" class="btn btn--line" data-voice="{VOICE_AGENT_ID}">Talk to our AI assistant</button>')
    if WHATSAPP_NUMBER:b.append(f'<a class="btn btn--line" href="https://wa.me/{WHATSAPP_NUMBER}?text=Hi" target="_blank" rel="noopener">Chat on WhatsApp</a>')
    return f'<div class="talk">{"".join(b)}</div>' if b else ''
DIALOG=DIALOG.replace('{TALK}',talk())

ARR='<span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span>'
def call_dialog():
    if not PHONE_LINE: return ''
    if PHONE_NUMBER:
        num=f'''<p class="callnum"><a href="tel:{PHONE_NUMBER}">{fmt_phone(PHONE_NUMBER)}</a></p>
    <p class="s">Call from your phone. The Numentis AI assistant answers at any hour, in English, Malayalam, Hindi or Kannada, and can book your counselling session.</p>
    <a class="btn btn--primary" href="tel:{PHONE_NUMBER}">Call now {ARR}</a>'''
    else:
        num='''<p class="s">Our phone line is being set up. Until it is live, you can talk to the same AI assistant here in your browser, or leave your number for a call back.</p>'''
    voice=f'<button type="button" class="btn btn--line" data-voice="{VOICE_AGENT_ID}">Talk in your browser instead</button>' if VOICE_AGENT_ID else ''
    return f'''<dialog id="callDlg" class="dlg" aria-labelledby="callT">
  <div class="dlg__top"><div><p class="label">Call Numentis</p><h2 id="callT">Call us. <em>Any hour.</em></h2></div><button type="button" class="x" data-close aria-label="Close">&times;</button></div>
    {num}
    <div class="talk">{voice}<button type="button" class="btn btn--line" data-counsel>Ask for a call back</button></div>
</dialog>
'''

HERO_FORM='''<aside class="hform" id="enquire" aria-labelledby="hfT">
        <form novalidate data-endpoint="/api/lead" data-lead>
          <p class="label">Counselling</p>
          <h2 id="hfT">Book a counselling <em>session.</em></h2>
          <p class="s">Leave your number and a counsellor will call or WhatsApp you, in English or Malayalam.</p>
          <div class="field"><label class="label" for="h-name">Your name</label><input id="h-name" name="fullname" autocomplete="name" placeholder="Your name" required></div>
          <div class="field"><label class="label" for="h-mobile">Mobile number (WhatsApp)</label><input id="h-mobile" name="mobile" type="tel" inputmode="tel" autocomplete="tel" placeholder="Mobile (WhatsApp), +91" required></div>
          <div class="field field--c"><input type="checkbox" id="h-consent" name="consent"><label for="h-consent">I agree that Numentis may contact me about this enquiry by phone, WhatsApp or email.</label></div>
          <p class="err" role="alert"></p>
          <button class="btn btn--primary" type="submit">Book counselling <span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span></button>
        </form>
        <div class="done" hidden>
          <p class="label">Counselling</p>
          <h2>Thank you.</h2>
          <p class="s">A counsellor will call or WhatsApp you shortly, in English or Malayalam.</p>
        </div>
      </aside>'''

def footer():
    return '''<footer class="foot">
  <div class="wrap">
    <div class="foot__grid">
      <div class="foot__brand">
        <img src="/assets/logo-skills-lab-stacked-white.svg" width="220" height="116" alt="Numentis Skills Lab">
        <p class="tag">Where numbers <em>think.</em></p>
        <p class="about">A finance-led group for audit, strategy, technology and practical finance training.</p>
      </div>
      <div class="foot__biz">
        <p class="label" style="margin-bottom:8px">Businesses</p>
        <ul><li>Audit &amp; Advisory</li><li>Skills Lab</li><li>Strategy &amp; Finance</li></ul>
      </div>
      <div class="foot__reach">
        <p class="label" style="margin-bottom:8px">Visit or ask</p>
        <p>Classes in person in Calicut (Kozhikode).</p>
        <p>Counselling in English or Malayalam.</p>
        <a class="btn btn--primary" href="#" data-counsel>Book counselling</a>
      </div>
    </div>
    <div class="foot__base"><p class="label">&copy; 2026 Numentis Group</p><p class="label"><a href="/privacy">Privacy</a> &nbsp; numentis.in</p></div>
  </div>
</footer>
'''

def cta():
    return '''<section class="sec sec--cream cta">
  <div class="wrap cta__grid">
    <div data-r><p class="label">Counselling</p><h2>Book a counselling <em>session.</em></h2></div>
    <div data-r style="--d:1"><p class="lead">Leave your number and a counsellor will call or WhatsApp you, in English or Malayalam.</p><a class="btn btn--primary" href="#" data-counsel>Book counselling <span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span></a>'''+talk()+'''</div>
  </div>
</section>
'''

WA_SVG='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 0 1-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 0 1-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 0 1 2.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0 0 12.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 0 0 5.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 0 0-3.48-8.413z"/></svg>'
CALL_SVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'

def dock():
    if not CONTACT_FEATURES: return ''
    if WHATSAPP_NUMBER:
        wa=f'<a class="dock__b" href="https://wa.me/{WHATSAPP_NUMBER}?text=Hi" target="_blank" rel="noopener" aria-label="Chat on WhatsApp" title="Chat on WhatsApp">{WA_SVG}</a>'
    else:
        wa=f'<button type="button" class="dock__b" data-counsel aria-label="Ask a counsellor to WhatsApp you" title="Ask a counsellor to WhatsApp you">{WA_SVG}</button>'
    if PHONE_LINE:
        href=f'tel:{PHONE_NUMBER}' if PHONE_NUMBER else '#'
        call=f'<a class="dock__b" href="{href}" data-call aria-label="Call Numentis, answered by AI" title="Call Numentis">{CALL_SVG}</a>'
    elif VOICE_AGENT_ID:
        call=f'<button type="button" class="dock__b" data-voice="{VOICE_AGENT_ID}" aria-label="Talk to our AI assistant" title="Talk to our AI assistant">{CALL_SVG}</button>'
    else:
        call=f'<button type="button" class="dock__b" data-counsel aria-label="Request a call back" title="Request a call back">{CALL_SVG}</button>'
    return f'<div class="dock" role="group" aria-label="Contact">{wa}{call}</div>\n'

SCRIPT=dock()+call_dialog()+f'<script src="/assets/site.js?v={V("site.js")}" defer></script>\n</body>\n</html>\n'

TOOLS=['TallyPrime','Zoho Books','ERP','Excel','Power BI','GST','TDS','Payroll','PF','ESI']
tick=''.join(f'<span>{t}</span>' for t in TOOLS*2)

def stats(cls=''):
    return '''<div class="stats">
      <div><p class="label">Duration</p><span class="metric" data-count="4" data-suf=" months">4 months</span></div>
      <div><p class="label">Modules</p><span class="metric" data-count="6">6</span></div>
      <div><p class="label">Format</p><span class="metric sm">In person, Calicut</span></div>
      <div><p class="label">Fee from</p><span class="metric" data-count="40000" data-pre="₹">₹40,000</span></div>
    </div>
    <p class="stats__note">₹50,000, or ₹40,000 if you pay the full fee at once. Instalments are available.</p>'''


def phone_sec():
    if not PHONE_LINE: return ''
    shown=fmt_phone(PHONE_NUMBER) if PHONE_NUMBER else 'Numentis Skills Lab'
    href=f'tel:{PHONE_NUMBER}' if PHONE_NUMBER else '#'
    return f'''<section class="sec phl dark" id="call" aria-labelledby="phlH">
  <div class="wrap phl__grid">
    <div>
      <p class="label" data-r>Call any time</p>
      <h2 id="phlH" data-r>Call us at 9 pm. <em>Someone answers.</em></h2>
      <p class="lead" data-r>Our phone line is answered by the Numentis AI assistant, day and night. It knows the programme, speaks your language, and books your counselling session while you are on the call.</p>
      <ol class="phl__steps">
        <li data-r><span class="n">01</span><div><h3>Answers every call</h3><p>Evenings, Sundays and holidays. No voicemail, no waiting.</p></div></li>
        <li data-r style="--d:1"><span class="n">02</span><div><h3>Speaks your language</h3><p>English, Malayalam, Hindi or Kannada. It hears which one you speak.</p></div></li>
        <li data-r style="--d:2"><span class="n">03</span><div><h3>Books your counselling</h3><p>It takes your name, uses the number you call from, and a counsellor calls you back.</p></div></li>
      </ol>
      <div class="phl__act" data-r><a class="btn btn--primary" href="{href}" data-call>Call Numentis {ARR}</a>'''+(f'<button type="button" class="btn btn--line" data-voice="{VOICE_AGENT_ID}">Talk in your browser</button>' if VOICE_AGENT_ID else '')+f'''</div>
    </div>
    <div class="phl__card" data-r style="--d:1" aria-hidden="true">
      <p class="label">Incoming call</p>
      <p class="phl__who">{shown}</p>
      <p class="phl__time" data-clock>9:04 pm</p>
      <div class="phl__wave"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
      <p class="phl__tag label">Answered by AI</p>
      <div class="phl__tx">
        <p class="c">Hi, what is the fee for the course?</p>
        <p class="a">The fee is fifty thousand rupees, or forty thousand if you pay in full. Shall I book a counselling call for you?</p>
      </div>
    </div>
  </div>
</section>
'''

home=head('Numentis Skills Lab | From degree to desk.','Practical accounts training for commerce graduates. Four months of the work an accounts office expects from day one. In person in Calicut.','home')
home+=f'''<main id="main">
<section class="hero dark">
  <div class="hero__ruled"></div><div class="hero__grain"></div><div class="hero__lit" aria-hidden="true"><i></i></div>
  <div class="wrap">
    <div class="hero__eyebrow" data-in="1"><p class="label">Numentis Skills Lab</p><p class="label">Calicut</p></div>
    <div class="hero__grid">
      <div class="hero__main">
        <h1 aria-label="From degree to desk."><span class="ln" aria-hidden="true"><span>From degree</span></span><span class="ln" aria-hidden="true"><span><em>to desk.</em></span></span></h1>
        <div class="hero__row">
          <p class="hero__lead" data-in="2">Practical accounts training for commerce graduates. Four months of the work an accounts office expects from day one.</p>
          <div class="hero__sub">
            <div class="hero__act"><a class="btn btn--line" href="#programme">See the programme <span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span></a></div>
            <p class="label hero__note">In person in Calicut — Batch dates will be announced soon.</p>
          </div>
        </div>
      </div>
      {HERO_FORM}
    </div>
  </div>
  <div class="ticker" aria-hidden="true"><div class="ticker__track">{tick}</div></div>
</section>

<section class="sec trust" aria-labelledby="trustL">
  <div class="wrap">
    <p class="label" id="trustL" data-r>Why Skills Lab</p>
    <p class="trust__t" data-r>Part of Numentis, a finance-led group for audit, strategy, technology and practical finance training.</p>
    <ul class="trust__l">
      <li data-r>Taught by practitioners, people who do this work</li>
      <li data-r style="--d:1">Curriculum built with the companies that hire accountants</li>
      <li data-r style="--d:2">Real invoices, bills and returns in TallyPrime, Zoho Books and Excel</li>
    </ul>
  </div>
</section>

<section class="sec sec--cream prog" id="programme">
  <div class="wrap">
    <div class="prog__top">
      <div data-r><p class="label">Basic Level</p><h2>The Accounts Executive <em>programme.</em></h2></div>
      <div data-r style="--d:1">
        <p class="prog__sub">Six modules that follow money through a business: sales, purchases, books, banks, compliance and reporting, then a capstone and interview preparation.</p>
        <a class="btn btn--primary prog__go" href="/programme">Full programme details <span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span></a>
      </div>
    </div>
{stats()}
  </div>
</section>

{phone_sec()}
<section class="sec who">
  <div class="wrap">
    <p class="label" data-r>Who it is for</p>
    <h2 class="who__h" data-r>If you studied commerce, <em>start here.</em></h2>
    <ul class="rows">
      <li data-r><span class="n">01</span><h3>Final-year commerce students</h3></li>
      <li data-r style="--d:1"><span class="n">02</span><h3>Fresh B.Com, M.Com, BBA and MBA graduates</h3></li>
      <li data-r style="--d:2"><span class="n">03</span><h3>Junior accountants in their first two years at work</h3></li>
    </ul>
  </div>
</section>

{cta()}
</main>
{footer()}
{DIALOG}
{SCRIPT}'''

MODS=[('Foundation and order-to-cash','Accounting as it is practised in an office: documents, entries and controls. Then the sales side: quotations, invoices, receivables, customer ledgers and collections.'),
('Procure-to-pay and inventory','Purchase orders, goods receipt, vendor bills, payables and payments, with stock records kept in step.'),
('Record-to-report and banking','From journals and ledgers to the trial balance and financial statements. Bank reconciliations, and the paperwork behind letters of credit and bank guarantees.'),
('Statutory compliance: TDS, GST, payroll','GST and TDS returns prepared under faculty supervision. Payroll with PF and ESI workings.'),
('Advanced tools: TallyPrime, ERP, Power BI','The same work done in the software offices use: TallyPrime, Zoho Books and ERP workflows, Excel for checks, and Power BI for reports.'),
('Capstone, interview preparation and graduation','A capstone that brings the five modules together, preparation for interviews, and graduation with the completion certificate.')]
TEACH=[('Taught by practitioners','People who do this work, not only teach it.'),('Built with hiring organisations','The curriculum was developed with the companies that hire accountants.'),('Real documents, real software','Invoices, bills, bank statements and returns, in TallyPrime, Zoho Books, Excel and Power BI.'),('Supervised compliance work','GST and TDS returns prepared under faculty supervision.'),('In person, in Calicut','Practical work needs a classroom and a teacher beside you.')]
FAQ=[('Who is the programme for?','Final-year commerce students, fresh B.Com, M.Com, BBA and MBA graduates, and junior accountants in their first two years at work. A counselling session confirms whether it fits you.'),
('How long is it, and where are classes held?','Four months, in six modules. Classes are in person, in our classroom in Calicut (Kozhikode).'),
('What does it cost?','The fee is ₹50,000. If you pay the full fee at once, it is ₹40,000. Instalment plans are explained at counselling.'),
('When does the next batch start?','Batch dates will be announced soon. Book a counselling session and we will tell you as soon as they are fixed.')]

prog=head('The Accounts Executive programme | Numentis Skills Lab','Six modules that follow money through a business, taught in person in Calicut. Four months. Fee ₹50,000.','programme')
prog+=f'''<main id="main">
<section class="phero">
  <div class="wrap">
    <p class="label">Basic Level</p>
    <h1 aria-label="The Accounts Executive programme."><span class="ln" aria-hidden="true"><span>The Accounts</span></span><span class="ln" aria-hidden="true"><span>Executive <em>programme.</em></span></span></h1>
    <p class="phero__lead" data-r>Six modules that follow money through a business: sales, purchases, books, banks, compliance and reporting, then a capstone and interview preparation.</p>
    <a class="btn btn--primary" href="#" data-counsel>Book counselling <span class="arr" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></span></a>
{stats()}
  </div>
</section>

<section class="sec sec--cream mods">
  <div class="wrap">
    <p class="label" data-r>Basic Level</p>
    <h2 data-r>The six <em>modules.</em></h2>
    <div class="stack">
{''.join(f'<article class="card" style="--k:{i}"><div><p class="label">Module</p><span class="metric">{i+1:02d}</span></div><div><h3>{t}</h3><p>{p}</p></div></article>' for i,(t,p) in enumerate(MODS))}
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <p class="label" data-r>Skills Lab</p>
    <h2 data-r style="font-size:clamp(2.2rem,5vw,4.4rem);margin-top:22px">How we <em>teach.</em></h2>
    <ul class="teach" style="margin-top:clamp(36px,5vw,64px)">
{''.join(f'<li data-r><h3>{t}</h3><p>{p}</p></li>' for t,p in TEACH)}
    </ul>
  </div>
</section>

<section class="sec sec--cream">
  <div class="wrap two">
    <div data-r><p class="label">Career readiness</p><h2>Ready for the interview, <em>and the first week.</em></h2></div>
    <div data-r style="--d:1">
      <ul class="ticks"><li>Interview preparation in the last module, including the practical questions employers ask</li><li>Guidance on where to apply and how to present the work you have done</li><li>A Numentis Skills Lab certificate of completion</li></ul>
      <div class="note"><p class="label">A note</p><p>We prepare you for interviews and guide your job search. We do not promise placement, interviews or salaries.</p></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <p class="label" data-r>Fees</p>
    <h2 data-r style="font-size:clamp(2.2rem,5vw,4.4rem);margin-top:22px">What does it <em>cost?</em></h2>
    <div class="fees" data-r>
      <div><p class="label">Fee</p><span class="metric" data-count="50000" data-pre="₹">₹50,000</span></div>
      <div><p class="label">If you pay the full fee at once</p><span class="metric" data-count="40000" data-pre="₹">₹40,000</span></div>
    </div>
    <p class="fees__note" data-r>Instalment plans are explained at counselling.</p>
  </div>
</section>

<section class="sec sec--cream" id="questions">
  <div class="wrap">
    <p class="label" data-r>Questions</p>
    <h2 data-r style="font-size:clamp(2.2rem,5vw,4.4rem);margin-top:22px">Before you <em>ask.</em></h2>
    <div class="faq" data-r>
{''.join(f'<details><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for q,a in FAQ)}
    </div>
  </div>
</section>

<section class="sec steps" id="admissions">
  <div class="wrap">
    <p class="label" data-r>Admissions</p>
    <h2 data-r>Three steps <em>to a seat.</em></h2>
    <p class="steps__intro" data-r>Batch dates will be announced soon. Seats are limited, so counselling comes first.</p>
    <div class="steps__grid">
      <div class="steps__line"><i></i></div>
      <div class="step"><span class="metric">01</span><h3>Talk to a counsellor</h3><p>In English or Malayalam, by phone, WhatsApp or in person. We check the programme fits you.</p></div>
      <div class="step"><span class="metric">02</span><h3>Choose how to pay</h3><p>₹50,000, or ₹40,000 if you pay in full at once. Instalments are available.</p></div>
      <div class="step"><span class="metric">03</span><h3>Confirm your seat</h3><p>Apply, confirm your seat, and join the batch when it starts.</p></div>
    </div>
  </div>
</section>

{cta()}
</main>
{footer()}
{DIALOG}
{SCRIPT}'''

PRIV=[('Who we are','This notice covers Numentis Group and its businesses: Numentis Audit &amp; Advisory, Numentis Next, Numentis Skills Lab and Numentis Strategy &amp; Finance ("Numentis", "we").'),
('What we collect','What you give us in a form, chat, call or message: your name, mobile number, the course you are asking about, your stage of study or work, your preferred language and your message. We also record which page and advertisement brought you to us, and the date and time of the consent you gave.'),
('Why we use it','To answer your enquiry, arrange counselling, process an admission and send the messages you agreed to. We do not sell your data, and we do not use it for any other purpose without asking you.'),
('AI assistants','Some replies on WhatsApp and some calls started from this website are handled by an AI assistant, which says so at the start. You can ask for a human counsellor at any time.'),
('Who else handles it','Service providers who run our website, lead records, WhatsApp, AI assistant and telephone systems handle your data for us, only on our instructions.'),
('How long we keep it','Enquiries that do not lead to an admission are deleted after 24 months. Student records are kept for as long as the law requires.'),
('Your rights','You can ask to see, correct or delete your data, withdraw your consent at any time, raise a grievance, and nominate someone to act for you. Withdrawing consent stops future contact; it does not undo contact already made.'),
('Cookies','This website sets no analytics or advertising cookies.'),
('Contact','A privacy contact will be published here soon. Until then, ask a counsellor and they will pass your request on.')]
priv=head('Privacy notice | Numentis Skills Lab','How Numentis uses the details you share in forms, WhatsApp chats and calls.','privacy')
priv+=f'''<main id="main">
<section class="phero">
  <div class="wrap">
    <p class="label">Privacy notice</p>
    <h1 aria-label="Your data, used only as you agree."><span class="ln" aria-hidden="true"><span>Your data, used only</span></span><span class="ln" aria-hidden="true"><span>as you <em>agree.</em></span></span></h1>
  </div>
</section>
<section class="sec legal">
  <div class="wrap">
{''.join(f'<div class="legal__row"><h2>{t}</h2><p>{p}</p></div>' for t,p in PRIV)}
  </div>
</section>
</main>
{footer()}
{DIALOG}
{SCRIPT}'''

import re
def rs(h):
    parts=re.split(r'(<[^>]+>)',h);o=[]
    for p_ in parts:
        o.append(p_ if p_.startswith('<') else p_.replace('₹','<span class="rs">₹</span>'))
    return ''.join(o)
home=rs(home);prog=rs(prog);priv=rs(priv)
W=dict(encoding='utf-8',newline='\n')
(OUT/'index.html').write_text(home,**W)
(OUT/'programme.html').write_text(prog,**W)
(OUT/'privacy.html').write_text(priv,**W)
YEAR=[{'key':'Cache-Control','value':'public, max-age=31536000, immutable'}]
(OUT/'vercel.json').write_text(json.dumps({
    'cleanUrls':True,
    'rewrites':[{'source':'/book','destination':'/'}],
    # Fonts: rename the file if a font ever changes. CSS/JS URLs carry ?v=<hash>.
    'headers':[
        {'source':'/assets/fonts/(.*)','headers':YEAR},
        {'source':r'/assets/(.*)\.(css|js)','headers':YEAR},
        {'source':r'/assets/(.*)\.(svg|png)','headers':[{'key':'Cache-Control','value':'public, max-age=86400, stale-while-revalidate=604800'}]},
    ]},indent=2)+'\n',**W)
kb=(OUT/'docs'/'knowledge-base.md').read_text(encoding='utf-8')
(OUT/'api'/'_kb.mjs').write_text('// Generated by tools/build_v2.py from docs/knowledge-base.md. Edit that file, not this one.\nexport const KB = '+json.dumps(kb,ensure_ascii=False)+';\n',**W)
print('built',len(home),len(prog))
