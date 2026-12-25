"""Shared backbone, conditional review, and decision boundaries."""
from art import *


def channel(a,x,y,k):
    """Schematic channel icons. These marks carry no sample values."""
    if k==0:
        for j,d in enumerate((1,3,6.6,2.4,5.3,3.5,1.2,2.3,1)):
            a.seg(x+1.85*j,y-d,x+1.85*j,y+d,GRAY,1)
    elif k==1:
        a.rect(x,y-5.6,15,11.2,WHITE,GRAY,.66,z=2)
        a.line([(x+1.6,y+3.5),(x+5.7,y-1.7),(x+8.9,y+1.8),(x+11.3,y-.5),(x+13.6,y+3.5)],GRAY,.67)
        a.mark(x+10.6,y-2.8,GRAY,.9)
    else:
        for j,d in enumerate((15,12,14,8)):
            a.seg(x,y+j*3-4.5,x+d,y+j*3-4.5,GRAY,.9)


@figure(11,'c2-modules',221,True)
def c2(s):
    a=s.panel()
    for x,w,k,h in [(2,56,'1','语段输入'),(75,192,'2','多模态表征'),(284,95,'3','分支读出'),(397,96,'4','C2 决策')]:
        a.left(x,7,k,8.4,TD,bold=True)
        a.left(x+11,7,h,7.7,INK,bold=True)
        a.seg(x,16,x+w,16,T if x==397 else LIGHT,.84)
    a.rect(2,41,56,110,WASH)
    a.txt(30,53,'语段 I',7.6,bold=True)
    a.txt(30,66,'按条件 d 筛选',6.7)
    for j,h in enumerate(['声音','画面','文字']):
        y=85+24*j
        channel(a,10,y,j)
        a.left(32,y,h)
    a.line([(58,96),(66,96)],EDGE,.7)
    a.seg(66,55,66,176.5,EDGE,.7)
    for y,title,body in [(55,'音频编码','八窗采样 · HuBERT'),(96,'视觉编码','人脸裁剪 · CLIP'),(137,'文本编码','分词与词元嵌入')]:
        if y!=55: a.mark(66,y,EDGE,1.15)
        a.to(66,y,75,y)
        a.node(75,y-15,85,30,title,body,fs=7,small=6.7)
        a.to(160,y,177,y)
    a.left(75,29,'16 kHz · 遮字幕 · 转写择一',6.7,GRAY)
    a.rect(177,40,90,112,FOG)
    a.txt(222,54,'Light-MER',8.6,BD,bold=True)
    a.txt(222,67,'Qwen3-0.6B',7.4)
    a.seg(186,78,258,78,'#AFC1D8',.6)
    a.txt(222,98,'声画投影\n联合声画向量\n文本与上下文',7,leading=11)
    a.seg(186,119,258,119,'#AFC1D8',.6)
    a.txt(222,135,'冻结共享主干',7.2,BD,bold=True)
    a.node(284,40,95,48,'L   直接分类','合并同类标签词元\n三类分数归一化','open',heavy=True,lead=11)
    a.node(284,104,95,48,'H   冻结特征线性头','四组特征与可用标记\n4,100 维 → 3 类','open',heavy=True,lead=11)
    for y in (64,128): a.to(267,y,284,y)
    a.node(75,160,85,33,'Qwen2.5-Omni-3B','多模态与桌面特征','cool',fs=7.3)
    a.node(177,160,90,33,'按实际模态选取','联合头与桌面头')
    a.node(284,160,95,33,'T   复合教师','按模态加权，给出初判','open',heavy=True)
    for x,u in ((66,75),(160,177),(267,284)): a.to(x,176.5,u,176.5)
    for y in (64,128,176.5):
        a.to(379,y,397,y,T,.85)
    a.rect(397,40,96,153,PALE,T,.65)
    for j,(title,body) in enumerate([('分支分数','L、H、T'),('共识候选','比较 L、H、HT'),('条件复核','中性、缺音频、负转正'),('最终输出','方向与支持分数')]):
        y=51+j*38
        a.txt(445,y,title,7.45,TD,bold=True)
        a.txt(445,y+11,body,6.75)
        if j<3: a.to(445,y+18,445,y+28,T)
    a.arrow([(222,40),(222,28),(286,28)],GRAY,.55,DASH,3.2)
    a.txt(328,28,'轻量侧实际模态',7,GRAY)
    a.txt(363,28,'$S_L$',7.8,GRAY)
    a.arrow([(382,28),(445,28),(445,40)],GRAY,.55,DASH,3.2)
    a.line([(30,151),(30,208),(67,208)],GRAY,.58,DASH)
    a.txt(108,208,'请求条件 d',6.9,GRAY)
    a.seg(147,208,277,208,GRAY,.58,DASH)
    a.seg(222,193,222,208,GRAY,.58,DASH)
    a.mark(222,208,GRAY,1.1)
    a.txt(325,208,'教师实际模态',7,GRAY)
    a.txt(355,208,'$S_T$',7.8,GRAY)
    a.arrow([(388,208),(445,208),(445,193)],GRAY,.58,DASH,3.2)


@figure(22,'decision',178,True)
def decision(s):
    a=s.panel()
    for x,u,tag,color in [(2,133,'初判与共识',EDGE),(147,405,'条件复核',TD),(419,493,'采用候选',TD)]:
        a.left(x,7.5,tag,7.8,color,bold=True)
        a.seg(x,17,u,17,LIGHT if x==2 else T,.7)
    a.right(405,7.5,'通过或不适用时向右继续',6.8,GRAY)
    gates=[
        (2,51,'教师 T','初判有效',''),
        (67,66,'新候选','L、H、HT 一致\n且 c ≠ t',''),
        (147,76,'N   转中性','效用为正，或\n教师正确概率\n未超阈值','cool'),
        (237,78,'A   缺音频','LT 和 HT 均须\n严格领先\nΓ(c) > 0','on'),
        (329,76,'P   负转正','准确率与宏平均\nF1 两项收益\n均须为正','on'),
        (419,74,'返回 HT','R6   负转正\nR7   其余候选','focus')]
    for i,(x,w,title,body,mode) in enumerate(gates):
        a.node(x,29,w,53,title,body,mode,fs=7.3,small=6.85,lead=10.6,heavy=True)
        if i<len(gates)-1: a.to(x+w,55.5,gates[i+1][0],55.5,T if i>=2 else EDGE,.82)
    for x,reason in [(27.5,'无效'),(100,'R1  无新候选'),(185,'R2  未通过'),(276,'R3  其他未通过\nR4  负转正未通过'),(367,'R5  未通过'),(456,'通过')]:
        color=GRAY if x<30 else (T if x>411 else R)
        lines=reason.count('\n')+1
        a.seg(x,82,x,109-(lines*5+3),color,.8)
        a.txt(x,109,reason,6.85,TD if x>411 else (GRAY if x<30 else RD),leading=10.3)
        a.to(x,109+lines*5+3,x,135,color,.8)
    a.node(2,135,51,37,'R0','暂缓判断','open',heavy=True)
    a.node(67,135,338,37,'保留教师初判 t','返回 T 的三类分数，按第一次停止的位置记录 R1 至 R5','loss',heavy=True)
    a.node(419,135,74,37,'采用候选 c','展示 HT 对应分数','on',heavy=True)


@figure(12,'light-path',225)
def light(s):
    a=s.panel()
    for x,w,tag,shape in [(2,69,'声音 · HuBERT','8 × 768'),(92,69,'人脸 · CLIP','8 × 512'),(167,67,'转写来源择一','参考或本机')]:
        a.node(x,2,w,28,tag,shape,'open',heavy=True)
    for x in (26,63,106,140,200.5): a.to(x,30,x,43)
    for x,w,tag,body,v,kind in [(2,47,'逐窗加权','声音投影','$f_a$','cool'),
                                 (54,59,'时间均值','声画加权','$f_{av}$',''),
                                 (118,43,'逐帧加权','人脸投影','$f_v$','cool')]:
        a.node(x,43,w,40,tag,body+'\n'+v,kind,small=7.6,lead=10.7)
    a.node(167,43,67,40,'分词与嵌入','缺文本时跳过','open')
    for u in (25.5,83.5,139.5,200.5): a.to(u,83,u,96)
    a.rect(2,96,232,14,WASH)
    a.txt(118,103,'按可用性装入提示序列',7.1,bold=True)
    pos=2
    for name,w,col in [('联合',34,WASH),('声音',34,FOG),('人脸',34,FOG),('转写词元',48,WASH),('指令与回答前缀',70,WASH)]:
        a.rect(pos,111,w,16,col)
        a.txt(pos+w/2,119,name,6.8)
        pos+=w+3
    a.to(76,127,76,140)
    a.node(2,140,148,32,'Qwen3-0.6B','读取最后位置的上下文','cool',heavy=True)
    a.node(170,140,64,32,'H   线性头','读取融合特征','open')
    a.to(150,156,170,156,GRAY,.68,DASH)
    a.to(76,172,76,187)
    a.node(2,187,148,34,'词表分数 z','合并同类词元，三类归一化')
    a.to(150,204,170,204,T)
    a.node(170,187,64,34,'L   直接分类','$\\mathbf{p}^L$','focus',small=7.9,heavy=True)


@figure(13,'head-map',156)
def head(s):
    a=s.panel()
    a.title('H 的输入构造','缺音频，仅保留画面与文字')
    xs=[29,88.5,148,207.5]
    for i,(x,tag,k) in enumerate(zip(xs,['声音','人脸','文字','上下文'],'avxf')):
        a.txt(x-7,27,tag,6.95)
        a.txt(x+14,27,'$f_'+k+'$',7.7)
        a.to(x,35,x,44)
        a.rect(x-26.5,44,53,19,PALE if i else WASH, 'none' if i else GRAY,.6,DASH)
        a.txt(x,53.5,'标准化' if i else '填零',7,TD if i else GRAY)
        a.rect(x-26.5,66,53,12,TD if i else WHITE,'none' if i else LIGHT,.6)
        a.txt(x,72,'1,024 维',6.7,WHITE if i else GRAY)
    a.line([(2.5,81),(2.5,85),(234,85),(234,81)],GRAY,.6)
    for x in (70,191): a.to(x,85,x,95)
    a.node(2,95,136,20,'4 × 1,024 = 4,096 维特征')
    a.node(148,95,86,20,'标记  (0, 1, 1, 1)','',mode='cool')
    a.line([(70,115),(70,121),(191,121),(191,115)],EDGE,.65)
    a.to(118,121,118,131)
    a.node(2,131,232,23,'4,100 维向量 h        →        线性变换        →        H 的三类分数',mode='on',heavy=True)


@figure(14,'head-select',151,True)
def head_select(s):
    import json
    data=json.loads((ROOT/'artwork'/'branch-selection.json').read_text(encoding='utf-8'))['H']
    labels={'fused':'仅融合块','unimodal':'三单模态块','all':'全部四块','all_consistency_0.2':'四块加约束'}
    base,expanded=(np.asarray(data[n]) for n in ('156','312'))
    assert base.shape==expanded.shape==(len(labels),len(data['C_H']))
    assert set(labels)==set(data['rows'])
    panels=s.row(2,gap=15)
    xs=[76,122,168,214]
    for a,values,title in zip(panels,(base,expanded),('初始训练集 · 156 段','扩充训练集 · 312 段')):
        a.label(title,'开发集 Macro-F1（%）')
        a.left(2,25,'特征',6.9,GRAY)
        a.txt(42,25,'$C_H$',7.9,GRAY)
        for x,c in zip(xs,data['C_H']): a.txt(x,25,c,7.15,bold=True)
        for i,row in enumerate(data['rows']):
            y=44+22*i
            chosen=values[i].max()==values.max()
            a.left(2,y,labels[row],7.0,TD if chosen else INK,bold=chosen)
            for k,(x,v) in enumerate(zip(xs,values[i])):
                best=np.argmax(values[i])==k
                pick=chosen and best
                a.rect(x-21.6,y-9.6,43.2,19.2,TD if pick else tint(T,.04+.35*(v-32)/12),
                       EDGE if best and not pick else 'none',.88)
                a.txt(x,y,f'{v:.3f}',7.4,WHITE if pick else INK,bold=best)
        a.seg(2,126,236,126,LIGHT,.6)
    panels[0].left(2,139,'固定全部四块，比较扩充前后的差值（百分点）',7.05,GRAY)
    panels[1].left(2,139,'四块差值',7,TD,bold=True)
    delta=(expanded-base)[data['rows'].index('all')]
    for x,v in zip(xs,delta):
        panels[1].txt(x,139,f'{v:+.3f}',7.45,TD if v>=0 else RD,bold=True)


@figure(15,'teacher-path',197,True)
def teacher(s):
    a=s.panel()
    for x,u,t in [(2,137,'特征来源'),(160,271,'按掩码选择特征'),(293,388,'逐头校准'),(410,493,'教师初判')]:
        a.left(x,7,t,7.8,bold=True)
        a.seg(x,16,u,16,T if x==410 else LIGHT,.67)
    for y,title,body,head,blocks,calpar in [
        (26,'Qwen2.5-Omni-3B','文字、声音、整帧与人脸\n4 个上下文与 3 组局部统计','联合头 J','7 + 8 个特征块\n完整输入 21,279 维','J'),
        (85,'桌面端特征','5 组分数的对数比\n语音向量与 2 组质量指标','桌面头 D','8 个特征块\n完整输入 792 维','D')]:
        a.node(2,y,135,46,title,body,'open',fs=7.35,heavy=True,lead=10.7)
        a.to(137,y+23,160,y+23)
        a.node(160,y,111,46,head,blocks,'cool' if calpar=='J' else '',heavy=True,lead=10.7)
        a.to(271,y+23,293,y+23)
        a.rect(293,y,95,46,WASH)
        for yy,label,token in [(y+11,'温度',r'\tau'),(y+23,'中性偏移',r'\eta'),(y+35,'校准分数','q')]:
            a.left(308,yy,label)
            a.txt(363,yy,'$'+token+'_'+calpar+'$',7.7)
        a.to(388,y+23,410,y+23,T,.8)
    a.mark(148.5,108,EDGE,1.28)
    a.arrow([(148.5,108),(148.5,62),(160,62)])
    a.rect(410,26,83,105,PALE,T,.68)
    a.txt(451.5,40,'$\\rho_b$',8.2,TD)
    a.to(451.5,48,451.5,60,T)
    a.txt(451.5,72,'逐类加权',7.4,TD,bold=True)
    a.txt(451.5,84,'$\\mathbf{p}^T$',8.1,TD)
    a.to(451.5,109,451.5,96,T)
    a.txt(451.5,118,'$1 - \\rho_b$',8.2,TD)
    a.left(3,148,'实际模态',7,GRAY)
    a.txt(42,148,'$S_T$',7.65,GRAY)
    a.left(56,148,'编码为掩码 b',6.95,GRAY)
    a.seg(103,148,127,148,GRAY,.6,DASH)
    a.txt(183,148,'选择输入列与对应参数',6.95,GRAY)
    a.seg(237,148,337,148,GRAY,.6,DASH)
    a.mark(282,148,GRAY,1.2)
    a.seg(282,148,282,112,GRAY,.6,DASH)
    a.line([(282,104),(282,78.5),(215,78.5)],GRAY,.6,DASH)
    a.to(215,78.5,215,72,GRAY,.6,head=2.8)
    a.to(215,78.5,215,85,GRAY,.6,head=2.8)
    a.txt(382,148,'查表取得权重',6.95,GRAY)
    a.arrow([(425,148),(451.5,148),(451.5,131)],GRAY,.6,DASH)
    a.seg(2,162,493,162,LIGHT,.6)
    a.left(2,179,'界面核对',7.35,bold=True)
    a.left(51,179,'复用特征',6.85,GRAY)
    a.to(91,179,113,179)
    for j,(m,b) in enumerate(zip(['文字','声音','画面'],[1,2,4])):
        a.node(115+77*j,169,73,20,f'{m}   b = {b}',fs=6.9)
    a.to(346,179,366,179)
    a.left(374,179,'逐路展示，不参与共识',7.1,TD,bold=True)


@figure(16,'branch-shifts',132,True)
def shifts(s):
    data=[[(11,10,4),(4,7,5),(4,2,4)],[(5,4,6),(6,4,2),(1,2,2)],[(6,5,4),(9,3,5),(5,1,4)]]
    for j,a in enumerate(s.row(3,gap=13)):
        a.label(COND[j+1],'48 段开发片')
        a.txt(43,25,'对转错',7,RD)
        a.txt(107,25,'错转对',7,TD)
        a.txt(146,25,'仍错',6.9,GRAY)
        a.seg(75,34,75,111,EDGE,.7)
        for i,(lost,won,other) in enumerate(data[j]):
            y=46+i*26
            a.txt(6,y,'LHT'[i],7.45,bold=True)
            a.rect(75-4.55*lost,y-5,4.55*lost,10,R)
            a.rect(75,y-5,4.55*won,10,T)
            a.right(72-4.55*lost,y,lost,6.8,RD)
            a.left(78+4.55*won,y,won,6.8,TD)
            a.txt(146,y,other,7)
        a.seg(17,113,133,113,LIGHT,.6)
        for v in [-10,-5,0,5,10]:
            x=75+v*4.55
            a.seg(x,113,x,116,GRAY,.5)
            a.txt(x,123,abs(v),6.6,GRAY)


@figure(17,'branch-overlap',172)
def overlap(s):
    a=s.panel()
    a.title('三分支命中组合','48 段 × 4 种输入')
    counts=[39,16,16,12,10,16,32,51]
    memberships=['111','110','101','011','100','010','001','000']
    assert sum(counts)==192
    y=axis_map(0,60,96,20)
    for v in [0,20,40,60]:
        a.right(14,y(v),v,6.6,GRAY)
        a.seg(19,y(v),23,y(v),GRAY,.54)
    a.line([(23,20),(23,96),(235,96)],GRAY,.58)
    for j,name in enumerate('LHT'): a.txt(11,110+14*j,name,7.2,bold=True)
    for i,(c,mask) in enumerate(zip(counts,memberships)):
        x=36+i*26.5
        col=T if i==1 else (R if i==6 else ('#96A7B3' if i==7 else '#627785'))
        a.rect(x-8.5,y(c),17,96-y(c),col)
        a.txt(x,y(c)-6.5,c,7.05,TD if i==1 else (RD if i==6 else INK),bold=i in (1,6))
        active=[110+14*j for j,t in enumerate(mask) if t=='1']
        if len(active)>1: a.seg(x,min(active),x,max(active),col,1.1)
        for j,t in enumerate(mask):
            a.mark(x,110+14*j,col if t=='1' else '#B2BEC6',2.66 if t=='1' else 2.15,'o',t=='0',.7)
    for x,t,c,open_ in [(16,'命中参考类别',EDGE,False),(143,'未命中',GRAY,True)]:
        a.mark(x,160,c,2.4,'o',open_)
        a.left(x+7,160,t,6.85,GRAY)


@figure(18,'light-controls',132)
def controls(s):
    a=s.panel()
    a.title('冻结 Light-MER','加入相同的复合教师 T')
    for x,t in [(45,'轻量侧输出'),(135,'融合权重'),(207,'新增对照')]: a.txt(x,24,t,6.85,GRAY)
    for i,(name,lab,method) in enumerate([('L','原模型读出','LT'),('H','线性分类头','HT'),('LH','两种读出等权','LHT')]):
        y=46+i*30
        a.rect(2,y-10,86,20,WASH)
        a.left(9,y,name,7.2,bold=True)
        a.left(29,y,lab,6.75)
        a.to(88,y,102,y)
        a.rect(102,y-8,33,16,FOG)
        a.rect(135,y-8,33,16,PALE)
        a.txt(118.5,y,name+'  ½',6.8,BD)
        a.txt(151.5,y,'T  ½',6.8,TD)
        a.to(168,y,181,y,T)
        a.node(181,y-10,53,20,method,mode='on',heavy=True)
    a.left(2,125,'固定同一原片、输入条件与参考标签',6.7,GRAY)


@figure(19,'hurdle',135)
def counter(s):
    a=s.panel()
    mat=np.array([[.1,.2,.7],[.1,.4,.5],[.5,.4,.1],[.3,.4,.3]])
    assert np.allclose(mat[3],(mat[1]+mat[2])/2)
    for x,t in zip([54,126,198],CATS): a.txt(x,8,t,7,bold=True)
    for i,(row,lbl) in enumerate(zip(mat,['L','H','T','HT'])):
        y=28+23*i+(5 if i==3 else 0)
        a.left(2,y,lbl,7.25,bold=True)
        for x,v in zip([54,126,198],row):
            win=(max(row)==v)
            c=(R if i==3 else T) if win else '#B9C6CE'
            a.rect(x-31,y-4,47*v,8,c)
            a.right(x+30,y,f'{v:.2f}',7,(RD if i==3 else TD) if win else GRAY,bold=win)
    a.seg(1,88,235,88,LIGHT,.55)
    a.txt(118,123,'HT 的中性分数高出正向 0.10，未形成共识',7.05,RD)


@figure(20,'neutral-region',179)
def neutral_boundary(s):
    a=s.panel()
    # Normalised endpoints of the deposited U0 = 0 boundary for complete input.
    theta=.721356
    cut=125.88/193
    intercept=12.442/135
    x=axis_map(0,1,22,219)
    y=axis_map(0,1,154,16)
    a.poly([(22,154),(22,16),(219,154)],WASH)
    p=(x(cut),y(1-cut))
    a.poly([(22,16),p,(22,y(intercept))],PALE)
    a.poly([(x(theta),154),(x(theta),y(1-theta)),(219,154)],PEACH)
    a.seg(22,16,219,154,GRAY,.68)
    a.seg(22,y(intercept),*p,T,1.08)
    a.seg(x(theta),154,x(theta),88,R,.9,DASH)
    a.line([(22,16),(22,154),(220,154)],EDGE,.67)
    for v in [0,.5,1]:
        a.seg(x(v),154,x(v),157)
        a.txt(x(v),164,f'{v:g}',6.7,GRAY)
        a.seg(19,y(v),22,y(v))
        a.right(15,y(v),f'{v:g}',6.7,GRAY)
    a.txt(20,6,r'$\pi_0$',8.2)
    a.txt(229,165,r'$\pi_t$',8.2)
    a.txt(x(theta),166,r'$\theta=0.721356$',7.4,RD)
    a.txt(61,93,'正收益\n保留中性',7.1,TD,bold=True,leading=10)
    a.txt(99,140,'受保护的中性候选',6.8)
    a.txt(77,116,'$U_0=0$',7.8,TD)
    a.txt(79,28,r'$\pi_t+\pi_0=1$',7.65,GRAY)
    a.seg(74,36,74,52.4,GRAY,.55)
    for k,(u,v,xx,lab,c,m) in enumerate([(.6844,.2174,134,'第一组',EDGE,'o'),(.7223,.1853,201,'第二组',RD,'s')]):
        a.txt(xx,46,lab,7.1,c,bold=True)
        a.txt(xx,59,r'$\pi_t = '+str(u)+'$',7.65,c)
        a.line([(xx,70),(xx,88),(x(u),y(v))],c,.55)
        a.mark(x(u),y(v),c,2.25,m,k==1)
    a.txt(197,111,'回到 T',6.85,RD)
    a.arrow([(199,118),(199,128),(186,143)],RD,.55,head=3)


@figure(21,'consensus-audit',160,True)
def audit_path(s):
    a=s.panel()
    assert 30976-22305==8671 and 8671-3897==4774 and 4774==2893+1881
    assert 2893-759==263+1871 and 2134+1881==4015 and 4015-543==3472
    for x,u,t in [(2,190,'B    形成共识候选'),(208,409,'C    复核转中性'),(428,493,'C2    继续复核')]:
        a.left(x,8,t,7.5,TD if x==428 else INK,bold=True)
        a.seg(x,18,u,18,T if x==428 else LIGHT,.7)
    steps=[(2,47,'有效记录','30,976',''),(65,56,'L、H 同向\n且异于 T','8,671',''),
           (137,53,'HT 支持\n新方向','4,774','cool'),(208,50,'转为中性','2,893',''),
           (275,65,'正收益 263\n受保护 1,871','2,134','on'),(356,53,'C 放行','4,015','on'),
           (428,65,'C2 放行','3,472','focus')]
    for i,(x,w,name,val,mode) in enumerate(steps):
        a.rect(x,29,w,42,{'':WASH,'on':PALE,'cool':FOG,'focus':PALE}[mode],T if mode=='focus' else 'none',.7)
        a.txt(x+w/2,43,name,6.65,leading=9.6)
        a.txt(x+w/2,61,val,8.45,TD if i>=4 else INK,bold=True)
        if i<6: a.to(x+w,50,steps[i+1][0],50,T if i>=4 else EDGE,.81)
    for x,u,name,val in [(57,5,'轻量侧未提议','22,305'),(129,91,'HT 不支持','3,897')]:
        a.mark(x,50,EDGE,1.35)
        a.to(x,50,x,101,R,.67)
        a.node(u,101,76,32,name,val,'loss',small=7.8,lead=11)
    a.mark(199,50,EDGE,1.3)
    a.arrow([(199,50),(199,117),(249,117)],EDGE,.72)
    a.node(249,101,98,32,'其余方向直接放行','1,881','open',small=7.8,lead=11)
    a.arrow([(347,117),(382.5,117),(382.5,71)],T,.78)
    a.mark(266.5,50,EDGE,1.25)
    a.to(266.5,50,266.5,81,R)
    a.txt(266.5,88,'中性复核否决  759',6.95,RD)
    a.mark(418.5,50,EDGE,1.25)
    a.arrow([(418.5,50),(418.5,117),(428,117)],R)
    a.node(428,101,65,32,'新增否决','543','loss',small=7.8,lead=11)
    a.left(2,150,'轻量侧未提议的 22,305 次中，证据不足 8 次，L 与 H 分歧 11,726 次，二者均同意 T 10,571 次。',6.75,GRAY)


@figure(23,'margin',147)
def margins(s):
    a=s.panel()
    x=axis_map(0,1,34,218)
    y=axis_map(-.066,.30,127,14)
    a.left(2,7,r'$\delta_{-}(\lambda)$',8.2)
    a.right(233,7,'缺音频时的正负分差',6.75,GRAY)
    a.rect(34,y(.30),184,y(0)-y(.30),tint(T,.043))
    a.rect(34,y(0),184,127-y(0),PEACH)
    a.seg(34,y(.275),218,y(.275),LIGHT,.52,DASH)
    a.seg(218,y(.275),218,127,LIGHT,.52,DASH)
    a.seg(34,y(0),222,y(0),EDGE,.66)
    a.seg(34,14,34,127,EDGE,.66)
    for v in [-.025,0,.075,.275]:
        a.right(29,y(v)+(2.1 if v<0 else 0),number(v,False,3) if v else '0',6.65,GRAY)
        a.seg(31,y(v),34,y(v),GRAY,.57)
    for v,c,m,ls in [(.075,T,'o','-'),(-.025,R,'s',(0,(3.3,2)))]:
        a.seg(34,y(v),218,y(.275),c,1.26,ls)
        a.mark(34,y(v),c,2.24,m,v<0)
    a.mark(218,y(.275),INK,2.4)
    a.mark(x(1/12),y(0),EDGE,2.35,'o',True)
    a.line([(x(1/12)+2,y(0)+2),(65,117),(73,117)],GRAY,.54)
    a.left(77,117,'并列   λ = 1/12',6.8,INK)
    a.txt(84,42,'两端均领先',7.2,TD,bold=True)
    a.txt(159,79,'仅 HT 领先',7.2,RD,bold=True)
    a.txt(34,137,'LT  (0)',7.05)
    a.txt(218,137,'HT  (1)',7.05)
    a.txt(126,137,'混合系数 λ',6.85,GRAY)


@figure(24,'gain-region',186)
def gains(s):
    a=s.panel()
    x=axis_map(.28,.48,23,222)
    y=axis_map(-1.25,2.2,145,19)
    root=.41394
    boundary=lambda v:100*(.88948-1)*(v-root)
    meet=(x(root),y(0))
    a.left(2,7,r'$100\,(\pi_{+}-\pi_{-})$',8.05)
    a.right(234,7,'缺音频条件',6.8,GRAY)
    a.poly([(23,19),(222,19),(222,y(0)),meet,(23,y(boundary(.28)))],PALE)
    a.poly([(23,y(0)),(23,y(boundary(.28))),meet],PEACH)
    a.poly([meet,(222,y(0)),(222,y(boundary(.48)))],PEACH)
    a.line([(23,19),(23,145),(222,145)],EDGE,.68)
    for v in [-1,0,1,2]:
        a.seg(20,y(v),23,y(v))
        a.right(15,y(v),str(v).replace('-','−'),6.7)
    for v in [.28,.32,.36,.40,.44,.48]:
        a.seg(x(v),145,x(v),148)
        a.txt(x(v),155,f'{v:.2f}',6.6)
    a.seg(23,y(0),222,y(0),EDGE,.88)
    a.seg(23,y(boundary(.28)),222,y(boundary(.48)),R,1.05,DASH)
    a.mark(*meet,EDGE,1.7)
    a.line([meet,(135,115),(135,120)],GRAY,.5)
    a.txt(135,128,'0.41394',6.7)
    a.txt(107,36,'两项收益均为正',7.2,TD,bold=True)
    a.txt(50,83,'仅准确率提高',6.8,RD)
    a.txt(71,122,'两项均不为正',6.95,GRAY)
    a.txt(193,80,'仅宏 F1 提高',6.8,RD)
    a.arrow([(212,84),(214,90),(214,110)],R,.58)
    for code,u,v,c,m,anchor in [('R5',.44775,.44115,R,'s',-13),('R6',.4332,.4459,T,'o',13)]:
        a.mark(x(u),y(100*(v-u)),c,2.75,m)
        a.txt(x(u)+anchor,y(100*(v-u))-(3 if c==R else 0),code,7.3,TD if c==T else RD,bold=True)
    for u,c,tag,ls in [(18,EDGE,'$g_A = 0$','-'),(98,R,'$g_F = 0$',DASH)]:
        a.seg(u,175,u+19,175,c,.97,ls)
        a.left(u+24,175,tag,7.75)
    a.right(227,175,r'$\pi_{-}$',8.05)
