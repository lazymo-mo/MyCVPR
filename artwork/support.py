"""Counts for the public attachment and deterministic feedback replays."""
from art import *


def aggregates(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding='utf8'))


@figure(28, 'support-corpus', 147, True)
def corpus(s):
    data = aggregates('ecd3-counts.json')
    counts, cells = data['counts'], data['strata']
    reasons = [('scope', '整段含风险或医疗词'), ('format', '相邻角色或标签异常'),
               ('content', '长度或表述不符'), ('duplicate', '文本重复')]
    removed = sum(counts[key] for key, _ in reasons)
    assert counts['total'] - removed == counts['eligible'] == sum(cells.values())
    a, b = s.row(gap=18)
    a.label('各筛选步骤排除的回复', f"原有 {counts['total']:,} 轮")
    x = axis_map(0, 3000, 80, 225)
    a.axis(x, [0, 1000, 2000, 3000], 28, 106, 20, fmt=lambda t:f'{t:,}',
           gaps=[(31+20*i,43+20*i) for i in range(4)])
    for i, (key, reason) in enumerate(reasons):
        n = counts[key]
        y = 37 + 20*i
        a.left(2, y, reason, 7)
        if n:
            a.rect(x(0), y-4.5, x(n)-x(0), 9, R if key=='duplicate' else GRAY, z=2)
        a.left(x(n)+4, y, f'{n:,}', 7.05, RD if key=='duplicate' else INK, bold=True)
    a.seg(2, 112, 236, 112, LIGHT, .62)
    a.left(2, 124, f"排除 {removed:,} 轮", 7.65, RD, bold=True)
    a.right(236, 124, f"保留 {counts['eligible']:,} 轮", 7.65, TD, bold=True)
    a.left(2, 138, '按行序筛选，重复项只保留首次出现的回复。', 6.85, GRAY)
    b.label('候选回复的阶段与技巧', '单位为轮次')
    stages, skills = ['探索','安慰','行动'], ['澄清','支持','挑战']
    for j, label in enumerate(skills):
        b.txt(73 + 65*j, 23, label, 7.25, GRAY)
    for i, stage in enumerate(stages):
        y = 44 + i*28
        b.left(5, y, stage, 7.25, GRAY)
        for j, skill in enumerate(skills):
            n = cells[stage+'/'+skill]
            bg = tint(TD, .075 + .925 * n/max(cells.values()))
            b.rect(41+65*j, y-13.2, 63.4, 26.4, bg)
            b.txt(73+65*j, y, f'{n:,}', 8.35, contrast(bg), bold=n==max(cells.values()))
    b.seg(2, 120, 236, 120, LIGHT, .62)
    b.left(2, 136, '每组抽查 3 处', 7.45, TD, bold=True)
    b.right(236, 136, '9 组共 27 对相邻问答', 7.2, INK)


@figure(46, 'activity-change', 143)
def change(s):
    response = aggregates('regulation-data.json')['choices']
    counts, n = response['changes'], response['inputs']
    labels = ['未指定', '声音休息', '感官引导', '任务拆解']
    a = s.panel()
    a.title('撤去优先项后改变活动的组合数', f'每格 {n} 组')
    a.left(2, 24, '档案偏好', 7.1, GRAY)
    a.txt(138, 24, '本次手选', 7.1, GRAY)
    a.seg(45, 32, 231, 32, LIGHT, .6)
    for j, label in enumerate(labels):
        a.txt(66+47.5*j, 40, label, 7.0)
    for i, row in enumerate(counts):
        y = 58+i*22.8
        a.left(2, y, labels[i], 7.1)
        for j, k in enumerate(row):
            bg = WASH if k is None else tint(TD, .045 + .955*k/n)
            x = 66 + 47.5*j
            a.rect(x-22.95, y-10.55, 45.9, 21.1, bg)
            if k is None:
                a.txt(x, y, '无对照', 6.6, GRAY)
            else:
                a.txt(x, y, str(k), 8.0, contrast(bg), bold=k==n)


@figure(50, 'pause-ablation', 130)
def pause(s):
    review = aggregates('regulation-data.json')['review']
    signals = review['signals']
    rise, both, worse = (signals[k] for k in ('scoreOnly','both','feedbackOnly'))
    assert rise+both+worse == review['outcomes']['pause']
    a = s.panel()
    a.title('不同判据触发暂停提示的组合数', f'有效提交 {sum(signals.values())} 组')
    palette = [T, EDGE, R]
    for p, title, color in zip([2,86,160],['仅评分上升','两项均满足','仅报告不适'],palette):
        a.rect(p, 20, 7, 7, color)
        a.left(p+11, 23.5, title, 6.9)
    x = axis_map(0, 300, 52, 212)
    a.axis(x, [0,100,200,300], 37, 111, 120, gaps=[(39+26*i,57+26*i) for i in range(3)])
    for k, (lab, parts) in enumerate([('双判据', [rise,both,worse]), ('只看评分',[rise,both,0]),
                                       ('只看体验',[0,both,worse])]):
        y = 48+k*26
        a.left(2, y, lab, 7.1, INK, bold=k==0)
        start = 0
        for n, color in zip(parts,palette):
            if n:
                a.rect(x(start), y-7.5, x(start+n)-x(start), 15, color, z=2)
                a.txt(x(start+n/2), y, n, 7.15, WHITE, bold=True)
                start += n
        a.left(x(start)+4, y, start, 7.7, INK, bold=True)


@figure(47, 'practice-paths', 325, True)
def practice_paths(s):
    cases = [
        ('sound', '确认偏负向', '推荐 B', '背景声音选“安静休息”'),
        ('ground', '自述紧张', '推荐 G', '关闭声音，保留文字引导'),
        ('task', '自述紧张后改选', '手选 K', '按“再小一点”调整后暂停计时'),
    ]
    for a, (key, title, note, action) in zip(s.row(3, 12), cases):
        a.label(title, note)
        a.photo(1, 18, a.w-2, 135, 'practice/'+key+'-ready.png')
        a.seg(1, 159, a.w-1, 159, LIGHT)
        a.left(2, 168, action, 7.1, TD, bold=True)
        active = 'practice/'+key+'-active.png'
        with Image.open(IMAGE/active) as im:
            height = (a.w-2)*im.height/im.width
        assert height < 148
        a.photo(1, 178, a.w-2, height, active)
        if key=='task':
            a.photo(13, 262, a.w-26, 54, 'practice/task-pause.png')


@figure(49, 'practice-replies', 156, True)
def practice_replies(s):
    cases = [
        ('task', '自评下降，选“有帮助”', '追问细节'),
        ('worse', '仅改变主观体验', '建议暂停'),
        ('rise', '仅改变后测分数', '建议暂停'),
    ]
    widths = []
    for key, _, _ in cases:
        with Image.open(IMAGE/'practice'/(key+'-reply.png')) as im:
            widths.append(im.width)
    max_width = max(widths)
    for a, (key, title, outcome) in zip(s.row(3, 12), cases):
        a.label(title, outcome)
        a.photo(1, 18, a.w-2, 87.5, 'practice/'+key+'-scores.png')
        a.seg(1, 111, a.w-1, 111, LIGHT)
        # 采用相同的对话字号，短回复不放大。全部文字、头像和反馈均来自原始控件。
        reply = 'practice/'+key+'-reply.png'
        with Image.open(IMAGE/reply) as im:
            scale = (a.w-2)/max_width
            w, h = im.width*scale, im.height*scale
        assert w <= a.w and h <= 39
        a.photo(1, 117, w, h, reply)
