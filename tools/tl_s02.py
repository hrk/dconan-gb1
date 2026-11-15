"""Translation source, stream 02. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["The culprit","is... wait,","no clue yet!<00>"],
1:["Targeted but","he's awfully","carefree.<00>"],
2:["Anyone angry","about the","graveyard?<00>"],
3:["What a hard","owner. Makes","sense, then.<00>"],
4:["I got it!","The culprit","is...","{R:00}"],
5:["Right...","Still a lot","unknown...<00>"],
6:["No, wait.","I still need","to think.<00>"],
7:["I see!","The culprit","is...","{R:00}"],
8:["No, wait.","Let me think","a bit more.<00>"],
9:["Guillotine?","I see! The","culprit is","{R:00}"],
10:["Not yet.","Don't rush,","think more.<00>"],
11:["I still lack","the proof to","pin it down<00>"],
12:["If my guess","is right...","culprit is <00>"],
13:["The culprit","is below us!","It's...<00>"],
17:["{R:02}","Final guess?"," OK"," Never mind<0A>","{R:00}"],
}
write_stream(2,tr)
