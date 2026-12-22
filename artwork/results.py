"""Paired model comparisons and error analysis. All displayed changes are pre-rounding differences."""
from art import *

DATA = json.loads(Path(__file__).with_name('measurements.json').read_text(encoding='utf8'))


@figure(34,'labels',108)
def labels(s):
    a=s.panel()
    a.title('EmotionTalk 复测','500 段视频')
    for i in range(500):
        j,k=divmod(i,50)
        color,marker,r=(EDGE,'o',1.66) if i<416 else ((B,'s',1.6) if i<475 else (T,'D',1.39))
        a.mark(4+4.65*k,21+6.95*j,color,r,marker)
    a.seg(1,92,235,92,LIGHT,.5)
    for x,tag,freq,c,m in [(4,'负向',416,EDGE,'o'),(92,'中性',59,B,'s'),(170,'正向',25,T,'D')]:
        a.mark(x,101,c,2.2,m)
        a.left(x+6.5,101,f'{tag}  {freq}  ({freq/5:.1f}%)',6.85)


def paired_key(a,x,y,lt=False):
    a.mark(x,y,EDGE,2.22,'o',True)
    a.left(x+5,y,'Light-MER',6.8)
    x+=49
    if lt:
        a.mark(x,y,B,2.55,'v')
        a.left(x+5,y,'LT',6.85,BD)
        x+=23
    a.mark(x,y,T,2.4)
    a.left(x+5,y,'C2',7,TD,bold=True)


def pair(a,x,y,l,c,lt=None):
    dy=2.12 if abs(x(l)-x(c))<5.5 else 0
    a.seg(x(l),y+dy,x(c),y-dy,TM,1.27)
    a.mark(x(l),y+dy,EDGE,2.15,'o',True)
    a.mark(x(c),y-dy,T,2.24)
    if lt is not None: a.mark(x(lt),y-6.1,B,2.45,'v')


@figure(35,'light-gain',228,True)
def gain(s):
    for j,a in enumerate(s.row(gap=17)):
        a.label(METRICS[j]+'（%）')
        paired_key(a,142,7,True)
        x=axis_map(30,80,32,134)
        a.axis(x,range(30,81,10),47,224,23,gaps=[(125,147)])
        a.left(1.6,23,'输入',6.7,GRAY)
        for u,t,c in [(149,'L',GRAY),(173,'LT',BD),(197,'C2',TD),(225,'C2 − L',TD)]:
            a.txt(u,23,t,6.8,c,bold=True)
        for y,label,n in [(38,'历史五套等权','7,247 条记录'),(138,'EmotionTalk 复测','500 段视频')]:
            a.rect(1,y-6.5,237,13,WASH)
            a.left(5,y,label,7,INK,bold=True)
            a.right(234,y,n,6.6,GRAY)
        for i,row in enumerate(DATA['35']):
            l,lt,c,d=row[1+j*4:5+j*4]
            assert abs((c-l)-d)<.015 and min(l,lt,c)>=30 and max(l,lt,c)<=80
            y=59+i%4*20+100*(i//4)
            a.left(1.6,y,COND[i%4],6.85)
            pair(a,x,y,l,c,lt)
            for u,v,col in [(149,l,INK),(173,lt,BD),(197,c,TD)]:
                a.txt(u,y,number(v,False),6.7,col)
            a.right(236,y,number(d),7.05,TD,bold=True)


@figure(36,'exp-selection',144)
def selection(s):
    a=s.panel()
    for x,color,tag in [(2,T,'纠正初判'),(66,R,'改错初判'),(130,'#A2AFB8','改后仍错')]:
        a.rect(x,4,7,6,color)
        a.left(x+11,7,tag,6.9)
    a.right(234,7,'净增命中',6.9)
    x=axis_map(0,300,21,187)
    a.seg(21,27,187,27,LIGHT,.6)
    a.axis(x,[0,100,200,300],27,30,21)
    for i,(_,method,fixed,lost,other,total,net) in enumerate(DATA['36']):
        assert total==fixed+lost+other and net==fixed-lost
        y=37+28.3*i
        a.left(1.5,y,method,7.4,TD if i==3 else EDGE,bold=True)
        start=0
        for count,color in zip([fixed,lost,other],[T,R,'#A2AFB8']):
            a.rect(x(start),y-4,x(count)-x(0),8,color,WHITE,.4,z=3)
            start+=count
        a.left(x(total)+3.5,y,total,6.9)
        a.right(232,y,number(net,True,0),7.3,RD if net<0 else TD,bold=True)
        a.left(21,y+11.5,f'纠正 {fixed}      改错 {lost}      仍错 {other}',6.6,GRAY)


@figure(37,'exp-confusion',147,True)
def confusion(s):
    axes=s.row(4,10,h=120)
    traces=[]
    for i,(a,row) in enumerate(zip(axes,DATA['37'])):
        method,correct,*values=row
        m=np.reshape(values,(3,3))
        assert int(m.trace())==correct and np.array_equal(m.sum(axis=1),[1664,236,100])
        traces.append(m.diagonal())
        a.label(['L   Light-MER','T   教师初判','C   共识与中性复核','C2  条件复核'][i])
        a.left(1.5,22,'参考',6.7,GRAY)
        for j,label in enumerate(CATS):
            a.txt(32+33*j,22,label,6.8)
            a.txt(8.5,38.5+j*25,label,6.8)
            for k,v in enumerate(m[j]):
                color=TD if j==k else '#A13C17'
                box=tint(color,.055+.945*v/m[j].sum())
                a.rect(16.5+33*k,26.8+25*j,31.5,23.7,box)
                a.txt(32+33*k,38.6+25*j,str(v),8.1,contrast(box),bold=(j==k))
        a.txt(64,111.5,f'命中  {correct:,} / 2,000',7,TD if i==3 else INK,bold=(i==3))
    delta=traces[-1]-traces[0]
    a=s.layer()
    a.seg(1,123,494,123,LIGHT,.6)
    a.left(2,136,'C2 相对 Light-MER 的命中变化',7.1,INK,bold=True)
    for j,(label,v) in enumerate(zip(CATS,delta)):
        a.txt(162+j*76,136,f'{label}  {number(v,True,0)}',7.35,TD if v>0 else RD,bold=True)
    a.right(492,136,f'合计净增  {sum(delta)} 次',7.55,TD,bold=True)


@figure(38,'light-grid',172,True)
def grids(s):
    rows=DATA['38']
    for j,a in enumerate(s.row(gap=17)):
        a.label(METRICS[j],'C2 − Light-MER（百分点）')
        a.left(2,24,'数据集',6.7,GRAY)
        xs=[66,103,140,177,220]
        for x,cond in zip(xs,COND+['均值']): a.txt(x,24,cond,6.85)
        for i,ds in enumerate(['CH-SIMS v1','CH-SIMS v2','MER 2023','MOSI','MOSEI','五套等权']):
            y=43+21.8*i+(6 if i==5 else 0)
            a.left(1.6,y,ds,6.9,bold=i==5)
            for k,x in enumerate(xs):
                v=rows[5*i+k][j+1]
                assert -5 <= v <= 45
                fill=tint(TD,.055+.94*v/45) if v>=0 else tint(R,.12-.30*v/5)
                if i==5:
                    a.txt(x,y,number(v),7.25,TD,bold=True)
                else:
                    a.rect(x-17.65,y-10.1,35.3,20.2,fill)
                    a.txt(x,y,number(v),7.15,contrast(fill),bold=k==4)
        a.seg(198.6,18,198.6,166,LIGHT,.65)
        a.seg(1,145,238,145,LIGHT,.65)


@figure(39,'asr-shift',268,True)
def transcription(s):
    for j,a in enumerate(s.row(gap=17)):
        a.label(METRICS[j]+'变化','本机转写 − 参考转写（百分点）')
        x=axis_map(-7,2.5,40,162)
        a.axis(x,[-6,-4,-2,0,2],44.5,264,23,zero=True,gaps=[(109,123),(187,201)])
        a.left(2,23,'输入',6.6,GRAY)
        a.mark(171,23,EDGE,2.15,'o',True)
        a.left(176,23,'Light-MER',6.65)
        a.mark(220,23,T,2.25)
        a.left(225,23,'C2',6.9,TD,bold=True)
        for k,(group,n) in enumerate([('CH-SIMS v2','1,034 段'),('MER 2023','411 段'),('两套等权','各占一半')]):
            y=38+78*k
            a.rect(1,y-6,237,12,PALE if k==2 else WASH)
            a.left(4,y,group,7.05,TD if k==2 else INK,bold=True)
            a.right(234,y,n,6.55,GRAY)
            a.seg(2,y+36.5,236,y+36.5,LIGHT,.5,DOT)
            for i,tag in enumerate(['完整','缺画面','两项均值','四项均值']):
                l,c=DATA['39'][k*4+i][1+2*j:3+2*j]
                u=y+14+14.7*i+(1.9 if i>=2 else 0)
                a.left(2,u,tag,6.8,bold=(k==2 and i==2))
                pair(a,x,u,l,c)
                a.right(202,u,number(l),7,INK,bold=(k==2 and i==2))
                a.right(235,u,number(c),7,TD,bold=(k==2 and i==2))


@figure(40,'asr-audit',126,True)
def shift_audit(s):
    left,right=s.row(gap=17)
    left.label('更换转写后的改判','完整和缺画面合计')
    right.label('按 L 的首两名分差分组','仅两版文字非空且不同')
    for x,tag,col in [(8,'方法',GRAY),(36,'改判数',GRAY),(85,'改错',RD),(144,'改对',TD),(190,'仍错',GRAY),(225,'净增',INK)]:
        left.txt(x,25,tag,6.75,col)
    for x,tag in [(8,'分组'),(69,'改判率（0–40%）'),(131,'比例'),(173,'改判数 / 总数'),(219,'改对 / 改错')]:
        right.txt(x,25,tag,6.65,GRAY)
    for a in (left,right): a.seg(1,34,238,34,LIGHT,.56)
    left.seg(119,39,119,124,EDGE,.56)
    right.seg(26,39,26,124,EDGE,.56)
    for i,(name,count,lost,fixed,other,net) in enumerate(DATA['40'][:4]):
        y=48+i*22.5
        assert lost+fixed+other==count and fixed-lost==net
        left.txt(8,y,name,7,TD if i==3 else INK,bold=True)
        left.txt(36,y,count)
        left.rect(119-.26*lost,y-4,.26*lost,8,R)
        left.rect(119,y-4,.26*fixed,8,T)
        left.right(115-.26*lost,y,lost,6.7,RD)
        left.left(123+.26*fixed,y,fixed,6.7,TD)
        left.txt(190,y,other,7)
        left.right(233,y,number(net,True,0),7.2,RD,bold=True)
        _,total,changed,rate,win,err=DATA['40'][4+i]
        assert round(100*changed/total,2)==rate
        right.txt(8,y,f'Q{i+1}',7,bold=True)
        right.rect(26,y-4,2.14*rate,8,TD if i==0 else '#73AFAE')
        right.right(145,y,f'{rate:.2f}%',6.9,TD,bold=i==0)
        right.txt(173,y,f'{changed} / {total}',6.95)
        right.txt(219,y,f'{win} / {err}',6.95)


@figure(41,'exp-mask',115,True)
def input_effect(s):
    for j,a in enumerate(s.row(gap=17)):
        a.label(METRICS[j],'缺失 − 完整（百分点）')
        x=axis_map(-13,10,32,164)
        a.axis(x,[-10,-5,0,5,10],34,111,24,zero=True)
        a.left(1.5,24,'输入',6.85,GRAY)
        for x0,c,m,tag in [(177,GRAY,'s','历史'),(212,T,'o','复测')]:
            a.mark(x0,24,c,2.15,m)
            a.left(x0+5,24,tag,6.8,TD if c==T else GRAY,bold=True)
        for i,(title,history,estimate,lo,hi) in enumerate(DATA['41'][j*3:j*3+3]):
            y=46.5+i*26.2
            a.left(1.5,y,title.split()[1],6.95)
            assert -13<=lo and hi<=10
            a.interval(x,y+3.65,estimate,lo,hi)
            a.mark(x(history),y-3.65,GRAY,2.05,'s')
            a.right(199,y,number(history),6.95,INK)
            a.right(234,y,number(estimate),6.95,TD,bold=True)


@figure(42,'exp-paired',151)
def rules(s):
    a=s.panel()
    a.title('C2 − C','配对 95% 区间（百分点）')
    x=axis_map(-4,6,33,160)
    a.rect(1,125,234,24,WASH)
    a.axis(x,range(-4,7,2),33,148,23,zero=True)
    a.left(1.5,23,'输入',6.8,GRAY)
    for x0,c,m,tag in [(168,T,'o','准确率'),(202,B,'s','Macro-F1')]:
        a.mark(x0,23,c,2,m)
        a.left(x0+4.2,23,tag,6.65,TD if c==T else BD,bold=True)
    for i,(label,acc,l,h,f,fl,fh) in enumerate(DATA['42']):
        y=44+i*22.7+(2 if i==4 else 0)
        a.left(1.5,y,label,6.95,bold=i==4)
        a.interval(x,y-3.6,acc,l,h,T,'o')
        a.interval(x,y+3.6,f,fl,fh,B,'s')
        a.right(192,y,number(acc),7,TD,bold=i==4)
        a.right(232,y,number(f),7,BD,bold=i==4)


@figure(43,'exp-cases',154,True)
def cases(s):
    a,b=s.row(gap=15,widths=[197,283])
    a.label('分支与中间读出')
    b.label('从共识到条件复核')
    for axis,cols in [(a,[(12,'样本'),(48,'输入'),(87,'L'),(118,'H'),(149,'T'),(181,'HT')]),
                      (b,[(15,'共识 B'),(66,'C'),(117,'C2'),(179,'返回原因'),(234,'参考'),(268,'命中')])]:
        for x,name in cols: axis.txt(x,24,name,7,TD if name=='C2' else GRAY,bold=True)
        axis.seg(1,33,axis.w-1,33,LIGHT,.64)
        for y in (72,112): axis.seg(1,y,axis.w-1,y,LIGHT,.46)
    meaning={1:'无新候选',5:'保留初判',6:'通过复核',7:'共识改判'}
    for i,(tag,cond,l,h,t,ht,g,c,c2,r,check) in enumerate(DATA['43']):
        y=44+40*(i//2)+17*(i%2)
        truth=['正','正','负'][i//2]
        ok=(c2==truth)
        assert ok==(check=='对')
        if i%2==0: a.txt(12,y+8.5,tag[0],8.1,bold=True)
        a.txt(48,y,cond)
        for x,v in zip([87,118,149,181],[l,h,t,ht]):
            a.rect(x-12,y-6.75,24,13.5,FOG if x==181 else WASH)
            a.txt(x,y,v)
        for x,v in zip([15,66,117],[g,c,c2]):
            if x!=15: b.to(x-36,y,x-16,y,GRAY,.6,head=3.15)
            b.rect(x-13,y-6.75,26,13.5,(PALE if ok else PEACH) if x==117 else WASH)
            b.txt(x,y,v,7.1,(TD if ok else RD) if x==117 else INK,bold=x==117)
        b.txt(179,y,f'R{r}   {meaning[r]}',6.85)
        b.txt(234,y,truth)
        b.txt(268,y,check,7.15,TD if ok else RD,bold=True)


@figure(44,'neutral-loss',172)
def neutral(s):
    a=s.panel()
    _,t,l,both_wrong,changed,h,ht,miss_h,miss_ht,keep,gain,count=DATA['44'][0]
    assert t+l+both_wrong==236 and h+miss_h==l and ht+miss_ht==h
    assert keep==t-changed and ht==gain and count==keep+gain
    a.title('参考中性','59 段 × 4 种输入 = 236 个位置')
    a.seg(2,17,234,17,LIGHT,.62)
    for x,w,lab in [(2,60,f'T 正确   {t}'),(75,86,f'仅 L 正确   {l}'),(174,60,f'两者皆错   {both_wrong}')]:
        a.node(x,26,w,20,lab)
    a.seg(32,46,32,54)
    a.txt(32,62,f'改错 {changed} 次',6.9,RD)
    a.to(32,70,32,144,T)
    for i,(label,passed,miss) in enumerate([('H',h,miss_h),('HT',ht,miss_ht)]):
        y=46+39*i
        a.to(118,y,118,y+19,T)
        a.mark(118,y+9,T,1.3)
        a.to(118,y+9,158,y+9,R)
        a.left(162,y+9,f'{label} 未支持  {miss}',6.85,RD)
        a.node(75,y+19,86,20,f'{label} 支持中性   {passed}',mode='cool')
    a.to(118,124,118,144,T)
    for x,w,t in [(2,60,f'保留   {keep}'),(75,86,f'复核后新增   {gain}'),(174,60,f'命中   {count}')]:
        a.node(x,144,w,23,t,mode='focus' if x==174 else 'on',heavy=x==174)
    a.txt(68.5,155.5,'+',8,bold=True)
    a.txt(167.5,155.5,'=',8,bold=True)


@figure(45,'exp-scope',186)
def scope(s):
    a=s.panel()
    a.title('负向占比（%）','准确率差（百分点）')
    x=axis_map(0,100,21,158)
    y=axis_map(0,100,155,18)
    ratio=(7/100)/(38/1664)
    cut=100/(1+ratio)
    common=(x(cut),y(100-cut))
    a.poly([(21,155),(21,18),common],PALE)
    a.poly([(21,155),(158,155),common],PEACH)
    a.line([(21,18),(21,155),(158,155)],EDGE,.66)
    a.seg(21,18,158,155,GRAY,.5)
    a.seg(21,155,*common,INK,.92)
    for v in range(0,101,25):
        a.seg(x(v),155,x(v),158)
        a.seg(18,y(v),21,y(v))
        a.txt(x(v),164,v,6.6,GRAY)
        a.right(15,y(v),v,6.6,GRAY)
    a.txt(89,178,'正向占比（%）',7)
    a.txt(32.5,67,'C2\n较高',6.8,TD,bold=True,leading=9.4)
    a.txt(89,136,'C 较高',7,RD,bold=True)
    a.line([common,(65,37),(85,37)],GRAY,.55)
    a.left(89,37,'两者准确率相同',6.6,GRAY)
    for i,(lab,p,n,dy,c,m) in enumerate([('复测原构成',5,83.2,22,T,'o'),('历史平均占比',37.83,49.55,70,R,'s'),('三类等权',100/3,100/3,113,R,'D')]):
        val=38/1664*n-7/100*p
        a.mark(x(p),y(n),c,2.65,m)
        a.line([(x(p)+3,y(n)),(x(p)+11,y(n)),(124,dy),(151,dy)],c,.58,DASH)
        a.left(155,dy,lab,6.7)
        a.right(235,dy,number(val),7.25,TD if i==0 else RD,bold=True)
