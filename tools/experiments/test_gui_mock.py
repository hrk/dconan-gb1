"""Test of the dualPyBoy.App key handling with a mocked tkinter.
"""
import os, sys, types
from unittest import mock
os.environ['SDL_AUDIODRIVER']='dummy'
tk=mock.MagicMock(); tk.NW='nw'; tk.CENTER='center'
afters=[]
root=tk.Tk.return_value
root.after.side_effect=lambda ms,fn=None,*a:(afters.append((ms,fn,a)) or len(afters))
sys.modules['tkinter']=tk; sys.modules['tkinter.filedialog']=tk.filedialog
imagetk=mock.MagicMock(); sys.modules['PIL.ImageTk']=imagetk
import PIL; PIL.ImageTk=imagetk
tk.filedialog.asksaveasfilename.return_value='/tmp/gui_state.state'
tk.filedialog.askopenfilename.return_value='/tmp/gui_state.left.state'
sys.path.insert(0,'.')
import dualPyBoy as D
if os.path.exists('/tmp/gui-cov.txt'): os.remove('/tmp/gui-cov.txt')
runner=D.DualRunner('conan.gb','conan_en.gb','/tmp/gui-cov.txt','right',audio=True)
app=D.App(runner,scale=2)
class E:  # fake event
    def __init__(s,k): s.keysym=k
def run_frames(n):
    for _ in range(n):
        ms,fn,a=afters.pop(0) if afters else (0,None,())
        if fn: fn(*a)
# drain scheduled callbacks: loop + debounced releases
def pump(n):
    for _ in range(n):
        if not afters: break
        ms,fn,a=afters.pop(0); fn(*a)
pump(200)
for k in ('Z','z','Return','1','2','m','t','t','Left'): app.on_key_press(E(k)); 
app.on_key_release(E('Left')); app.on_key_press(E('Left'))   # autorepeat pair: must stay held
print('held after autorepeat pair:',runner.held)
app.on_key_release(E('Left')); pump(5); print('held after real release:',runner.held)
app.on_key_press(E('s')); print('saved', os.path.exists('/tmp/gui_state.left.state'))
app.on_key_press(E('l'))
pump(300)
print('photos set',all(p is not None for p in app.photos),'| canvas items updated',app.canvases[0].itemconfig.call_count>10)
print('title/status last call:',app.status.config.call_args)
app.close(); print('closed ok; audio',runner.audio)
