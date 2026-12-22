"""复现论文中的调节页截图。请使用观颜听语项目的 Python 环境，在本机运行。"""
import argparse
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

args = argparse.ArgumentParser(description=__doc__)
args.add_argument('--project', type=Path, default=Path(__file__).resolve().parents[2] / '观颜听语')
args.add_argument('--out', type=Path, required=True)
options = args.parse_args()
out = options.out.resolve()
out.mkdir(parents=True, exist_ok=True)
os.chdir(options.project)
sys.path.insert(0, str(Path.cwd()))
os.environ.update(QT_QPA_PLATFORM='offscreen', QT_QUICK_BACKEND='software', QT_SCALE_FACTOR='2',
                  GUANYAN_SYSTEM_VOICE='1', HF_HUB_OFFLINE='1')
for key in ('DEEPSEEK_API_KEY', 'MODEL_API_KEY', 'OPENAI_API_KEY'):
    os.environ.pop(key, None)

from scripts.check_chat import ChatProbe
from scripts.check_presentation import QApplication, StudioStore, configure_environment, wait, wait_for
from PySide6.QtCore import QRect
from emotion_assistant import deepseek_service
from emotion_assistant.c2 import LABELS, classify
from emotion_assistant.c2.explanation import explain
from emotion_assistant.observation import c2_packet
from emotion_assistant.studio_host import StudioWidget


def r4():
    def scores(*p):
        return dict(zip(LABELS, p, strict=True))

    def branch(*p):
        return dict(status='ok', label=LABELS[p.index(max(p))], scores=scores(*p),
                    used_modalities=['visual', 'text'])

    teacher = branch(.5, .15, .35)
    teacher['per_modality_scores'] = dict(visual=scores(.1, .2, .7), text=scores(.58, .17, .25))
    clip = classify('no_audio', branch(.4, .1, .5), branch(.1, .1, .8), teacher)
    decision = explain(clip)
    assert decision['rule'] == 'keep_no_audio_polarity' and decision['label'] == 'negative'
    packet = c2_packet(clip, source='session', start=0, end=8)
    assert packet['conflict'] and packet['visual'] == 'positive' and packet['recognition']['text'] == 'negative'
    return packet


def replay(root, name, *, post=4, feedback='helpful'):
    studio = StudioWidget(store=StudioStore())
    studio.resize(756, 820)
    studio.show()
    c = ChatProbe(SimpleNamespace(studio=studio), root/'empty.jsonl')
    studio.open(r4())
    studio.page.failed.connect(c.errors.append)
    studio.page.setAudioMuted(True)
    evidence = []

    def shot(tag, *selectors):
        # 按组件外接矩形直接截取 Qt 视图。保留整屏，另存所选区域和检查记录。
        # QWebEngine 的合成帧有时比 DOM 晚，等过控件过渡后再等两个绘制帧。
        wait(540)
        c.js("window.paperFrameReady=false;requestAnimationFrame(()=>requestAnimationFrame(()=>{window.paperFrameReady=true}))")
        wait_for(lambda:c.js("window.paperFrameReady===true"))
        wait(135)
        state = json.loads(c.js("""JSON.stringify((selectors=>{
          const nodes=selectors.map(s=>document.querySelector(s));
          const boxes=nodes.map(e=>e.getBoundingClientRect());
          return {rect:[Math.min(...boxes.map(b=>b.left)),Math.min(...boxes.map(b=>b.top)),
                        Math.max(...boxes.map(b=>b.right)),Math.max(...boxes.map(b=>b.bottom))],
            text:nodes.map(n=>n.innerText),scale:devicePixelRatio,
            feeling:document.querySelector('#walk-label').innerText,
            stage:document.querySelector('#walk-stage>div:not([hidden])').id,
            selected:document.querySelector('#walk-options [aria-pressed=true]')?.value,
            local:document.querySelector('#talk-status').innerText};
        })(%s))""" % json.dumps(selectors)))
        x0,y0,x1,y1 = state['rect']
        x, y = math.floor(x0), math.floor(y0)
        rect = QRect(x,y,math.ceil(x1)-x,math.ceil(y1)-y).adjusted(-2,-2,2,2)
        assert rect.isValid() and studio.view.rect().contains(rect), (tag, state)
        assert '本地引导' in state['local'] and state['scale'] == 2, state
        assert studio.view.grab(rect).save(str(out/(tag+'.png')))
        assert studio.view.grab().save(str(out/(tag+'-full.png')))
        evidence.append(dict(tag=tag, selectors=selectors, **state))
        print(tag, rect.width(), rect.height(), ' '.join(state['text']).replace('\n',' '), flush=True)

    try:
        wait_for(lambda:studio.online,20)
        wait_for(lambda:c.text('#walk-state')=='待确认' and c.selected()=='break')
        assert c.text('#walk-hint')=='画面与文字有分歧，优先听你怎么说。'
        if name=='sound':
            c.click('#walk-accept')
            assert c.selected()=='break'
        else:
            c.say('我其实很紧张')
            wait_for(lambda:c.text('#walk-label')=='紧张' and c.selected()=='grounding')
            if name!='ground':
                c.click('#walk-options button[value=task_split]')
                assert c.selected()=='task_split' and c.text('#walk-label')=='紧张'
        if name in ('sound','ground','task'):
            wait(340)
            shot(name+'-ready','#walk-ready .walk-heading','#walk-options','#walk-brief')
        c.click('#walk-pre button:nth-child(7)')
        c.click('#walk-start')
        wait_for(lambda:c.shown('#walk-active'))
        if name=='sound':
            c.js("(()=>{const e=document.querySelector('#walk-track');e.value='quiet';e.dispatchEvent(new Event('change'));})()")
            wait_for(lambda:'安静休息中' in c.text('#walk-audio'))
            shot('sound-active','#walk-active .walk-heading','#walk-step','#walk-music','#walk-sound')
        elif name=='ground':
            c.click('#walk-silence')
            wait_for(lambda:'已关闭声音' in c.text('#walk-audio'))
            shot('ground-active','#walk-active .walk-heading','#walk-step','#walk-sound')
        else:
            c.click('#walk-next')
            assert c.text('#walk-step-name').startswith('2 / 3')
            c.say('再小一点')
            wait_for(lambda:'只找到一个入口' in c.text('#walk-step-name'))
            c.say('暂停')
            wait_for(lambda:c.text('#walk-timer')=='已暂停')
            if name=='task':
                shot('task-active','#walk-active .walk-heading','#walk-step')
                shot('task-pause','#talk-log li.mine:nth-last-child(2) p','#talk-log li:last-child small')
            c.say('继续')
            wait_for(lambda:c.text('#walk-timer')!='已暂停')
            c.say('跳过这一步')
            wait_for(lambda:c.text('#walk-step-name').startswith('3 / 3'))
        c.click('#walk-finish')
        wait_for(lambda:c.shown('#walk-assess'))
        assert '6 分' in c.text('#walk-before')
        if name in ('sound','ground'):
            c.click('#walk-skip')
            wait_for(lambda:'跳过' in c.text('#walk-complete'))
        else:
            c.click(f'#walk-post button:nth-child({post+1})')
            c.click(f'#walk-help button[value={feedback}]')
            if name=='task':
                shot('task-assess','#walk-assess h2','#walk-help')
            c.click('#walk-submit')
            wait_for(lambda:c.shown('#walk-result'))
            assert (c.text('#walk-before-score'),c.text('#walk-after-score'))==('6',str(post))
            assert ('更不舒服' if feedback=='worse' else '有帮助') in c.text('#walk-response')
            reply='#talk-log li:last-child .talk-entry p'
            expected='先放下练习' if feedback=='worse' or post>6 else '帮到了你'
            wait_for(lambda:expected in c.text(reply))
            shot(name+'-scores','.walk-comparison','#walk-delta','#walk-response')
            shot(name+'-reply','#talk-log li:last-child .talk-avatar',reply)
            c.click('#walk-again')
            wait_for(lambda:c.selected()=='grounding' and c.text('#walk-label')=='紧张')
            assert not c.js("!!document.querySelector('#walk-pre [aria-pressed=true]')")
        assert not c.requests and not c.errors
        (out/(name+'.json')).write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf8')
    except Exception:
        print(c.js('document.body.innerText')[-700:],flush=True)
        raise
    finally:
        studio.shutdown()
        studio.close()
        studio.deleteLater()
        wait(160)
        app.processEvents()


configure_environment()
app=QApplication([])
with TemporaryDirectory(prefix='paper-feedback-') as folder:
    folder=Path(folder)
    with patch.object(deepseek_service,'CONFIG',folder/'no-service.env'):
        for run in ('sound','ground','task','worse','rise'):
            replay(folder,run,post=7 if run=='rise' else 4,feedback='worse' if run=='worse' else 'helpful')
