"""Translation source, stream 12. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["W-what!?"],
1:["A wall just","popped up!?"],
2:["Have we been","locked in!?"],
3:["N-no way!!","Seriously!?"],
4:["...I see.","'Prove your","worth,' eh?",P,"Looks like","we're being","tested.",P,"Everyone!","Check the","walls first!"],
5:["{T:00,00}","{C:00}","Huh? A note","is posted...",P,"Restore the","path, then","return to me",P,"{R:13}","{R:00}"],
6:["{T:03,00}","{C:00}","Restore the","path, huh?",P,"{R:13}","{R:00}"],
7:["{T:04,00}","{C:00}","Whaaat!?","I'm already","confused!",P,"{R:13}","{R:00}"],
8:["{T:05,00}","{C:00}","'To me'...","means the","treasure?",P,"{R:13}","{R:00}"],
9:["{T:00,00}","{C:00}","First, check","the walls,","then fix it!",P,"{R:13}","{R:00}"],
10:["{T:00,00}","{C:00}","...?","Something is","written here",P,"Well done,","you made it.","Come to me!",P,"{R:13}","{R:00}"],
11:["Yes!!","Finally","solved it!"],
12:["...So what","happens now?"],
13:["It said it'd","open a door","to the deep?"],
14:["So a door to","the deep has","opened..."],
15:["Okay! Let's","go find it!"],
16:["{R:0F}","{R:15}","Oh!","{R:09}","{R:00}","{R:07}"," min<09>","{R:01}","{R:07}"," sec to","solve it!"],
17:["Everyone!","Check the","walls now!"],
18:["{T:00,00}","{C:00}","Restore the","path, then","return to me",P,"{R:13}","{R:00}"],
19:["{T:00,00}","{C:00}","Well done,","you made it.","Come to me!",P,"{R:13}","{R:00}"],
}
write_stream(12,tr)
