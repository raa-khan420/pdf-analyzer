"""
PDF Analyzer - Single File Flask App
Run: python app.py
Visit: http://localhost:5000
No templates folder needed!
"""

from flask import Flask, request, jsonify, render_template_string
from groq import Groq
import PyPDF2
import io

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# ─────────────────────────────────────────────
#  FULL HTML / CSS / JS  (embedded in Python)
# ─────────────────────────────────────────────
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PDF Analyzer — Ask Questions About Any Document</title>
<link href="https://fonts.googleapis.com/css2?family=Clash+Display:wght@500;600;700&family=Cabinet+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root {
  --bg:      #07070f;
  --s1:      #0e0e1a;
  --s2:      #13131f;
  --border:  rgba(255,255,255,0.07);
  --text:    #e4e2f0;
  --muted:   #55536a;
  --accent:  #7c5cfc;
  --accent2: #06b6d4;
  --accent3: #f59e0b;
  --green:   #10b981;
  --red:     #ef4444;
  --r:       14px;
  --rsm:     10px;
}

*, *::before, *::after { margin:0; padding:0; box-sizing:border-box; }

body {
  font-family: 'Cabinet Grotesk', sans-serif;
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
  overflow-x: hidden;
}

body::before {
  content:''; position:fixed; inset:0; z-index:0; pointer-events:none;
  background:
    radial-gradient(ellipse 70% 45% at 15% 0%,  rgba(124,92,252,.10) 0%, transparent 65%),
    radial-gradient(ellipse 55% 40% at 85% 100%, rgba(6,182,212,.07)  0%, transparent 65%),
    radial-gradient(ellipse 40% 30% at 50% 50%,  rgba(124,92,252,.04) 0%, transparent 70%);
}

.grid-bg {
  position:fixed; inset:0; z-index:0; pointer-events:none;
  background-image:
    linear-gradient(rgba(255,255,255,.013) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.013) 1px, transparent 1px);
  background-size: 44px 44px;
}

.app {
  position:relative; z-index:1;
  max-width: 980px;
  margin: 0 auto;
  padding: 44px 22px 72px;
}

/* ── HEADER ── */
header {
  text-align:center;
  margin-bottom: 52px;
  animation: fadeUp .65s ease both;
}

.pill {
  display:inline-flex; align-items:center; gap:8px;
  background:var(--s1); border:1px solid var(--border);
  border-radius:100px; padding:5px 16px 5px 7px;
  margin-bottom:26px;
}
.pill-dot {
  width:26px; height:26px;
  background:linear-gradient(135deg, var(--accent), var(--accent2));
  border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-size:12px;
}
.pill span { font-size:12px; color:var(--muted); letter-spacing:.4px; }

header h1 {
  font-family:'Clash Display', sans-serif;
  font-size: clamp(30px, 5.5vw, 54px);
  font-weight:700; letter-spacing:-1.5px; line-height:1.08;
  color:#fff; margin-bottom:16px;
}
.grad {
  background:linear-gradient(90deg, var(--accent) 0%, var(--accent2) 100%);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent;
  background-clip:text;
}

header p { font-size:15.5px; color:var(--muted); max-width:460px; margin:0 auto; line-height:1.65; }

.feats { display:flex; justify-content:center; gap:10px; flex-wrap:wrap; margin-top:20px; }
.feat  { font-size:12px; padding:4px 12px; border-radius:100px; border:1px solid var(--border); color:var(--muted); background:rgba(255,255,255,.02); }

/* ── CARDS ── */
.two-col { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-bottom:14px; animation:fadeUp .65s ease .1s both; }

.card { background:var(--s1); border:1px solid var(--border); border-radius:var(--r); padding:22px; transition:border-color .3s; }
.card:hover { border-color:rgba(124,92,252,.22); }

.clabel { display:flex; align-items:center; gap:7px; font-size:10.5px; letter-spacing:1.4px; text-transform:uppercase; color:var(--muted); font-weight:500; margin-bottom:14px; }
.cdot   { width:6px; height:6px; border-radius:50%; background:var(--accent); }

/* ── INPUTS ── */
.iwrap { position:relative; }
.eye   { position:absolute; right:11px; top:50%; transform:translateY(-50%); background:none; border:none; color:var(--muted); cursor:pointer; font-size:15px; padding:3px; transition:color .2s; }
.eye:hover { color:var(--text); }

input[type=text], input[type=password] {
  width:100%; background:var(--bg); border:1px solid var(--border);
  border-radius:var(--rsm); color:var(--text);
  font-family:'Cabinet Grotesk', sans-serif; font-size:13.5px;
  padding:11px 15px; outline:none; transition:border-color .2s, box-shadow .2s;
}
input[type=text]:focus, input[type=password]:focus {
  border-color:var(--accent); box-shadow:0 0 0 3px rgba(124,92,252,.13);
}
input::placeholder { color:var(--muted); }

.keyhint { display:flex; align-items:center; gap:5px; margin-top:9px; font-size:12px; color:var(--muted); }
.keyhint a { color:var(--accent2); text-decoration:none; }
.keyhint a:hover { text-decoration:underline; }

/* ── UPLOAD ZONE ── */
.drop {
  border:1.5px dashed rgba(255,255,255,.09); border-radius:var(--rsm);
  padding:30px 18px; text-align:center; cursor:pointer;
  transition:all .25s; position:relative; overflow:hidden;
}
.drop::before {
  content:''; position:absolute; inset:0;
  background:linear-gradient(135deg, rgba(124,92,252,.05), transparent);
  opacity:0; transition:opacity .3s;
}
.drop:hover             { border-color:var(--accent); background:rgba(124,92,252,.04); }
.drop:hover::before     { opacity:1; }
.drop.over              { border-color:var(--accent2); background:rgba(6,182,212,.05); transform:scale(1.01); }
.drop.done              { border-color:var(--green); border-style:solid; background:rgba(16,185,129,.04); }

.dicon { width:50px; height:50px; background:var(--s2); border:1px solid var(--border); border-radius:13px; display:flex; align-items:center; justify-content:center; font-size:20px; margin:0 auto 11px; transition:transform .2s; }
.drop:hover .dicon { transform:translateY(-3px); }
.drop h3 { font-size:13.5px; font-weight:600; color:var(--text); margin-bottom:3px; }
.drop p  { font-size:11.5px; color:var(--muted); }

.fdone { display:none; align-items:center; gap:9px; margin-top:11px; padding:9px 13px; background:rgba(16,185,129,.08); border:1px solid rgba(16,185,129,.2); border-radius:8px; }
.fdone.show { display:flex; }
.fdone strong { display:block; font-size:12px; color:var(--green); }
.fdone span   { font-size:11px; color:var(--muted); }

/* ── QUESTION ── */
.qcard { background:var(--s1); border:1px solid var(--border); border-radius:var(--r); padding:22px; margin-bottom:14px; animation:fadeUp .65s ease .2s both; }
.qrow  { display:flex; gap:9px; }
.qrow input { flex:1; }

.btn {
  background:linear-gradient(135deg, var(--accent), #6d28d9);
  border:none; border-radius:var(--rsm); color:#fff;
  font-family:'Cabinet Grotesk', sans-serif; font-size:13.5px; font-weight:700;
  padding:11px 22px; cursor:pointer; white-space:nowrap;
  transition:all .2s; position:relative; overflow:hidden;
  display:flex; align-items:center; gap:7px;
}
.btn::after { content:''; position:absolute; inset:0; background:rgba(255,255,255,0); transition:background .2s; }
.btn:hover::after { background:rgba(255,255,255,.08); }
.btn:active { transform:scale(.98); }
.btn:disabled { opacity:.5; cursor:not-allowed; }

.spn { display:none; width:13px; height:13px; border:2px solid rgba(255,255,255,.3); border-top-color:#fff; border-radius:50%; animation:spin .7s linear infinite; }
.btn.loading .spn { display:block; }
.btn.loading .bt  { display:none; }

.chips { display:flex; gap:7px; flex-wrap:wrap; margin-top:13px; }
.chip  { font-size:11.5px; padding:4px 11px; border-radius:100px; border:1px solid var(--border); background:transparent; color:var(--muted); cursor:pointer; transition:all .18s; font-family:'Cabinet Grotesk', sans-serif; }
.chip:hover { border-color:var(--accent); color:var(--accent); background:rgba(124,92,252,.07); }

/* ── ANSWER ── */
.acard { background:var(--s1); border:1px solid var(--border); border-radius:var(--r); overflow:hidden; animation:fadeUp .65s ease .3s both; }

.ahead { display:flex; align-items:center; justify-content:space-between; padding:14px 22px; border-bottom:1px solid var(--border); background:var(--s2); }
.aheadl { display:flex; align-items:center; gap:9px; }
.ahead h3 { font-size:13.5px; font-weight:600; color:var(--text); }

.mtag { font-size:10px; padding:2px 9px; border-radius:100px; background:rgba(124,92,252,.12); border:1px solid rgba(124,92,252,.25); color:#a78bfa; letter-spacing:.3px; }

.stag { font-size:11px; padding:2px 9px; border-radius:100px; border:1px solid transparent; display:none; }
.stag.ok  { display:inline-flex; align-items:center; gap:4px; background:rgba(16,185,129,.1);  border-color:rgba(16,185,129,.25); color:var(--green); }
.stag.err { display:inline-flex; background:rgba(239,68,68,.1); border-color:rgba(239,68,68,.25); color:var(--red); }

.abody { padding:22px; min-height:150px; }

.ph { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:9px; min-height:110px; }
.ph-icon { font-size:30px; opacity:.25; }
.ph p { font-size:13.5px; color:var(--muted); text-align:center; }

.lbox { display:none; flex-direction:column; align-items:center; justify-content:center; gap:14px; min-height:110px; }
.lbox.show { display:flex; }
.dots span { width:7px; height:7px; border-radius:50%; background:var(--accent); animation:dots 1.2s ease-in-out infinite; }
.dots { display:flex; gap:5px; }
.dots span:nth-child(2) { animation-delay:.2s; }
.dots span:nth-child(3) { animation-delay:.4s; }
.lbox p { font-size:12.5px; color:var(--muted); }

.atxt { display:none; font-size:14.5px; line-height:1.82; color:#c4c2d6; white-space:pre-wrap; }
.atxt.show { display:block; }

.cur { display:inline-block; width:2px; height:15px; background:var(--accent); margin-left:2px; animation:blink .8s step-end infinite; vertical-align:middle; }

.stats { display:none; border-top:1px solid var(--border); }
.stats.show { display:flex; }
.stat { flex:1; padding:11px 18px; border-right:1px solid var(--border); text-align:center; }
.stat:last-child { border-right:none; }
.stat strong { display:block; font-size:17px; font-weight:700; font-family:'Clash Display', sans-serif; color:var(--accent); }
.stat span   { font-size:10.5px; color:var(--muted); text-transform:uppercase; letter-spacing:.4px; }

/* ── TOAST ── */
.toast { position:fixed; bottom:22px; right:22px; padding:11px 18px; border-radius:11px; font-size:13px; font-weight:500; z-index:999; transform:translateY(80px); opacity:0; transition:all .3s cubic-bezier(.34,1.56,.64,1); max-width:300px; pointer-events:none; }
.toast.show { transform:translateY(0); opacity:1; }
.toast.ok  { background:rgba(16,185,129,.14); border:1px solid rgba(16,185,129,.3); color:var(--green); }
.toast.err { background:rgba(239,68,68,.14);  border:1px solid rgba(239,68,68,.3);  color:var(--red); }

@keyframes fadeUp { from{opacity:0;transform:translateY(22px)} to{opacity:1;transform:translateY(0)} }
@keyframes spin   { to{transform:rotate(360deg)} }
@keyframes blink  { 0%,100%{opacity:1} 50%{opacity:0} }
@keyframes dots   { 0%,100%{transform:scale(.5);opacity:.4} 50%{transform:scale(1);opacity:1} }

@media(max-width:620px){
  .two-col{grid-template-columns:1fr}
  .qrow{flex-direction:column}
  header h1{font-size:28px}
  .stats{flex-direction:column}
  .stat{border-right:none;border-bottom:1px solid var(--border)}
  .stat:last-child{border-bottom:none}
}
</style>
</head>
<body>
<div class="grid-bg"></div>
<div class="app">

  <!-- HEADER -->
  <header>
    <div class="pill">
      <div class="pill-dot">&#128196;</div>
      <span>Powered by Groq + LLaMA 3.3 &middot; 70B</span>
    </div>
    <h1>Chat with Any<br><span class="grad">PDF Document</span> Instantly</h1>
    <p>Upload your PDF and ask any question &mdash; AI reads your document and delivers precise answers in seconds.</p>
    <div class="feats">
      <span class="feat">&#9889; Instant Answers</span>
      <span class="feat">&#128206; Drag &amp; Drop Upload</span>
      <span class="feat">&#128274; API Key Protected</span>
      <span class="feat">&#129302; LLaMA 3.3 70B</span>
    </div>
  </header>

  <!-- API KEY + UPLOAD -->
  <div class="two-col">
    <div class="card">
      <div class="clabel"><div class="cdot"></div>Step 1 &mdash; API Key</div>
      <div class="iwrap">
        <input type="password" id="apikey" placeholder="gsk_xxxxxxxxxxxxxxxxxxxx" autocomplete="off">
        <button class="eye" onclick="toggleKey()">&#128065;</button>
      </div>
      <div class="keyhint">&#128279; Get free key at <a href="https://console.groq.com" target="_blank">console.groq.com</a></div>
    </div>

    <div class="card">
      <div class="clabel"><div class="cdot" style="background:var(--accent2)"></div>Step 2 &mdash; Upload PDF</div>
      <div class="drop" id="drop"
           onclick="document.getElementById('finput').click()"
           ondragover="onOver(event)" ondragleave="onLeave(event)" ondrop="onDrop(event)">
        <input type="file" id="finput" accept=".pdf" style="display:none" onchange="onPick(this)">
        <div class="dicon">&#128206;</div>
        <h3>Drop your PDF here</h3>
        <p>or click to browse files</p>
      </div>
      <div class="fdone" id="fdone">
        <span style="font-size:18px">&#9989;</span>
        <div><strong id="fname">document.pdf</strong><span id="fmeta">0 pages &middot; 0 words</span></div>
      </div>
    </div>
  </div>

  <!-- QUESTION -->
  <div class="qcard">
    <div class="clabel"><div class="cdot" style="background:var(--accent3)"></div>Step 3 &mdash; Ask a Question</div>
    <div class="qrow">
      <input type="text" id="qinput" placeholder="e.g. What is the main topic of this document?" onkeydown="if(event.key==='Enter') ask()">
      <button class="btn" id="askbtn" onclick="ask()">
        <span class="spn"></span><span class="bt">Get Answer &rarr;</span>
      </button>
    </div>
    <div class="chips">
      <button class="chip" onclick="sq('Summarize this document in detail.')">&#128221; Summary</button>
      <button class="chip" onclick="sq('What are the key points of this document?')">&#127919; Key Points</button>
      <button class="chip" onclick="sq('What is the main topic of this document?')">&#128161; Main Topic</button>
      <button class="chip" onclick="sq('What are the important conclusions?')">&#127937; Conclusions</button>
      <button class="chip" onclick="sq('Are there any data or statistics mentioned?')">&#128202; Data / Stats</button>
      <button class="chip" onclick="sq('What recommendations does this document make?')">&#128172; Recommendations</button>
    </div>
  </div>

  <!-- ANSWER -->
  <div class="acard">
    <div class="ahead">
      <div class="aheadl">
        <h3>&#128161; Answer</h3>
        <span class="mtag">llama-3.3-70b-versatile</span>
      </div>
      <span class="stag" id="stag"></span>
    </div>
    <div class="abody">
      <div class="ph" id="ph">
        <div class="ph-icon">&#129302;</div>
        <p>Enter your API key and upload a PDF,<br>then ask any question to get started.</p>
      </div>
      <div class="lbox" id="lbox">
        <div class="dots"><span></span><span></span><span></span></div>
        <p>Analyzing your document...</p>
      </div>
      <div class="atxt" id="atxt"></div>
    </div>
    <div class="stats" id="stats">
      <div class="stat"><strong id="spages">&mdash;</strong><span>Pages</span></div>
      <div class="stat"><strong id="swords">&mdash;</strong><span>Words</span></div>
      <div class="stat"><strong>70B</strong><span>Model</span></div>
    </div>
  </div>

</div><!-- .app -->
<div class="toast" id="toast"></div>

<script>
let pdfText='', busy=false;

function toggleKey(){
  const i=document.getElementById('apikey');
  i.type=i.type==='password'?'text':'password';
}
function sq(t){ document.getElementById('qinput').value=t; document.getElementById('qinput').focus(); }
function onOver(e){ e.preventDefault(); document.getElementById('drop').classList.add('over'); }
function onLeave(){ document.getElementById('drop').classList.remove('over'); }
function onDrop(e){
  e.preventDefault(); document.getElementById('drop').classList.remove('over');
  const f=e.dataTransfer.files[0];
  f&&f.name.endsWith('.pdf')?upload(f):toast('Only PDF files are allowed','err');
}
function onPick(i){ if(i.files[0]) upload(i.files[0]); }

async function upload(file){
  const dz=document.getElementById('drop');
  dz.innerHTML='<div class="dicon">&#9203;</div><h3>Uploading...</h3><p>'+file.name+'</p>';
  const fd=new FormData(); fd.append('pdf',file);
  try{
    const r=await fetch('/upload',{method:'POST',body:fd});
    const d=await r.json();
    if(d.success){
      pdfText=d.text;
      dz.classList.add('done');
      dz.innerHTML='<div class="dicon">&#9989;</div><h3>PDF Loaded!</h3><p>'+file.name+'</p>';
      dz.onclick=null;
      document.getElementById('fdone').classList.add('show');
      document.getElementById('fname').textContent=d.filename;
      document.getElementById('fmeta').textContent=d.pages+' pages \u00B7 '+d.words.toLocaleString()+' words';
      document.getElementById('spages').textContent=d.pages;
      document.getElementById('swords').textContent=d.words.toLocaleString();
      document.getElementById('stats').classList.add('show');
      toast('PDF loaded \u2014 '+d.pages+' pages, '+d.words.toLocaleString()+' words','ok');
    } else { resetDrop(); toast(d.error,'err'); }
  } catch(e){ resetDrop(); toast('Upload failed \u2014 is app.py running?','err'); }
}

function resetDrop(){
  const dz=document.getElementById('drop');
  dz.classList.remove('done');
  dz.innerHTML='<div class="dicon">&#128206;</div><h3>Drop your PDF here</h3><p>or click to browse files</p>';
  dz.onclick=()=>document.getElementById('finput').click();
}

async function ask(){
  if(busy) return;
  const key=document.getElementById('apikey').value.trim();
  const q=document.getElementById('qinput').value.trim();
  if(!key)     { toast('Please enter your API key first','err'); return; }
  if(!pdfText) { toast('Please upload a PDF first','err'); return; }
  if(!q)       { toast('Please type a question','err'); return; }

  busy=true;
  const btn=document.getElementById('askbtn');
  btn.classList.add('loading'); btn.disabled=true;
  document.getElementById('ph').style.display='none';
  document.getElementById('lbox').classList.add('show');
  document.getElementById('atxt').classList.remove('show');
  const st=document.getElementById('stag');
  st.className='stag'; st.textContent='';

  try{
    const r=await fetch('/ask',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({api_key:key,pdf_text:pdfText,question:q})
    });
    const d=await r.json();
    document.getElementById('lbox').classList.remove('show');
    if(d.success){
      st.className='stag ok'; st.innerHTML='&#9679; Answer ready';
      typeIt(d.answer); toast('Answer is ready!','ok');
    } else {
      st.className='stag err'; st.textContent='Error';
      const at=document.getElementById('atxt');
      at.classList.add('show'); at.style.color='var(--red)';
      at.textContent='\u26A0 '+d.error;
      toast(d.error,'err');
    }
  } catch(e){
    document.getElementById('lbox').classList.remove('show');
    toast('Connection failed \u2014 is app.py running?','err');
  }
  busy=false; btn.classList.remove('loading'); btn.disabled=false;
}

function typeIt(text){
  const el=document.getElementById('atxt');
  el.style.color=''; el.classList.add('show');
  el.innerHTML='<span class="cur"></span>';
  let i=0;
  const spd=Math.max(6,Math.min(18,2800/text.length));
  (function type(){
    if(i<text.length){
      el.innerHTML=text.slice(0,++i)+'<span class="cur"></span>';
      setTimeout(type,spd);
    } else { el.innerHTML=text; }
  })();
}

function toast(msg,type){
  const t=document.getElementById('toast');
  t.textContent=msg; t.className='toast '+type+' show';
  setTimeout(()=>t.classList.remove('show'),3500);
}
</script>
</body>
</html>"""


# ─────────────────────────────────────────────
#  FLASK ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/upload', methods=['POST'])
def upload_pdf():
    try:
        if 'pdf' not in request.files:
            return jsonify({'success': False, 'error': 'No PDF file received'})
        file = request.files['pdf']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'success': False, 'error': 'Only PDF files are allowed'})

        pdf_bytes  = file.read()
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))

        pdf_text = ""
        for num, page in enumerate(pdf_reader.pages):
            t = page.extract_text()
            if t:
                pdf_text += f"\n--- Page {num + 1} ---\n{t}"

        if not pdf_text.strip():
            return jsonify({'success': False, 'error': 'Could not extract text — PDF may be a scanned image'})

        return jsonify({
            'success':  True,
            'text':     pdf_text,
            'pages':    len(pdf_reader.pages),
            'words':    len(pdf_text.split()),
            'filename': file.filename
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/ask', methods=['POST'])
def ask_question():
    try:
        data     = request.get_json()
        api_key  = data.get('api_key',  '').strip()
        pdf_text = data.get('pdf_text', '').strip()
        question = data.get('question', '').strip()

        if not api_key:  return jsonify({'success': False, 'error': 'Please enter your API key'})
        if not pdf_text: return jsonify({'success': False, 'error': 'Please upload a PDF first'})
        if not question: return jsonify({'success': False, 'error': 'Please enter a question'})

        words = pdf_text.split()
        if len(words) > 12000:
            pdf_text = ' '.join(words[:12000]) + "\n\n[Document truncated due to length...]"

        client = Groq(api_key=api_key)

        prompt = f"""You are given the content of a PDF document. Answer the user's question based only on this document.

DOCUMENT CONTENT:
{pdf_text}

QUESTION: {question}

INSTRUCTIONS:
- Answer strictly based on the document content
- If the answer is not found in the document, clearly say so
- Be clear, concise, and helpful"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system",  "content": "You are a helpful PDF assistant. Answer questions based only on the provided document content."},
                {"role": "user",    "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1024
        )

        return jsonify({'success': True, 'answer': response.choices[0].message.content})

    except Exception as e:
        msg = str(e)
        if 'invalid_api_key' in msg.lower() or 'authentication' in msg.lower():
            msg = 'Invalid API key — get the correct key from console.groq.com'
        elif 'rate_limit' in msg.lower():
            msg = 'Rate limit exceeded — please try again in a moment'
        return jsonify({'success': False, 'error': msg})


# ─────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "="*50)
    print("  PDF Analyzer — AI Powered")
    print("  http://localhost:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)