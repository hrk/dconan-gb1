"""Translation source, stream 34. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["...I want to","end this and","save lives,",P,"Play on, or","the truth","stays hidden"],
1:["Even a bad","ending hints","like this",P,"So relax and","follow the","story.<00>"],
2:["...The Think","command is","pretty vital",P,"It hints at","solving the","case."],
3:["...Also, get","all 3 picks","right and..."],
4:["you can see","the complete","solution."],
5:["Think hard","and deduce","correctly<00>"],
6:["...After you","guess, you","can go back",P,"only if the","last sleep","is used up"],
7:["Next guess,","the needles","are gone,",P,"and you may","get hurt.","Be careful."],
8:["Key point:","name exactly","who did it",P,"Think over","the details","of the case."],
9:["Let's review","all of it","so far."],
10:["Victims were","beheaded by","guillotine,",P,"...Splitting","heads and","bodies..."],
11:["may be meant","to confuse","the search",P,"Now, about","motive..."],
12:["Such a gory","method means","the killer",P,"a ruthless","person, or","someone who"],
13:["someone who","hides their","feelings,",P,"Such people","are scary if","cornered."],
14:["...Anyway,","never quit,","solve it!<00>"],
15:["The case was","all planned","meticulously",P,"...One slip:","they left","a cipher."],
16:["Solving only","the cipher","won't do;",P,"explain the","plan as well","or no end."],
17:["...And just","my hunch:",P,"the culprit","is obsessed","with it"],
18:["and that may","trip them up","in the end"],
19:["I can't see","any planning","in this one.",P,"...But the","culprit knew","the shortcut"],
20:["This case","itself isn't","that hard.",P,"...And while","playing the","crane game,"],
21:["you win a","soccer ball","& meet terms",P,"the ending","may change."],
}
write_stream(34,tr)
