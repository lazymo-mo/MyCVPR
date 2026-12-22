"""Engineering boundaries, timestamp-aligned images and verification."""
from itertools import permutations
from art import *

DATA = json.loads(Path(__file__).with_name('measurements.json').read_text(encoding='utf8'))


@figure(51,'desktop',208,True)
def desktop(s):
    a=s.panel()
    a.title('Windows 本机的采集、推理与交互','演示回放读取已有结果，跳过推理进程')
    a.seg(2,16,493,16,LIGHT,.6)
    for i,(title,body) in enumerate([('导入文件','所选整段与文字'),('实时观察','发言区间与可用帧'),('语音陪伴','单轮声音与转写')]):
        y=24+i*40
        a.node(2,y,86,31,title,body,heavy=True)
        a.to(88,y+15.5,109,y+15.5)
    for x,w,title,desc in [(109,129,'Python 后台与推理进程','PyAV 封装与时间戳对齐'),
                             (260,99,'PySide6 窗口','按来源显示'),(402,91,'调节页面','Qt WebEngine')]:
        a.rect(x,24,w,111,WHITE,T if x==402 else '#A1AEB7',.7)
        a.txt(x+w/2,36,title,7.5,TD if x==402 else INK,bold=True)
        a.txt(x+w/2,51,desc,6.9,GRAY)
    for x in (173.5,309.5,447.5): a.to(x,59,x,69)
    a.txt(173.5,77,'转写、特征与模态标记',7)
    a.to(173.5,85,173.5,96)
    a.txt(173.5,105,'轻量侧 L、H 与教师 T')
    a.txt(173.5,121,'共识与 C2 条件复核',7.2,TD,bold=True)
    a.to(238,77,260,77)
    a.txt(309.5,77,'选择区间与发言')
    a.to(309.5,85,309.5,96)
    a.txt(309.5,105,'校验识别摘要',7.15,TD,bold=True)
    a.txt(309.5,121,'保留原始判断',6.85,GRAY)
    a.to(359,77,402,77)
    a.txt(380.5,67,'Qt 通道',6.7,GRAY)
    for j,t in enumerate(['确认或纠正','练习与复测','本地引导','对话授权']):
        a.txt(447.5,77+14.5*j,t)
    a.arrow([(447.5,135),(447.5,149),(294,149),(294,167)])
    a.right(283,149,'用户主动发送的消息与获准附加的字段',6.85,GRAY)
    a.node(2,167,121,35,'本机语音合成','Qwen3-TTS 或系统音色','on',heavy=True)
    a.node(182,167,131,35,'Node.js 本机网关','按次授权，校验返回内容','on',heavy=True)
    a.to(182,187,123,187)
    a.txt(152.5,178,'所选回复',6.65)
    a.node(402,167,91,35,'外部服务','DeepSeek 对话','open',heavy=True)
    a.to(313,178,402,178,GRAY,.76,DASH)
    a.to(402,192,313,192,GRAY,.76,DASH)
    a.txt(357.5,170,'请求',6.7,GRAY)
    a.txt(357.5,200,'回复',6.7,GRAY)


@figure(53,'turns',219,True)
def turns(s):
    a=s.panel()
    for y,height,fc in [(24,78,WASH),(105,64,tint(T,.075)),(172,45,tint(R,.078))]:
        a.rect(2,y,491,height,fc)
    for x,lbl in zip([50,178,316,450],['采集与转写','串行复核队列','发言列表与选择','调节页']):
        a.txt(x,10,lbl,7.6,bold=True)
        a.seg(x,20,x,216,'#A8B4BD',.62)
        a.mark(x,20,EDGE,1.25)
    for x,y,u,t,col in [(50,48,178,'第一句入队 K₁',EDGE),(50,71,178,'第二句入队 K₂',EDGE),
                         (178,94,316,'第一句完成，更新 K₁',EDGE),(178,137,316,'第二句完成，只更新 K₂',EDGE),
                         (316,160,450,'送入第一句的摘要',T),(316,191,178,'撤权，取消后续任务',R)]:
        a.to(x,y,u,y,col,.85)
        a.txt((x+u)/2,y-8.6,t,7,RD if col==R else (TD if col==T else INK))
    a.txt(247,45,'先登记编号，再接收结果',6.8,GRAY)
    a.txt(383,60,'跟随最新发言\n第二句仍在等待',6.85,GRAY,leading=13)
    a.arrow([(316,112),(344,112),(344,125),(316,125)],T,.85)
    a.left(353,118.5,'用户固定 K₁',7,TD,bold=True)
    a.txt(114,139,'短时趋势仍在更新\n所选区间保持不变',6.9,GRAY,leading=13)
    a.seg(178,211,306,211,R,.83,DASH)
    for q in (-1,1): a.seg(309,211+q*3.1,315,211-q*3.1,R,1.05)
    a.txt(243,203,'旧会话事件迟到',6.75,RD)
    a.txt(383,188,'旧判断不再可选',7,RD)
    a.txt(383,203,'可直接自述',6.9,GRAY)


@figure(54,'order-check',161)
def order_check(s):
    a=s.panel()
    a.left(1,8,'返回顺序',7.15,bold=True)
    a.left(1,23,'返回次数',6.7,GRAY)
    for j,x in enumerate([75,140,205]):
        a.txt(x,8,f'选第 {j+1} 句',7.1,bold=True)
        for t in range(3): a.txt(x+18.7*(t-1),23,t+1,6.6,GRAY)
    outcomes=DATA['54'][0][1:]
    assert len(outcomes)==54
    for i,order in enumerate(permutations([1,2,3])):
        y=39+19*i
        a.txt(19.5,y,' → '.join(map(str,order)),6.75)
        for j,chosen in enumerate([1,2,3]):
            for t in range(3):
                v=outcomes[9*i+j*3+t]
                assert v==('正中负'[j] if chosen in order[:t+1] else '待')
                x=75+j*65+18.7*(t-1)
                a.rect(x-8.65,y-8.4,17.3,16.8,PALE if v!='待' else WASH)
                a.txt(x,y,v,7,TD if v!='待' else GRAY)
    a.left(1,153,'待表示尚未完成。正、中、负为实际带入的方向。',6.65,GRAY)


@figure(55,'video-frames',313,True)
def video_frames(s):
    a,b=s.row(widths=[185,300],gap=10)
    a.label('原片与取帧时刻')
    b.label('L、H 共用的人脸输入','按时间从左到右排列')
    frames=DATA['55']
    for i,topic in enumerate(['双人对话','立式话筒前发言','手持话筒发言']):
        source,stamp=frames[i]
        y=20+i*98
        a.photo(1,y,183,76,'video/'+source+'.jpg')
        a.txt(92.5,y+86,f'{source[0].upper()}      {topic}     {stamp:.2f} s',6.9)
        for j,(file,ts) in enumerate(frames[3+4*i:7+4*i]):
            x=3.75+j*75
            b.photo(x,y+4.25,67.5,67.5,'video/'+file+'-face.png')
            if file==source:
                assert stamp==ts
                b.rect(x-1.55,y+2.70,70.6,70.6,'none',T,1.15,z=4)
            b.txt(x+33.75,y+86,f'{ts:.2f} s',6.95,TD if ts==stamp else GRAY,bold=ts==stamp)


@figure(56,'video-decisions',332,True)
def decisions(s):
    h=308
    for p,key,title,out in zip(s.row(gap=2),['b','d'],['样本 B','样本 D'],
            ['L、H、HT 与 T 同判正向','中性候选通过，采用 HT']):
        p.label(title,out,x=7)
        p.photo(0,19,p.w,h,'gyty-ui-trace-'+key+'.png')


@figure(57,'video-times',166,True)
def video_times(s):
    a=s.panel()
    a.txt(234,8,'累计至指定时刻（秒）',7.55,bold=True)
    a.seg(80,18,386,18,LIGHT,.55)
    for x,t in [(14,'样本'),(53,'片长（秒）'),(419,'缓冲末点'),(473,'不同次数')]:
        a.txt(x,29,t,6.9,bold=True)
    for j in range(6): a.txt(105+j*51.5,29,f'{1.25*(j+1):.2f}',6.95,GRAY)
    a.seg(1,39,494,39,LIGHT,.6)
    a.seg(389,22,389,163,LIGHT,.6)
    checks=DATA['57']
    actual=checks[6:]
    assert len(actual)==34
    for i,(tag,secs,n) in enumerate(checks[:6]):
        y=51+20.3*i
        a.txt(14,y,tag,7.2,bold=True)
        a.txt(53,y,f'{secs:.3f}',7.05)
        a.txt(473,y,n,7.15,TD if n else GRAY,bold=True)
        sub=[r for r in actual if r[0].startswith(tag)]
        assert n==sum(t[-1] for t in sub)
        for key,_,j,no,yes,diff in sub:
            assert (no!=yes)==bool(diff)
            assert int(key[1:])==(round(1000*secs) if j==6 else 1250*(j+1))
            x=105+j*51.5 if j<6 else 419
            if diff: a.rect(x-23.5,y-8.3,47,16.6,PALE)
            a.txt(x,y,f'{no} → {yes}',7,TD if diff else GRAY,bold=bool(diff))


@figure(58,'endpoints',168,True)
def endpoints(s):
    a,b=s.row(widths=[300,178],gap=17)
    a.label('停顿与首次送入识别的内容','缓存时长（秒）')
    b.label('停顿 1.30 秒的同源对照')
    for x,t in zip([20,77,140,203,266],['停顿（秒）','固定 0.8 秒','自然停顿','耐心等待','手动收句']):
        a.txt(x,29,t,6.85,GRAY)
    rows=DATA['58']
    assert len(rows)==20
    for i in range(5):
        y=49+21.4*i
        a.txt(20,y,rows[4*i][0],7.05,bold=i==1)
        for j in range(4):
            stamp,seconds,out=rows[4*i+j]
            assert rows[4*i][0]==stamp
            c=RD if out=='仅前句' else TD
            a.rect(47+j*63,y-9.55,60,19.1,PEACH if c==RD else PALE)
            a.txt(77+j*63,y,f'{out}  {seconds:.2f}',6.8,c)
        if i==1: a.rect(1,y-10.64,298,21.28,'none',EDGE,.71,z=4)
    a.left(2,156,'手动组在播放完毕后收句。各行固定原片，仅更换策略。',6.65,GRAY)
    b.txt(89,29,'开头“明天就要上台答辩了”',7.05)
    b.seg(89,38,89,45)
    b.mark(89,45,EDGE,1.18)
    for x,title,when,what,out,col in [(42,'固定 0.8 秒','2.720','遗漏后文','中性',RD),
                                      (136,'自然停顿','9.440','保留“怕忘词”','偏负向',TD)]:
        b.arrow([(89,45),(x,45),(x,57)])
        b.txt(x,66,title,7.05,col,bold=True)
        b.txt(x,82,when+' 秒收句',6.85)
        b.to(x,91,x,107,col)
        b.txt(x,116,what,6.85,col)
        b.node(x-40,131,80,23,out,mode='loss' if col==RD else 'on',heavy=True)


@figure(59,'local-runtime',163)
def runtime(s):
    a=s.panel()
    a.title('处理时间（毫秒）')
    for x,t,c,m in [(97,'整句 8.02 秒',T,'o'),(171,'前句 2.14 秒',EDGE,'s')]:
        a.mark(x,7,c,2.1,m)
        a.left(x+6,7,t,6.95,c)
    x=axis_map(1,30,28,230)
    y=axis_map(400,900,130,22)
    a.line([(24,22),(24,130),(233,130)],EDGE,.68)
    for v in range(400,901,100):
        a.right(17,y(v),v,6.6,GRAY)
        a.seg(20,y(v),24,y(v),GRAY,.56)
    for v in [1,5,10,15,20,25,30]:
        a.seg(x(v),130,x(v),133,GRAY,.55)
        a.txt(x(v),140,v,6.6,GRAY)
    a.txt(127,155,'常驻后的测量轮次',6.85)
    full,partial=[row[1:] for row in DATA['59']]
    assert len(full)==len(partial)==30 and all(i>j for i,j in zip(full,partial))
    for lab,values,c,m,cy in [('整句',full,T,'o',63),('前句',partial,EDGE,'s',82)]:
        median=np.median(values)
        tail=sorted(values)[math.ceil(.95*len(values))-1]
        a.seg(25,y(median),233,y(median),c,.66,DASH)
        for i,v in enumerate(values): a.mark(x(i+1),y(v),c,1.86,m)
        a.left(31,cy,f'{lab}中位数  {median:.0f}     第 95 百分位  {tail:.0f}',6.9,TD if c==T else INK)


@figure(60,'author-observation',343,True)
def author_observation(s):
    """Saved frames, RMS from the same utterance, and the original C2 readout."""
    a,c=s.row(widths=[315,170],gap=10)
    a.label('作者本人出镜与同期录音','各段声幅使用同一刻度')
    c.label('现场逐句记录','原始界面局部')
    a.txt(19,25,'发言',7,GRAY)
    for j in range(3):
        a.txt(68+56*j,25,f'{25*(j+1)}%',7,GRAY)
    a.txt(266,25,'均方根幅度',7,GRAY)
    c.txt(85,25,'起始时刻、转写与 C2 方向',7,GRAY)
    energy=json.loads((IMAGE/'on-camera'/'rms.json').read_text(encoding='utf8'))
    assert [len(v) for v in energy]==[94,101,111,96]
    for i,data in enumerate(energy):
        assert min(data)>=0 and max(data)<.30
        y=39+77*i
        for p in (a,c):
            p.seg(1,y-3,p.w-1,y-3,LIGHT,.5)
        a.txt(18.5,y+26,f'第 {i+1} 段',7.55,INK,bold=True)
        a.txt(18.5,y+41,f'{.032*len(data):.3f} s',6.85,GRAY)
        for j in range(3):
            a.photo(41+56*j,y,54,69,f'on-camera/take{i+1}-q{j+1}.png')
        # The four envelopes use identical time and amplitude scales.
        xpos=lambda t: 235.5+21.2*t
        ypos=lambda v: y+53-157*v
        for v in [0,.15,.30]:
            a.right(232.5,ypos(v),f'{v:g}',6.1,GRAY)
            a.seg(xpos(0),ypos(v),xpos(3.6),ypos(v),LIGHT,.48)
        for sec in range(4):
            a.seg(xpos(sec),ypos(0),xpos(sec),ypos(.3),LIGHT,.4,DOT)
            a.txt(xpos(sec),y+62,'3 s' if sec==3 else str(sec),6.4,GRAY)
        path=[(xpos((j+.5)*.032),ypos(v)) for j,v in enumerate(data)]
        a.poly([(xpos(0),ypos(0)),*path,(xpos(.032*len(data)),ypos(0))],PALE)
        a.line(path,TD,.70)
        c.photo(0,y-1,170,71,f'on-camera/take{i+1}-result.png')


@figure(61,'author-feedback',303,True)
def author_feedback(s):
    """Unaltered interface regions from the file replay and the feedback example."""
    a,b=s.row(gap=15,h=149)
    c,d=s.row(gap=15,y=155,h=148)
    a.label('从默认建议到本人自述','偏负向判断保留')
    b.label('查看推荐依据','以本人填写的感受为准')
    c.label('启动感官引导','第一步')
    d.label('提前结束并复测','操作示例')
    a.photo(1,32,58,50,'on-camera/default.png')
    a.photo(0,98,60,32,'on-camera/report.png')
    a.seg(64,29,64,136,LIGHT,.55)
    a.photo(69,26,171,113,'on-camera/state.png')
    b.photo(1,16,238,133,'on-camera/reason.png')
    c.photo(14,15,212,132,'on-camera/prompt.png')
    d.photo(34,15,172,132,'on-camera/rating.png')


@figure(62,'tradeoff',219)
def tradeoff(s):
    a,b=s.column(gap=12,y=19)
    overlay=s.layer()
    for x,txt,c in [(2,'提高',T),(67,'持平','#C2CCD1'),(134,'降低',R)]:
        overlay.rect(x,4,8,6,c)
        overlay.left(x+12,7,txt)
    overlay.right(234,7,'组数',6.7,GRAY)
    groups=[(18,0,2),(16,0,4),(4,4,12),(4,0,16),(4,0,0),(4,0,0),(3,1,0),(2,0,2)]
    for i,(p,title,k) in enumerate([(a,'历史五套',20),(b,'EmotionTalk 复测',4)]):
        p.label(title,f'{k} 组')
        for j,(name,nums) in enumerate(zip(['对 L   准确率','对 L   Macro-F1','对 C   准确率','对 C   Macro-F1'],groups[i*4:i*4+4])):
            assert sum(nums)==k and [v for v in nums if v]==DATA['62'][4*i+j][1:]
            y=25+j*19.8
            p.left(1.6,y,name,6.85)
            u=64
            for v,c in zip(nums,[T,'#D4DDE1',R]):
                if v:
                    w=171*v/k
                    p.rect(u,y-7.2,w,14.4,c,WHITE,.5)
                    p.txt(u+w/2,y,v,7.1,INK if c=='#D4DDE1' else WHITE,bold=True)
                    u+=w
