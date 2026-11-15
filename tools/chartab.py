"""Character table (code -> Japanese glyph) of the game. Derived by comparing decoded text with in-game screenshots.
"""
# Character table for Meitantei Conan: Chika Yuuenchi Satsujin Jiken (GB)
def build():
    t={}
    t[0x00]=' '
    for i in range(10): t[0x10+i]=str(i)
    for i in range(26): t[0x1a+i]=chr(65+i)
    def seq(start,chars):
        for i,c in enumerate(chars): t[start+i]=c
    seq(0x34,"あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんゃゅょっ")
    seq(0x66,"がぎぐげござじずぜぞだぢづでど")
    seq(0x75,"ばびぶべぼ"); seq(0x7a,"ぱぴぷぺぽ")
    seq(0x7f,"アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンャュョッ")
    seq(0xb1,"ガギグゲゴザジズゼゾダヂヅデド"); seq(0xc0,"バビブベボ"); seq(0xc5,"パピプペポ")
    seq(0xca,"！？。ー…＋"); seq(0xd0,"ぁぃぅぇぉァィゥェォ・")
    t[0xdb]='（'; t[0xdc]='）'; t[0xdd]='▼'; t[0xde]='_'
    return t
CH=build()
