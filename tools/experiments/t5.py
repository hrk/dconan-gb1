from sm83 import GB
rom=open('conan.gb','rb').read()
g=GB(rom); g.run(900)
log=[]
def hook(s):
    hl=(s.R[4]<<8)|s.R[5]
    log.append((s.frame,s.rombank,hl,s.rb(hl)))
g.hooks[0x0640]=hook
for n in range(4):
    g.buttons=0x80; g.run(g.frame+3); g.buttons=0; g.run(g.frame+147)
g.run(g.frame+400)
print(len(log),"char fetches")
prev=None; run=[]
for f,b,hl,v in log:
    if prev and (b!=prev[0] or hl!=prev[1]+1):
        print("bank %d @%04x:"%(run[0][0],run[0][1]),' '.join('%02x'%x[2] for x in run)); run=[]
    run.append((b,hl,v)); prev=(b,hl)
print("bank %d @%04x:"%(run[0][0],run[0][1]),' '.join('%02x'%x[2] for x in run))
