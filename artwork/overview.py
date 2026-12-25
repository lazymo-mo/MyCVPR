"""Research design, system overview and the information passed between stages."""
from art import *


@figure(1,'utterance',110)
def speech(s):
    a=s.panel()
    signals=[
        [1,3,7,9,4,6,3,1,2,5,10,14,8,11,5,2,1,3,7,4,3,6,11,7,3,1,2,6,9,5,8,4,2,1,1],
        [1,3,5,6,12,7,4,5,3,1,2,7,10,8,13,6,3,2,5,3,7,3,1,1,2,3,6,9,6,4,11,14,8,10,6,2,4,9,7,4,2,5,7,5,4,2,1,1]]
    for x,title,c in [(39,'交代安排',INK),(106,'停顿 2.0 秒',GRAY),(185,'补充担忧',TD)]:
        a.txt(x,7.6,title,7.4,c,bold=True)
    a.rect(76,18,60,36,WASH)
    a.seg(2,36,234,36,'#8E9DA6',.5)
    for (lo,hi,c),v in zip([(4,74,EDGE),(138,232,T)],signals):
        for x,delta in zip(np.linspace(lo,hi,len(v)),v):
            a.seg(x,36-delta,x,36+delta,c,1.18)
    for x in (76,136): a.seg(x,18,x,54,LIGHT,.55)
    a.seg(124,17,124,64,R,.85,DASH)
    a.rect(2,64,122,17,PEACH)
    a.seg(124,64,124,81,R,1)
    a.txt(63,72.5,'自然停顿    1.6 秒收句',7.05,RD,bold=True)
    a.rect(136,64,98,17,WHITE,GRAY,.55,DASH)
    a.txt(185,72.5,'本轮未收录',6.95,GRAY)
    a.rect(2,89,232,18,PALE)
    a.txt(118,98,'耐心等待    2.8 秒阈值，保留完整发言',7.05,TD,bold=True)


@figure(3,'mean-pair',127)
def mean(s):
    a=s.panel()
    a.title('正向分数与负向分数之差')
    a.right(233,7,'$p_+ - p_-$',7.9)
    x=axis_map(-.2,.7,37,223)
    a.seg(x(-.2),28,x(.74),28,LIGHT,.5)
    a.axis(x,[-.2,0,.2,.4,.6],28,31,21)
    a.seg(x(0),29,x(0),88,GRAY,.65)
    mean=.275
    for y,name in [(45,'同向'),(78,'相反')]:
        a.left(2,y,name,7,bold=True)
        a.seg(36,y,233,y,LIGHT,.5)
    a.seg(x(-.15),78,x(.7),78,TM,1.25)
    a.seg(x(mean),46,x(mean),78,EDGE,.6,DASH)
    for u,v,c in [(-.15,78,R),(.7,78,T),(mean,45,INK)]:
        a.mark(x(u),v,c,2.7)
    a.mark(x(mean),78,INK,2.8,'D',True)
    a.txt(x(mean),36.4,'H 与 T 重合',6.85)
    a.txt(x(-.15),66,'T  −0.15',6.95,RD)
    a.right(233,66,'H  +0.70',6.95,TD)
    a.txt(x(mean),93,'均值  +0.275',7.05,INK,bold=True)
    a.rect(2,105,232,19,WASH)
    a.txt(118,114.5,'两组的 HT 分数均为  (0.300, 0.125, 0.575)',7.1)


@figure(5,'protocol',147)
def protocol(s):
    a,b=s.row(widths=[99,125.25],gap=12)
    a.label('同片输入组合')
    b.label('两套中文数据的转写')
    for u,t in zip([13,40,63,88],['输入','声音','画面','文字']):
        a.txt(u,25,t,6.7,GRAY)
    for u,t in zip([27.5,97.5],['参考方案','本机方案']):
        b.txt(u,25,t,6.7,GRAY)
    for i,lab in enumerate(COND):
        y=43+i*18.5
        a.left(1.5,y,lab,6.85)
        for j,x in enumerate([40,63,88]):
            if (j+i)==3:
                a.seg(x-3.8,y,x+3.8,y,GRAY,.88)
            else:
                a.line([(x-3.1,y),(x-1,y+2.4),(x+3.6,y-3.1)],TD,1.1)
        if i in (0,2):
            b.rect(1,y-8,b.w-2,16,PALE)
            b.to(54,y,71,y,T)
        b.txt(27.5,y,'关闭' if i==1 else '附带文字')
        b.txt(97.5,y,['自动转写','关闭','自动转写','附带文字'][i],7,TD if i in (0,2) else INK,bold=i in (0,2))
    for p,top,bottom in [(a,'固定转写，比较方法','LT 或 C2 减去 L'),(b,'固定方法，比较转写','本机得分减去参考得分')]:
        p.seg(1,33,p.w-1,33,LIGHT,.55)
        p.seg(1,112,p.w-1,112,LIGHT,.55)
        p.txt(p.w/2,123,top,7.15,TD if p==b else INK,bold=True)
        p.txt(p.w/2,137,bottom,6.8)


@figure(6,'route',215,True)
def route(s):
    # L and H are two readouts of the same encoder. T has its own input path.
    a,b=s.row(gap=23,h=215)
    a.label('Light-MER 增强研究','同一语段的三路判断')
    b.label('反馈驱动的情绪调节','由用户决定是否采用识别结果')
    a.rect(1,21,109,78,WHITE,LIGHT,.7)
    a.rect(1.4,21.4,108.2,17.5,WASH)
    a.txt(55.5,30,'冻结 Light-MER 主干',7.3,INK,bold=True)
    a.txt(14,52,'L',8.4,INK,bold=True)
    a.left(25,52,'标签词元读出（主基线）',7)
    a.seg(7,64,104,64,LIGHT,.6)
    a.rect(1.4,64.4,108.2,34.2,FOG)
    a.txt(14,81,'H',8.4,BD,bold=True)
    a.left(25,75,'冻结特征线性分类头',7.0,BD,bold=True)
    a.left(25,87,'4,100 维输入，三分类',6.9)
    a.rect(1,112,109,77,PALE,T,.7)
    a.txt(55.5,124,'T   复合教师',7.7,TD,bold=True)
    a.txt(55.5,142,'大模型表征与桌面特征\n7 种组合，14 个分类头',7,leading=11)
    a.seg(10,158,101,158,TM,.55)
    a.txt(55.5,173,'按可用模态选取一对分类头\n加权融合，形成初判',6.95,TD,leading=11)
    a.rect(132,21,103,121,WHITE,T,.73)
    a.rect(132.4,21.4,102.2,18.6,PALE)
    a.txt(183.5,31,'C2   共识与条件复核',7.4,TD,bold=True)
    a.txt(183.5,49,'筛选改判候选',7.2,INK,bold=True)
    a.txt(183.5,62,'L、H、HT 支持同一新类别',7)
    a.txt(183.5,74,'HT 为 H 与 T 的等权融合',6.75,TD)
    a.to(183.5,83,183.5,92,T,.77)
    a.txt(183.5,100,'按条件复核',7.2,INK,bold=True)
    a.txt(183.5,120,'转向中性、缺音频\n负向转正向',7,leading=11.5)
    for y in (52,81,150.5):
        a.seg(110,y,121,y,EDGE,.76)
    a.seg(121,52,121,150.5,EDGE,.76)
    a.mark(121,81,EDGE,1.16)
    a.to(121,67,132,67,EDGE,.83)
    a.mark(121,67,EDGE,1.16)
    a.to(183.5,142,183.5,155,T,.83)
    a.node(132,155,103,34,'保留初判或改判','形成语段识别摘要','on',heavy=True,fs=7.2,lead=11.8)
    # The arrow carries the selected utterance summary. Self-report can bypass it.
    b.node(1,21,111,34,'核对识别摘要','确认、纠正或忽略','open',heavy=True,fs=7.25,lead=12)
    b.node(124,21,111,34,'直接自述感受','可跳过音视频识别','open',heavy=True,fs=7.25,lead=12)
    c=s.layer()
    c.arrow([(235,172),(247.5,172),(247.5,38),(260,38)],T,.9)
    for x in (56.5,179.5):
        b.to(x,55,x,67,T,.78)
    b.node(1,67,234,33,'活动推荐与改选','按感受与偏好推荐，优先采用用户本次选择','on',fs=7.4,heavy=True,lead=12)
    b.to(118,100,118,112,T,.78)
    b.node(1,112,234,33,'练习执行与局部修订','允许暂停或细化任务，保留已完成与已跳过的步骤','on',fs=7.4,heavy=True,lead=12)
    b.to(118,145,118,157,T,.78)
    b.node(1,157,234,32,'复测与后续回应','困扰评分上升或自述更不舒服时，优先建议暂停','on',fs=7.4,heavy=True,lead=12)
    for p,text in [(a,'以 L 为基准，同片检验教师与复核的作用'),
                   (b,'固定识别摘要，分别核对建议、实际活动与复测提示')]:
        p.seg(1,197,235,197,LIGHT,.6)
        p.left(2,206,'验证',6.9,TD,bold=True)
        p.left(25,206,text,6.9)


def icon(a,x,y,kind,c):
    """Outline glyphs denote data types and operations, not measurements."""
    if kind=='levels':
        for i,h in enumerate((3,5,9,4,2,6,8,4,2)):
            a.seg(x-10+i*2.5,y-h,x-10+i*2.5,y+h,c,1.16)
    elif kind=='grid':
        for i in range(4):
            for j in range(3): a.rect(x-9.5+5*i,y-7+5*j,3.25,3.25,tint(c,[.38,.65,.94][(i+2*j)%3]))
    elif kind=='merge':
        for i in (-1,0,1):
            a.mark(x-9,y+7*i,c,1.65,'o',True)
            a.seg(x-7,y+7*i,x+1,y,c,.72)
        a.mark(x+1,y,c,1.45)
        a.to(x+2,y,x+11,y,c,.85,head=3)
    elif kind=='report':
        a.line([(x-10,y-8),(x-10,y+8),(x+11,y+8)],c,.83)
        for i,h in enumerate([11,6,14]): a.rect(x-7+6*i,y+6-h,3.8,h,c)
    elif kind=='screen':
        a.rect(x-11,y-8,22,14,'none',c,.85,z=2)
        a.seg(x,y+6,x,y+9,c,.9)
        a.seg(x-5,y+9,x+5,y+9,c,1)
        a.line([(x-8,y-1),(x-4,y-1),(x-2,y-5),(x+1,y+3),(x+3,y-1),(x+8,y-1)],c,.82)
    elif kind=='voice':
        a.line([(x-10,y-7),(x+10,y-7),(x+10,y+5),(x-2,y+5),(x-7,y+10),
                (x-7,y+5),(x-10,y+5),(x-10,y-7)],c,.83)
        for i in (-4,0,4): a.mark(x+i,y-1,c,.98)
    elif kind=='check':
        a.mark(x,y,c,8.8,'o',True,.87,z=2)
        a.line([(x-4.6,y),(x-1.3,y+3.3),(x+4.9,y-3.7)],c,1.2,z=4)
    elif kind=='list':
        for j in [-6,0,6]:
            a.rect(x-10,y+j-1.65,3.3,3.3,'none',c,.75,z=2)
            a.seg(x-4,y+j,x+10,y+j,c,.83)
    elif kind=='adjust':
        for j,v in enumerate((-3,6,-6)):
            a.seg(x-10,y-6+j*6,x+10,y-6+j*6,c,.85)
            a.mark(x+v,y-6+j*6,c,1.8,'o',True)
    elif kind=='cycle':
        for alpha in (0,np.pi):
            angles=np.linspace(alpha-.9,alpha+1.6,40)
            a.arrow(list(zip(x+8*np.cos(angles),y+8*np.sin(angles)))[:-7]+[(x+8*np.cos(angles[-1]),y+8*np.sin(angles[-1]))],c,.86,head=3)


@figure(7,'architecture',186,True)
def architecture(s):
    a,b=s.column(gap=24,heights=[73,89])
    a.label('语段采集与情绪量化','本机处理')
    b.label('本人核对与自适应调节')
    top=[('levels','语段采集','导入 · 观察 · 语音'),
         ('grid','多模态特征提取','Light-MER 与教师'),
         ('merge','C2 情绪识别','L、H、T → 共识与复核'),
         ('report','情绪量化','支持分数与分歧'),
         ('screen','结果展示','查看并选择语段')]
    bot=[('voice','用户直接自述','跳过采集与识别'),
         ('check','用户确认与纠正','确定当前感受'),
         ('list','自适应调节推荐','结合感受与偏好'),
         ('adjust','练习执行与调整','按当前计划进行'),
         ('cycle','复测与反馈','前后自评与体验')]
    for layer,nodes in [(a,top),(b,bot)]:
        for i,(symbol,title,desc) in enumerate(nodes):
            x=43.5+102*i
            key=(i==2 if layer==a else i in (1,2,3))
            color=TD if key else EDGE
            if key: layer.rect(x-41,19,82,53,PALE)
            icon(layer,x,33,symbol,color)
            layer.txt(x,51,title,7.3,color,bold=True)
            layer.txt(x,63,desc,6.85)
            if i<4:
                extra=layer==b and i==0
                layer.to(x+41,44,x+61,44,T if layer==b else EDGE,.82,DASH if extra else '-')
    c=s.layer()
    c.line([(451.5,73),(451.5,84),(375,84)],GRAY,.65)
    c.txt(300,84,'选定语段后，仅传递经校验的摘要',6.95)
    c.arrow([(225,84),(145.5,84),(145.5,116)],GRAY,.65)
    for i,tag in enumerate(['手动改选','缩小任务或跳步','填写或跳过']):
        x=247.5+i*102
        b.txt(x,83,tag,6.6,TD)
        b.to(x,77,x,71,T,.63,DASH,2.65)


@figure(8,'pause-replay',149)
def pause(s):
    a=s.panel()
    a.title('首段人声','首段结束后的时间（秒）')
    x=axis_map(0,5.152,72,233)
    a.seg(72,29,233,29,LIGHT,.6)
    a.axis(x,range(6),29,33,22)
    a.seg(72,34,72,114,GRAY,.6)
    for i,(mode,blocks,time) in enumerate([('自然',37,3.936),('自然',38,1.632),('耐心',38,5.152)]):
        y=45+29.4*i
        a.left(2,y,f'{mode}   {blocks} 块',6.95)
        a.rect(53,y-4.5,19,9,GRAY)
        a.rect(x(0),y-4.5,x(time)-x(0),9,WASH)
        heard=time>63*.032
        a.rect(x(63*.032),y-4.5,x(73*.032)-x(63*.032),9,T if heard else WHITE,'none' if heard else R,.73,DASH)
        a.seg(x(time),y-6.5,x(time),y+6.5,R,1.15)
        a.right(x(time),y+13.7,f'{time:.3f}',6.8,RD)
    for x0,tag,c in [(2,'开头',GRAY),(52,'续说',T),(100,'未收进本句',WHITE),(191,'收句',R)]:
        if c==R: a.seg(x0+4,131,x0+4,143,R,1.15)
        else: a.rect(x0,133,10,7,c,R if c==WHITE else 'none',.72,DASH)
        a.left(x0+14,137,tag,6.85)


@figure(9,'agreement',105)
def directions(s):
    a=s.panel()
    for x,t in zip([20,60,100,156,213],['声音','画面','文字','明确方向','分歧标记']): a.txt(x,8,t,7.05,bold=True)
    a.seg(1,17,235,17,LIGHT,.6)
    rows=[['负向','缺失','负向','{−1}'],['暂缓','缺失','负向','{−1}'],
          ['负向','正向','负向','{−1, +1}'],['中性','暂缓','正向','{0, +1}']]
    for i,row in enumerate(rows):
        y=29+i*21.3
        for x,lab in zip([20,60,100],row):
            empty=lab in ('缺失','暂缓')
            a.rect(x-17.5,y-8.1,35,16.2,WHITE if empty else WASH,GRAY if empty else 'none',
                   .52,DASH if lab=='缺失' else '-')
            a.txt(x,y,lab,6.9,GRAY if empty else INK)
        a.txt(156,y,row[3],7.3)
        a.rect(193,y-8.1,40,16.2,PEACH if i>=2 else PALE)
        a.txt(213,y,'有   1' if i>=2 else '无   0',7,RD if i>=2 else TD,bold=True)


@figure(10,'transfer',137)
def transfer(s):
    a=s.panel()
    a.left(2,8,'本机处理',7.7,bold=True)
    a.left(172,8,'授权联网',7.7,bold=True)
    a.seg(2,18,149,18,LIGHT,.6)
    a.seg(172,18,234,18,LIGHT,.6)
    a.seg(159,3,159,133,LIGHT,.6)
    for i,(u,v) in enumerate([('识别摘要','核对与练习'),('文字或转写','对话正文'),('本地引导','展示或朗读')]):
        y=28+40*i
        mode='on' if i==2 else ''
        a.node(2,y,63,24,u,mode=mode)
        a.node(86,y,63,24,v,mode=mode)
        a.to(65,y+12,86,y+12,T if i==2 else EDGE)
    a.to(33.5,92,33.5,108,T)
    a.txt(203,42,'另行授权后可附加\n方向与分歧标记',6.85,GRAY,leading=11)
    a.node(172,65,62,30,'DeepSeek','生成回复','open',heavy=True)
    a.to(149,80,172,80,GRAY,.67,DASH)
    a.arrow([(203,95),(203,120),(149,120)],GRAY,.67,DASH)


@figure(2,'feedback',102)
def feedback(s):
    a=s.panel()
    for x,t in zip([66,136,206],['带入识别','纠正感受','改选练习']):
        a.txt(x,8,t,7.1,bold=True)
    a.seg(1,18,235,18,LIGHT,.6)
    for y,t in [(31,'原始判断'),(58,'当前感受'),(86,'练习方案')]: a.left(1,y,t,6.8,GRAY)
    a.rect(38,23,196,16,WASH)
    a.txt(136,31,'偏负向，原始记录保留',6.85)
    for i,names in enumerate([['偏负向','紧张','紧张'],['声音休息','感官引导','任务拆解']]):
        for j,t in enumerate(names):
            x,y=38+70*j,48+28*i
            edited=(j==1 or (j==2 and i==1))
            a.node(x,y,56,20,t,mode='focus' if edited else '',heavy=edited)
            if j<2: a.to(x+56,y+10,x+70,y+10,EDGE,.63)
