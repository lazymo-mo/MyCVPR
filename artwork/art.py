"""Drawing and production utilities. Distances are PDF points, with y increasing downwards."""
from __future__ import annotations

import json
import math
import os
import re
import string
import sys
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager, patches, colors
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / 'figures'
REVIEW = Path(os.environ.get('FIGURE_REVIEW', ROOT.parent / 'figure-review'))
QA = REVIEW / '检查'
for d in (QA, REVIEW / '矢量图', REVIEW / '预览', REVIEW / '单图', REVIEW / '印刷图'):
    d.mkdir(parents=True, exist_ok=True)

if os.getenv('FIGURE_TOOLS'):
    sys.path.insert(0, os.environ['FIGURE_TOOLS'])
from audit_panel_alignment import require_matplotlib_panel_alignment
import audit_pdf_text
import audit_figure_collisions as collision
import audit_svg_schematic

def svg_rotation(match):
    """Represent a text rotation about (x,y) as the equivalent SVG matrix."""
    angle,x,y=map(float,match.groups())
    if angle==0: return ''
    radians=math.radians(angle)
    c,s=round(math.cos(radians),14),round(math.sin(radians),14)
    e,f=x-c*x+s*y,y-s*x-c*y
    return f' transform="matrix({c:g} {s:g} {-s:g} {c:g} {e:.9f} {f:.9f})"'


SINGLE, DOUBLE = 236.25, 495.0
INK, EDGE, GRAY, LIGHT, WASH = '#202830', '#35444F', '#50616E', '#C7D0D6', '#F0F3F5'
T, TD, PALE, TM = '#007F83', '#005F65', '#E0F2F0', '#64B9B1'
R, RD, PEACH = '#C0522C', '#973913', '#FBEAE1'
B, BD, FOG = '#5B72A1', '#405782', '#EAF0F8'
WHITE = '#FFFFFF'
DASH = (0, (2.4, 1.75))
DOT = (0, (1, 1.6))
CATS = ['负向', '中性', '正向']
COND = ['完整', '缺文本', '缺画面', '缺音频']
METRICS = ['准确率', 'Macro-F1']
FONTS = {f.name for f in font_manager.fontManager.ttflist}
CJK = next((x for x in ['DengXian','Microsoft YaHei','Noto Sans CJK SC','Source Han Sans SC','PingFang SC'] if x in FONTS), None)
if CJK is None:
    raise RuntimeError('Install a CJK sans-serif typeface before exporting.')
LATIN = 'Arial' if 'Arial' in FONTS else 'Liberation Sans'
mpl.rcParams.update({
    'font.family': [LATIN, CJK, 'DejaVu Sans'], 'font.size': 7, 'axes.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
    'svg.fonttype': 'none', 'pdf.fonttype': 42, 'svg.hashsalt': 'gyty',
    'mathtext.fontset': 'dejavusans', 'savefig.facecolor': WHITE, 'axes.unicode_minus': True,
    'lines.solid_capstyle': 'butt', 'patch.linewidth': .55, 'savefig.pad_inches': 0,
    'image.composite_image': False, 'text.hinting': 'none', 'pdf.compression': 6,
})
FIGURES = {}


def figure(n, key, height, wide=False):
    def decorator(draw):
        FIGURES[n] = (key, height, DOUBLE if wide else SINGLE, draw)
        return draw
    return decorator


def tint(color, amount):
    if not 0 <= amount <= 1:
        raise ValueError(f'out-of-range tint {amount}')
    return colors.to_hex(1 - (1 - np.array(colors.to_rgb(color))) * amount)


def contrast(color):
    s = np.array(colors.to_rgb(color))
    lin = np.where(s <= .04045, s / 12.92, ((s+.055)/1.055)**2.4)
    y = np.dot(lin, [.2126,.7152,.0722])
    # Use black or white in mid-tone cells for a contrast ratio of at least 4.5.
    if y < .179: return WHITE
    return '#000000' if y < .235 else '#131F27'


def number(val, signed=True, precision=2):
    if abs(val) < .5*10**(-precision):
        val = 0
    prefix = '+' if signed and val > 0 else ''
    return prefix + f'{val:.{precision}f}'.replace('-', '−')


def axis_map(low, high, a, b):
    assert high > low
    return lambda v: a+(b-a)*(v-low)/(high-low)


class Art:
    def __init__(self, fig, x, y, w, h, label):
        fw, fh = fig.get_size_inches()*72
        self.fig, self.w, self.h = fig, w, h
        self.ax = fig.add_axes([x/fw, (fh-y-h)/fh, w/fw, h/fh], label=label)
        self.ax.set(xlim=(0,w), ylim=(h,0))
        self.ax.set_axis_off()
        self.ax.set_gid('panel-'+label)
        self.name = label
        self._ids = {}

    def id(self, hint):
        key = re.sub('[^A-Za-z0-9_.\u4e00-\u9fff]+','-',str(hint)).strip('-')[:32] or 'object'
        self._ids[key] = self._ids.get(key,0)+1
        return self.name+'-'+key+'-'+str(self._ids[key])

    def txt(self, x, y, text, size=7, color=INK, ha='center', bold=False, *,
            angle=0, leading=None, va='center', name=None, z=6):
        lines = str(text).split('\n')
        if len(lines)>1:
            for i, node in enumerate(lines):
                self.txt(x,y+(i-(len(lines)-1)/2)*(leading or size*1.39),node,size,color,ha,bold,
                         angle=angle,va=va,name=name,z=z)
            return
        if not str(text): return
        if size < 5: raise ValueError(text)
        self.ax.text(x,y,str(text),va=va,ha=ha,color=color,weight='bold' if bold else 'normal',
                     fontsize=size,rotation=angle,rotation_mode='anchor',clip_on=False,
                     gid=self.id(name or text),zorder=z)

    def left(self, x, y, text, *args, **kwargs):
        return self.txt(x,y,text,*args,ha='left',**kwargs)

    def right(self, x, y, text, *args, **kwargs):
        return self.txt(x,y,text,*args,ha='right',**kwargs)

    def label(self, title, desc='', x=1.5, y=7.2):
        self.left(x,y,self.name,9.2,INK,bold=True)
        self.left(x+13,y,title,7.85,INK,bold=True)
        if desc: self.right(self.w-1.6,y,desc,6.65,GRAY)

    def title(self, title, desc='', y=7.2, x=1.5):
        self.left(x,y,title,7.8,INK,bold=True)
        if desc: self.right(self.w-1.6,y,desc,6.65,GRAY)

    def line(self, points, color=EDGE, lw=.62, ls='-', z=2, name='link'):
        xx, yy = zip(*points)
        self.ax.plot(xx,yy,color=color,lw=lw,ls=ls,clip_on=False,zorder=z,
                     solid_joinstyle='round',gid=self.id(name))

    def seg(self,x,y,u,v,color=EDGE,lw=.62,ls='-',z=2):
        self.line([(x,y),(u,v)],color,lw,ls,z)

    def rect(self, x, y, w, h, fill=WASH, ec='none', lw=.55, ls='-', z=1, name='field'):
        assert w>0 and h>0, (x,y,w,h)
        self.ax.add_patch(patches.Rectangle((x,y),w,h,fc=fill,ec=ec,lw=lw,ls=ls,clip_on=False,
                                            gid=self.id(name),zorder=z))

    def poly(self, pts, color, ec='none', lw=.45, z=1, name='area'):
        self.ax.add_patch(patches.Polygon(pts,closed=True,fc=color,ec=ec,lw=lw,zorder=z,
                                         clip_on=False,gid=self.id(name)))

    def mark(self,x,y,c=T,r=2.25,marker='o',open_=False,lw=.82,z=4):
        self.ax.plot(x,y,linestyle='None',marker=marker,ms=r*2,mfc=WHITE if open_ else c,
                     mec=c,mew=lw if open_ else .2,zorder=z,clip_on=False,gid=self.id('point'))

    def arrow(self, pts, color=EDGE, lw=.7, ls='-', head=3.6, z=3):
        p,q = np.array(pts[-2],float),np.array(pts[-1],float)
        length = np.linalg.norm(q-p)
        if length < head: raise ValueError(f'short arrow {pts}')
        unit = (q-p)/length
        end = q-unit*head
        d = np.array([-unit[1],unit[0]])*.44*head
        self.line(list(pts[:-1])+[end+unit*.6],color,lw,ls,z,'edge')
        self.poly([q,end+d,end-d],color,z=z,name='arrowhead')

    def to(self,x,y,u,v,color=EDGE,lw=.7,ls='-',head=3.6):
        self.arrow([(x,y),(u,v)],color,lw,ls,head)

    def node(self,x,y,w,h,title,body='',mode='',*,fs=7,small=6.8,lead=9.6,heavy=False):
        palette={'':(WASH,'none',INK), 'open':(WHITE,'#A1AEB7',INK),
                 'on':(PALE,'none',TD), 'focus':(PALE,T,TD), 'loss':(PEACH,'none',RD),
                 'risk':(PEACH,R,RD), 'cool':(FOG,'none',BD), 'plain':(WHITE,'none',INK)}
        fill,ec,color=palette[mode]
        self.rect(x,y,w,h,fill,ec,.75,name='block-'+title)
        n=len(body.split('\n')) if body else 0
        cy=y+h/2-n*lead/2
        self.txt(x+w/2,cy,title,fs,color,bold=heavy)
        if n: self.txt(x+w/2,cy+lead*(n+1)/2,body,small,INK,leading=lead)

    def photo(self,x,y,w,h,file):
        source=IMAGE/file
        with Image.open(source) as im:
            a=np.asarray(im.convert('RGB'))
        ratio=min(w/a.shape[1],h/a.shape[0])
        wt,ht=a.shape[1]*ratio,a.shape[0]*ratio
        dx,dy=x+(w-wt)/2,y+(h-ht)/2
        self.ax.imshow(a,extent=(dx,dx+wt,dy+ht,dy),interpolation='none',origin='upper',
                       aspect='auto',zorder=1,gid=self.id('image-'+source.stem))
        return dx,dy,wt,ht

    def axis(self, xfun, ticks, top, bottom, label_y, *, zero=False, fmt=str, ls='-', gaps=()):
        for t in ticks:
            x=xfun(t)
            strong=(zero and t==0)
            self.txt(x,label_y,fmt(t).replace('-','−'),6.6,INK if strong else GRAY)
            for a,b in zip([top]+[g[1] for g in gaps],[g[0] for g in gaps]+[bottom]):
                self.seg(x,a,x,b,GRAY if strong else '#D5DDE0',.68 if strong else .4,ls,z=1.6)

    def interval(self,xmap,y,val,lo,hi,color=T,shape='o'):
        assert lo<=val<=hi
        self.seg(xmap(lo),y,xmap(hi),y,color,.96)
        for x in (lo,hi): self.seg(xmap(x),y-2.15,xmap(x),y+2.15,color,.76)
        self.mark(xmap(val),y,color,2.2,shape)


class Sheet:
    def __init__(self,w,h):
        self.w,self.h=w,h
        self.fig=plt.figure(figsize=(w/72,h/72),dpi=360,facecolor=WHITE,layout=None)
        self.panels=[]
        self.rows=[]
        self.cols=[]
        self.bg=None

    def panel(self,x=0,y=0,w=None,h=None):
        a=Art(self.fig,x,y,w or self.w,h or self.h,string.ascii_lowercase[len(self.panels)])
        self.panels.append(a)
        return a

    def layer(self):
        if self.bg is None:
            self.bg=Art(self.fig,0,0,self.w,self.h,'linkage')
            self.bg.ax.set_zorder(3)
            self.bg.ax.patch.set_visible(False)
        return self.bg

    def row(self,n=2,gap=15,*,y=0,h=None,widths=None,x=0):
        widths=widths or [(self.w-2*x-(n-1)*gap)/n]*n
        out=[]
        for w in widths:
            out.append(self.panel(x,y,w,h or self.h-y))
            x+=w+gap
        self.rows.append([a.name for a in out])
        return out

    def column(self,n=2,gap=9,*,y=0,heights=None):
        heights=heights or [(self.h-y-(n-1)*gap)/n]*n
        out=[]
        for h in heights:
            out.append(self.panel(0,y,self.w,h))
            y+=h+gap
        self.cols.append([a.name for a in out])
        return out

    def output(self,n,key):
        stem=f'{n:02d}-{key}'
        pdf=REVIEW/'单图'/(stem+'.pdf')
        svg=REVIEW/'矢量图'/(stem+'.svg')
        self.fig.canvas.draw()
        require_matplotlib_panel_alignment(
            self.fig,axes=[a.ax for a in self.panels],panel_ids=[a.name for a in self.panels],
            row_groups=self.rows,column_groups=self.cols,require_panel_labels=len(self.panels)>1,
            json_out=QA/(stem+'.alignment.json'),tolerance_pt=1.5,gutter_tolerance_pt=1.5,strict=True)
        self.fig.savefig(pdf,dpi=600,metadata={'CreationDate':None,'Title':stem})
        self.fig.savefig(svg,dpi=600,metadata={'Date':None,'Title':stem})
        # Matplotlib writes an external DTD identifier and CSS pixel sizes.
        # Width, height and viewBox use print points. Use explicit SVG user units.
        xml=re.sub(r'<!DOCTYPE[^>]*>\s*','',svg.read_text(encoding='utf8'))
        xml=re.sub(r'style="([^"]*?)font-size:\s*([0-9.]+)px;\s*',r'font-size="\2" style="\1',xml)
        xml=re.sub(r' transform="rotate\(([-.0-9]+) ([-.0-9]+) ([-.0-9]+)\)"',svg_rotation,xml)
        svg.write_text(xml,encoding='utf8')
        svg_check=audit_svg_schematic.audit_svg(svg.read_bytes())
        texts=audit_pdf_text.audit_pdf(pdf.read_bytes(), minimum_pt=5.0)
        hits=collision.audit_pdf(pdf)
        overlay=QA/(stem+'.collision-audit.pdf')
        if hits.get('findings'):
            collision.write_overlay_pdf(pdf,overlay,hits['findings'])
        elif overlay.is_file():
            overlay.unlink()  # A diagnostic from an earlier render of this exact figure.
        for ext, result in [('text',texts),('collision-audit',hits),('svg',svg_check)]:
            if 'pdf' in result: result['pdf']=pdf.name
            (QA/(stem+'.'+ext+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
        self.fig.savefig(REVIEW/'预览'/(stem+'.png'),dpi=360)
        self.fig.savefig(REVIEW/'印刷图'/(stem+'.tiff'),dpi=600,pil_kwargs={'compression':'tiff_lzw'})
        plt.close(self.fig)
        fails=[r for r in svg_check['findings'] if r['severity']=='FAIL']
        ok=(not fails and svg_check['auditable'] and texts['auditable'] and
            not texts['below_minimum_count'] and not texts['spacing_issue_count'] and
            not collision.exit_code(hits))
        print(stem,'OK' if ok else 'REVISE',len(self.panels),'panel(s), min pt',texts['minimum_found_pt'],
              'geometry',len(hits['findings']),'svg errors',len(fails),flush=True)
        if not ok:
            for f in fails[:4]+hits['findings'][:5]:
                print(str(f)[:230])
        return ok


def export(numbers):
    errors=[]
    for n in numbers:
        key,h,w,draw=FIGURES[n]
        sheet=Sheet(w,h)
        draw(sheet)
        if not sheet.output(n,key): errors.append(n)
    if errors: raise SystemExit(f'Revise figures {errors}')
