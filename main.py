# MART JARVIS AI — single-file edition for Pydroid 3
# Install: Kivy, requests, plyer (voice output is optional).
# Run this file in Pydroid 3. Open SETTINGS to add your private API key.
import ast, json, operator, re, threading
from pathlib import Path
import requests
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.metrics import dp
from kivy.clock import Clock

DATA=Path(__file__).resolve().parent/"mart_jarvis_data"
DATA.mkdir(exist_ok=True)
SETTINGS=DATA/"settings.json"; LESSONS=DATA/"lessons.json"; HISTORY=DATA/"history.json"
DEFAULT={"api_key":"","model":"gpt-6-luna","offline_limit":20,"use_web_search":True,"voice_output":True}
SUBJECTS={"PRIMARY":["Mathematics","English","Science","Social Studies","ICT","Literacy","Creative Arts"],
"SECONDARY":["Mathematics","English","Physics","Chemistry","Biology","Geography","History","ICT","Entrepreneurship","Literature","Programming"]}
CLASSES={"PRIMARY":[f"P.{i}" for i in range(1,8)],"SECONDARY":[f"S.{i}" for i in range(1,5)]}
SEED=[
{"class":"P.4","subject":"Science","topic":"Photosynthesis","text":"Plants make food through photosynthesis. They use light energy, water and carbon dioxide to make sugar, and release oxygen. Chlorophyll in leaves absorbs light."},
{"class":"S.1","subject":"Biology","topic":"Cells","text":"A cell is the basic structural and functional unit of living things. The membrane controls movement in and out, cytoplasm is where many reactions occur, and the nucleus contains genetic material."},
{"class":"S.1","subject":"Chemistry","topic":"Matter","text":"Matter is anything that has mass and occupies space. Common states are solid, liquid and gas."},
{"class":"S.1","subject":"Physics","topic":"Force","text":"A force is a push or pull. It can change an object's speed, direction or shape. Its SI unit is the newton (N)."},
{"class":"P.5","subject":"Mathematics","topic":"Fractions","text":"A fraction represents part of a whole. The numerator is the top number and the denominator is the bottom number."},
{"class":"S.2","subject":"Geography","topic":"Weather and climate","text":"Weather describes atmospheric conditions over a short time. Climate is the average pattern of weather over many years."},
{"class":"P.6","subject":"ICT","topic":"Computer hardware","text":"Computer hardware means the physical parts of a computer, such as the monitor, keyboard, mouse, processor and storage."},
{"class":"S.1","subject":"History","topic":"Sources of history","text":"Historical sources are evidence about the past, including oral accounts, written records, photographs, objects and buildings."}]
def read(path,default):
    try:return json.loads(path.read_text(encoding="utf-8"))
    except:return default
def write(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf-8")
def cfg():
    x=DEFAULT.copy(); x.update(read(SETTINGS,{})); return x
def lessons():
    x=read(LESSONS,None)
    if not isinstance(x,list):x=SEED[:];write(LESSONS,x)
    return x
def calc(expr):
    ops={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow,ast.Mod:operator.mod,ast.USub:operator.neg,ast.UAdd:operator.pos}
    def go(n):
        if isinstance(n,ast.Expression):return go(n.body)
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)):return n.value
        if isinstance(n,ast.BinOp) and type(n.op) in ops:return ops[type(n.op)](go(n.left),go(n.right))
        if isinstance(n,ast.UnaryOp) and type(n.op) in ops:return ops[type(n.op)](go(n.operand))
        raise ValueError("Basic arithmetic only.")
    return go(ast.parse(expr,mode="eval"))
def offline(q,cl=None,su=None):
    ql=q.lower()
    if "calculate" in ql or re.search(r"\d+\s*[\+\-\*/]\s*\d+",ql):
        ex=ql.replace("calculate","").replace("what is","").replace("?","").strip()
        try:return "Calculator result: "+str(calc(ex))
        except:pass
    words=[w for w in re.findall(r"[a-z]{3,}",ql) if w not in {"what","does","mean","explain","teach","about","tell","give"}]
    ranked=[]
    for x in lessons():
        hay=" ".join(str(x.get(k,"")) for k in ("class","subject","topic","text")).lower()
        score=sum(w in hay for w in words)+(2 if cl and x.get("class")==cl else 0)+(2 if su and x.get("subject","").lower()==(su or "").lower() else 0)
        if score:ranked.append((score,x))
    if ranked:
        x=sorted(ranked,key=lambda z:z[0],reverse=True)[0][1]
        return f"OFFLINE LESSON — {x['class']} {x['subject']}: {x['topic']}\n\n{x['text']}\n\nAsk for an example or quiz."
    return "I am offline and don't have a saved lesson matching that question. Connect online, ask for the lesson, and it can be saved for later offline study."
def online(q,cl,su):
    c=cfg()
    if not c["api_key"]:raise RuntimeError("Add your API key in SETTINGS first.")
    payload={"model":c["model"],"instructions":("You are MART JARVIS AI, a safe and patient tutor and assistant. Teach step by step at the student's level. For lessons include meaning, explanation, example and quick practice. Be accurate and honest. Student level: "+str(cl)+". Subject: "+str(su)),"input":q}
    if c.get("use_web_search",True):payload["tools"]=[{"type":"web_search"}]
    r=requests.post("https://api.openai.com/v1/responses",headers={"Authorization":"Bearer "+c["api_key"],"Content-Type":"application/json"},json=payload,timeout=90)
    if r.status_code>=400:
        try:msg=r.json().get("error",{}).get("message",r.text)
        except:msg=r.text
        raise RuntimeError(f"API error {r.status_code}: {msg}")
    d=r.json(); out=d.get("output_text","")
    if not out:
        out="\n".join(c.get("text","") for item in d.get("output",[]) for c in item.get("content",[]) if c.get("type")=="output_text")
    return out or "No readable text came back."
def speak(text):
    try:
        from plyer import tts
        if cfg().get("voice_output",True):tts.speak(text[:2500])
    except:pass
KV=r"""
<MainUI>:
 orientation:"vertical"
 padding:"8dp"; spacing:"6dp"
 Label:
  text:"[b]MART JARVIS AI[/b]\\nOnline + Offline • Hybrid Education"
  markup:True; size_hint_y:None; height:"58dp"; font_size:"20sp"
 BoxLayout:
  size_hint_y:None; height:"42dp"; spacing:"4dp"
  Button:
   text:"HOME"; on_release:app.home()
  Button:
   text:"EDUCATION"; on_release:app.education()
  Button:
   text:"SETTINGS"; on_release:app.settings_popup()
  Button:
   text:"VOICE"; on_release:app.voice_test()
 Label:
  id:status; text:"Ready. Add API key for online AI; saved lessons work offline."
  size_hint_y:None; height:"44dp"; text_size:self.width,None; halign:"left"
 ScrollView:
  GridLayout:
   id:messages; cols:1; spacing:"6dp"; size_hint_y:None; height:self.minimum_height
 BoxLayout:
  size_hint_y:None; height:"88dp"; spacing:"5dp"
  TextInput:
   id:q; hint_text:"Ask MART JARVIS anything..."; multiline:True
  Button:
   text:"SEND"; size_hint_x:.28; on_release:app.send()
"""
class MainUI(BoxLayout):pass
class MartJarvis(App):
 title="MART JARVIS AI"; cl=None; su=None
 def build(self):
  self.offline_used=0
  self.root=Builder.load_string(KV); self.hist=read(HISTORY,[])
  self.message("MART JARVIS","Hello! Choose EDUCATION or type a question.")
  return self.root
 def message(self,who,txt):
  l=Label(text=f"[b]{who}[/b]\n{txt}",markup=True,size_hint_y=None,halign="left",valign="top",padding=(8,8))
  l.bind(width=lambda i,w:setattr(i,"text_size",(w-16,None)))
  l.bind(texture_size=lambda i,s:setattr(i,"height",s[1]+16))
  self.root.ids.messages.add_widget(l); self.root.ids.messages.parent.scroll_y=0
 def home(self):self.cl=None;self.su=None;self.root.ids.status.text="Home. Ask anything or choose Education."
 def education(self):
  b=BoxLayout(orientation="vertical",spacing=dp(5),padding=dp(8))
  for sec in ("PRIMARY","SECONDARY"):
   x=Button(text=sec);x.bind(on_release=lambda _,s=sec:self.classes(s));b.add_widget(x)
  Popup(title="Choose level",content=b,size_hint=(.85,.45)).open()
 def classes(self,sec):
  b=GridLayout(cols=2,spacing=dp(5),padding=dp(8))
  for c in CLASSES[sec]:
   x=Button(text=c);x.bind(on_release=lambda _,cl=c,se=sec:self.subjects(cl,se));b.add_widget(x)
  Popup(title=sec+" classes",content=b,size_hint=(.85,.65)).open()
 def subjects(self,cl,sec):
  self.cl=cl;b=GridLayout(cols=2,spacing=dp(5),padding=dp(8))
  for s in SUBJECTS[sec]:
   x=Button(text=s);x.bind(on_release=lambda _,sub=s:self.pick_subject(sub));b.add_widget(x)
  Popup(title=cl+" subjects",content=b,size_hint=(.9,.8)).open()
 def pick_subject(self,s):
  self.su=s;self.root.ids.status.text=f"Selected {self.cl} • {s}. Ask for a topic."
  self.message("EDUCATION",f"Selected {self.cl} — {s}. Ask me to teach a topic.")
 def send(self):
  q=self.root.ids.q.text.strip()
  if not q:return
  self.root.ids.q.text="";self.message("YOU",q);self.root.ids.status.text="Working..."
  threading.Thread(target=self.answer,args=(q,),daemon=True).start()
 def answer(self,q):
  try:
   a=online(q,self.cl,self.su);mode="ONLINE"
   self.hist.append({"q":q,"a":a});write(HISTORY,self.hist[-100:])
   if self.cl and self.su and any(w in q.lower() for w in ("teach","lesson","explain","notes")):
    ls=lessons();ls.append({"class":self.cl,"subject":self.su,"topic":q[:65],"text":a});write(LESSONS,ls)
   status="Answered online. Lesson saved locally when applicable."
  except Exception as e:
   allowance=int(cfg().get("offline_limit",20))
   if self.offline_used>=allowance:a=f"Offline question allowance used up ({allowance} for this session). Reconnect or increase the allowance in Settings."
   else:a=offline(q,self.cl,self.su);self.offline_used+=1
   mode="OFFLINE";status="Offline answer. "+str(e)[:100]
  Clock.schedule_once(lambda dt:self.show(a,mode,status),0)
 def show(self,a,mode,status):
  self.message("MART JARVIS • "+mode,a);self.root.ids.status.text=status;speak(a)
 def settings_popup(self):
  c=cfg();b=BoxLayout(orientation="vertical",spacing=dp(5),padding=dp(8))
  k=TextInput(text=c.get("api_key",""),hint_text="Private API key",password=True,multiline=False,size_hint_y=None,height=dp(42))
  m=TextInput(text=c.get("model","gpt-6-luna"),hint_text="Model name",multiline=False,size_hint_y=None,height=dp(42))
  n=TextInput(text=str(c.get("offline_limit",20)),hint_text="Offline question limit per session",multiline=False,size_hint_y=None,height=dp(42))
  b.add_widget(Label(text="Keep your API key private. API use may cost money.",size_hint_y=None,height=dp(45)))
  for w in (k,m,n):b.add_widget(w)
  save=Button(text="SAVE",size_hint_y=None,height=dp(45));b.add_widget(save)
  p=Popup(title="Settings",content=b,size_hint=(.92,.62))
  def store(*_):
   try:lim=max(0,int(n.text))
   except:lim=20
   c.update({"api_key":k.text.strip(),"model":m.text.strip() or "gpt-6-luna","offline_limit":lim});write(SETTINGS,c);p.dismiss();self.root.ids.status.text="Settings saved on this phone."
  save.bind(on_release=store);p.open()
 def voice_test(self):
  speak("Hello. I am MART JARVIS AI. Ask me a question and I can speak my answer.")
  self.root.ids.status.text="If speech input is needed, use the microphone on your Android keyboard to dictate into the question box."
if __name__=="__main__":MartJarvis().run()
