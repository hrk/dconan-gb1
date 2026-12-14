"""helper: write a translation file for one stream from a python dict {msg_index: [lines...]}
JP original lines are kept as '# JP |' comments. Untranslated messages stay as TODO template."""
import sys, re
from script_io import *
from translate_tool import to_template, LINE_RE_TERM

def write_stream(si, tr, outdir='translation'):
    b,a=stream_entries()[si]; s=load_stream(b,a)
    out=['# STREAM %02d  (bank %d @%04X)  -- %d messages'%(si,b,a,len(s['msgs'])),
         '# Edit the plain lines under each "--- S..M... ---" header. Keep {T:..}/{R:..}/{C:..} lines.',
         "# Limits: <=12 glyphs/line (THINK titles after {R:01}: <=15), <=3 lines/page, <=128 bytes/message.  Charset: A-Za-z0-9 ! ? , . ' \" : ; - ( ) / & + …",'']
    for j,m in enumerate(s['msgs']):
        out.append('--- S%02d.M%03d ---'%(si,j))
        jp=to_template(m)
        for l in jp: out.append('# JP | '+l)
        if j in tr: out+=tr[j]
        else:
            for l in jp:
                if (l.startswith('{') and not re.match(r'\{[0-9A-F]{2}\}',l)) or l=='{PAGE}': out.append(l)
                else:
                    suf=LINE_RE_TERM.search(l); out.append('TODO'+(suf.group(0) if suf else ''))
        out.append('')
    text='\n'.join(out)
    for d in (outdir,'/mnt/user-data/outputs/translation'):
        open('%s/s%02d.txt'%(d,si),'w',encoding='utf-8').write(text)
    return text
P='{PAGE}'
