"""Headless smoke test for dualPyBoy.DualRunner (coverage, detach, save/load states, audio).
"""
import os, sys, time
os.environ['SDL_AUDIODRIVER']='dummy'
sys.path.insert(0,'.')
import dualPyBoy as D
cov='/tmp/test-cov.txt'
if os.path.exists(cov): os.remove(cov)
r=D.DualRunner('conan.gb','conan_en.gb',cov,'right',audio=True)
print('audio',r.audio is not None, r.audio_state)
btn=['a','a','a','start','a','a','b','a']
t=time.time()
for f in range(3200):
    if f%12==0: r.press(btn[(f//12)%8])
    if f%12==3: r.release(btn[(f//12)%8])
    if f==1000: r.set_attached(0,False)      # detach left while button state continues
    if f==1200: r.set_attached(0,True)
    r.step(1)
print('3200 frames in %.1fs'%(time.time()-t))
print('queued audio bytes', r.audio.sdl2.SDL_GetQueuedAudioSize(r.audio.dev))
print(sorted(r.coverage.seen)[:40], len(r.coverage.seen))
# save/load roundtrip, hooks must survive
paths=r.save_states('/tmp/t1'); print(paths)
n0=len(r.coverage.seen); r.coverage.seen.clear(); 
r.load_states('/tmp/t1.left.state')
for f in range(1500):
    if f%12==0: r.press(btn[(f//12)%8])
    if f%12==3: r.release(btn[(f//12)%8])
    r.step(1)
print('after load, hook still fires:', len(r.coverage.seen)>0, sorted(r.coverage.seen)[:5])
r.close()
print(open(cov).read().split())
