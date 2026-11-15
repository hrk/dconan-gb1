"""Translation source, stream 10. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["The culprit","staged these","murders as a",P,"curse, using","Mizuho, who","is her size",P,"as a decoy."],
1:["The box used","to hide the","owner's body",P,"was reused","for her own","fake death."],
2:["Her motive","was..."],
3:["Enough, Mr.","Detective..."],
4:["That owner","wanted him","away from me",P,"He pushed","blind dates","on him..."],
5:["{T:0B,00}","And Mizuho…","Sweet girl,","but...",P,"{T:0B,03}","She'd only","trash him in","front of me"],
6:["Heh heh...","Odd to kill","for this?",P,"But it's all","his fault,","really."],
7:["I loved him","this much,","and yet...",P,"he wouldn't","even look at","me..."],
8:["But now, at","last we're","together..."],
9:["No! She","means to","die!"],
10:["Stop!!"],
11:["Why...","Why do you","stop me!?"],
12:["Taeko,","please hear","me out.",P,"Okubo never","hated you,","not at all."],
13:["Lies...!"],
14:["It's true.","When Okubo","saw the head",P,"'I'll avenge","Taeko...'","he said."],
15:["Okubo felt","just as you","did..."],
16:["N-no...","That can't","be...",P,"And I...","to him...","Uuuu.......<00>"],
17:["Right. He's","alive and","hiding here."],
18:["Right. She's","alive and","hiding here."],
}
write_stream(10,tr)
