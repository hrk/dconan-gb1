"""Translation source, stream 35. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["I couldn't","sleep, I was","so excited."],
1:["Me too!","Me too!"],
2:["Tch, these","kids are","noisy..."],
3:["Everyone!","Don't get","too excited!"],
4:["(Ran has","become their","guardian...)"],
5:["Oh... I can","see the","entrance now"],
6:["Hurry hurry!","Let's go in!"],
7:["Hm?","A guide for","new players?",P,"...Read it?"," No"," Yes<0A>","{R:00}"],
8:["Which one?"," A Btn B Btn"," Start Sel.<0B>","{R:00}"],
9:["A button:","next message","or talk.",P,"inspects and","confirms."],
10:["B is mostly","for cancel,","but",P,"hold B while","moving to","dash."],
11:["START opens","the command","window."],
12:["SELECT is","unused in","play, but",P,"pressing it","skips the","opening."],
13:["Read more?"," No"," Yes<0A>","{R:00}"],
14:["Plastic over","the bin.","Still clean."],
15:["A vending","machine. Off","pre-opening."],
16:["A chest...?","Just a toy;","won't open."],
17:["Why put such","a fake thing","here, anyway"],
18:["Put a real","treasure out","instead."],
19:["But it's fun","they set","these out."],
20:["{R:02}","Check it?"," No"," Yes<0A>","{R:00}"],
21:["...You can't","see from the","side, right?"],
}
write_stream(35,tr)
