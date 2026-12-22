"""Personal feedback, practice execution and post-session assessment."""
from art import *


@figure(26,'reg-flow',145,True)
def flow(s):
    labels=['核对依据','预选活动','启动会话','更新进度','比较变化','给出反馈']
    bodies=['确认、忽略\n或本人纠正','默认映射\n档案与手选','生成计划\n记录前测',
            '调节声音\n推进或修订','检查缺测\n计算差值','先暂停、追问\n或提供改选']
    inputs=['摘要或自述','偏好与改选','明确开始','步骤反馈','前后自评','主观体验']
    bounds=['保留原判断','等待开始','前测可空','保留已处理项','允许跳过','不自动重启']
    axes=s.row(3,14,h=116,x=10)
    link=s.layer()
    for j,(a,h) in enumerate(zip(axes,['开始前 · 选择练习','执行中 · 响应操作','结束后 · 决定如何回应'])):
        a.label(h)
        a.seg(1,17,a.w-1,17,LIGHT,.6)
        w=(a.w-14)/2
        for k,x in enumerate([0,w+14]):
            i=2*j+k
            a.txt(x+w/2,29,inputs[i],6.95,TD)
            a.to(x+w/2,37,x+w/2,47,T)
            a.node(x,47,w,43,labels[i],bodies[i],mode='on' if k else '',heavy=True,lead=10.4)
            a.seg(x+w/2,90,x+w/2,98,GRAY,.5)
            a.txt(x+w/2,106,bounds[i],6.55,GRAY)
            if i<5: a.to(x+w,68.5,x+w+14,68.5)
    link.line([(485,68.5),(492,68.5),(492,130),(348,130)],GRAY,.63,DASH)
    link.txt(247.5,130,'再试时清空手选与评分，按当前感受和档案重新推荐',6.85,GRAY)
    link.arrow([(147,130),(3,130),(3,68.5),(10,68.5)],GRAY,.63,DASH,3.25)


@figure(27,'reg-correction',181,True)
def correction(s):
    a,b=s.row(gap=85)
    a.label('识别摘要待确认','预选声音休息')
    b.label('本人自述生效','预选感官引导')
    a.photo(1,20,203,203*516/684,'gyty-reg-cue.png')
    b.photo(1,20,203,203*312/684,'gyty-reg-self.png')
    b.rect(1,123,203,50,PALE)
    b.txt(102.5,140,'当前依据为本人填写的“紧张”',7.1,TD,bold=True)
    b.txt(102.5,156,'保留原始记录中的偏负向判断',6.85)
    c=s.layer()
    c.txt(247.5,75,'“我其实很紧张”',7.45,bold=True)
    c.to(216,89,279,89,T,1,head=4.7)
    c.txt(247.5,110,'更新感受\n重新计算推荐',6.85,GRAY,leading=12)


@figure(29,'reg-choice',137)
def choice(s):
    a=s.panel()
    a.title('本次选择 m','档案偏好 p')
    xs=[69,115,161,207]
    for x,t in zip(xs,['自动','B  声音休息','G  感官引导','K  任务拆解']):
        a.txt(x,24,t,6.7,GRAY)
    for i,row in enumerate(['未改选','B','G','K']):
        y=43+20.6*i
        a.txt(21,y,row,7.1,bold=i!=0)
        for j,x in enumerate(xs):
            selected=row if i else ['B','B','G','K'][j]
            a.rect(x-21.7,y-9.1,43.4,18.2,PALE if i else (WASH if j else FOG),
                   TD if i==3 and j==1 else 'none',1)
            a.txt(x,y,selected,7.5,TD if i else INK,bold=i==3 and j==1)
    a.left(2,127,'默认 B。框内为档案偏好声音休息、本次改选任务拆解。',6.85,GRAY)


@figure(30,'reg-states',172,True)
def states(s):
    a=s.panel()
    a.node(3,61,78,52,'准备 Q','核对感受、改选\n前测可留空','open',heavy=True,lead=11)
    a.rect(116,5,148,128,'none','#8AC4BD',.65)
    a.txt(190,16,'执行 E',7.85,TD,bold=True)
    a.node(134,28,112,34,'运行 E₀','推进、修订或调整声音','on',heavy=True)
    a.node(134,90,112,32,'任务暂停 E₁','保留位置，冻结计时',heavy=True)
    a.arrow([(81,87),(98,87),(98,45),(134,45)])
    a.txt(98,35,'开始',6.85)
    for x,t,c,dy in [(151,'暂停',EDGE,1),(213,'恢复或对话推进',T,-1)]:
        a.seg(x,76-dy*14,x,76-dy*7,c,.75)
        a.txt(x,76,t,6.7,c)
        a.to(x,76+dy*7,x,76+dy*14,c,.75,head=3.1)
    a.node(319,61,72,52,'复测 A','后测与体验\n可跳过','open',heavy=True,lead=11)
    a.node(424,61,68,52,'结果 R','展示变化\n提供下一步','on',heavy=True,lead=11)
    for y,off,v,w,c in [(76,-10,'正常结束','提交',EDGE),(98,10,'主动停止','跳过',R)]:
        a.to(264,y,319,y,c)
        a.txt(291.5,y+off,v,6.75,c)
        a.to(391,y,424,y)
        a.txt(407.5,y+off,w,6.75)
    for x,t in [(42,'更新准备信息'),(355,'补充或修改评分')]:
        a.arrow([(x-19,61),(x-19,33),(x+19,33),(x+19,61)],T)
        a.txt(x,23,t,6.9,TD)
    a.to(458,61,458,34)
    a.txt(458,23,'返回原入口',6.85)
    a.txt(377,128,'到时仅提示复测，可继续当前练习',6.8,GRAY)
    a.line([(458,113),(458,156),(320,156)],GRAY,.68,DASH)
    a.txt(250,156,'再试一次，清空评分并重新预选',7,GRAY)
    a.arrow([(181,156),(42,156),(42,113)],GRAY,.68,DASH)


@figure(31,'reg-clock',168)
def clock(s):
    a=s.panel()
    a.title('有效用时 e(t)（秒）','预留 60 秒')
    x=axis_map(0,82,24,225)
    y=axis_map(0,70,125,20)
    a.rect(x(20),20,x(35)-x(20),105,WASH)
    a.line([(24,20),(24,125),(225,125)],EDGE,.66)
    for v in [0,20,40,60]:
        a.seg(20,y(v),24,y(v))
        a.right(15,y(v),v,6.65,GRAY)
    for u in [0,20,35,68,75,82]:
        a.seg(x(u),125,x(u),128)
        a.txt(x(u),136,u,6.7,RD if u==75 else GRAY)
    a.seg(24,y(60),225,y(60),R,.65,DASH)
    a.seg(x(75),y(60),x(75),125,R,.65,DASH)
    a.line([(24,125),(x(20),y(20)),(x(35),y(20)),(x(82),y(67))],T,1.38)
    for t in [20,35,68,75,82]:
        a.mark(x(t),y(20 if t==20 else t-15),T,2.15)
    a.txt(x(27.5),65,'暂停\n15 秒',6.95,INK,leading=11)
    a.left(27,26,'倒计时归零',6.75,RD)
    a.line([(x(68),y(53)+4),(x(68),96),(x(68)-11,96)],GRAY,.55)
    a.right(x(68)-15,96,'余 7 秒',6.85)
    a.left(2,157,'计入 67 秒',7.05,TD,bold=True)
    a.right(234,157,'开始后经过的时间 t（秒）',6.9)


@figure(32,'reg-revision',179,True)
def revision(s):
    a,b=s.row(gap=21)
    a.label('局部修订','任务拆解 · 第 2 步')
    b.label('同一会话中的页面')
    for i,(top,mid,bottom) in enumerate([('确认卡点\n已完成','保留进度','确认卡点\n已完成'),
               ('做一个可\n检查的动作','“再小一点”','只找到\n一个入口'),('看看下一步\n待处理','沿用后续','看看下一步\n待处理')]):
        x=1+84*i
        a.txt(x+33.5,31,f'第 {i+1} 步',7.05,bold=True)
        a.node(x,42,67,35,top,mode='cool' if i==1 else '')
        a.node(x,113,67,35,bottom,mode='focus' if i==1 else '',heavy=i==1)
        if i<2:
            for y in (59.5,130.5): a.to(x+67,y,x+84,y)
        col=T if i==1 else GRAY
        ls='-' if i==1 else DASH
        a.seg(x+33.5,77,x+33.5,87,col,.68,ls)
        a.txt(x+33.5,95,mid,6.8,TD if i==1 else GRAY)
        a.to(x+33.5,103,x+33.5,113,col,.68,ls)
    a.txt(a.w/2,166,'修订前后 k = 1，版本 v 从 2 增至 3',6.85,GRAY)
    for n,y,f,h in [(2,19,'a',254),(3,106,'b',206)]:
        ht=193*h/604
        b.txt(18,y+ht/2,f'v = {n}',7.35,TD if n==3 else GRAY,bold=True)
        b.photo(42,y,193,ht,'gyty-reg-step-'+f+'.png')


@figure(33,'reg-review',201,True)
def review(s):
    a,b=s.row(gap=16,widths=[212,267])
    a.label('两次自评均已填写')
    b.label('复测决策顺序','按首次满足的条件返回')
    for i in range(11):
        x=30+12.6*i
        a.txt(x,171,i,6.6,GRAY)
        a.right(19,156-12.6*i,i,6.6,GRAY)
        for j in range(11):
            y=156-12.6*j
            col=PALE if j<i else (PEACH if j>i else '#A6B4BF')
            focus=i==6 and j in (4,7)
            a.rect(x-5.85,y-5.85,11.7,11.7,col,(RD if j>i else TD) if focus else 'none',.95)
            if focus: a.txt(x,y,j,7.2,RD if j>i else TD,bold=True)
    a.txt(6,93,'后测评分',6.9,angle=90)
    a.txt(93,189,'前测评分',6.9)
    for j,(lab,col) in enumerate(zip(['上升','持平','下降'],[PEACH,'#A6B4BF',PALE])):
        a.rect(169,67+21*j,9,9,col)
        a.left(183,71.5+21*j,lab,6.8)
    paths=[('跳过复测','本次不比较'),('报告更不舒服\n或困扰上升','先暂停并询问'),
           ('报告有帮助','询问有用之处')]
    for i,(pred,outcome) in enumerate(paths):
        y=36+i*44
        b.node(2,y-13.5,104,27,pred,mode='loss' if i==1 else '')
        b.node(169,y-13.5,96,27,outcome,mode='loss' if i==1 else 'on',heavy=True)
        b.to(106,y,169,y,EDGE)
        b.txt(137.5,y-8,'是',6.7)
        if i<2:
            b.to(54,y+13.5,54,y+30.5)
            b.left(61,y+22,'否',6.65)
    b.node(169,154.5,96,27,'继续聊或换方法',mode='on',heavy=True)
    b.arrow([(54,137.5),(54,168),(169,168)])
    b.txt(110,159,'否，未变或还不确定',6.65)
