"""Translation source, stream 36. Translation source for one stream: a dict {message index: [lines]} passed to tl_write.write_stream(); run it to regenerate translation/sNN.txt.
"""
from tl_write import *
tr={
0:["Horror House","The ghost","sign is cute"],
1:["Coaster Ride","This sign is","fancy..."],
2:["Giant Maze","...Bold sign","this one is."],
3:["An arcade","This sign is","easy to read"],
4:["A cafe. It","doubles as","a restaurant"],
5:["Trap traces.","Police check","the workings"],
6:["...Best not","touch it now"],
7:["First, let's","ask everyone","about it."],
}
write_stream(36,tr)
