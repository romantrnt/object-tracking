"""A small, reproducible figure style derived from the pinned website and PDF."""
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import font_manager as fm
import matplotlib.pyplot as plt
from common import REPO,RUN,folder
from dataclasses import replace
for f in ['cmunrm.ttf','cmunti.ttf','cmunbx.ttf']:
    fm.fontManager.addfont(str(REPO/'fonts'/f))
    if f!='cmunbx.ttf':fm.fontManager.ttflist[-1]=replace(fm.fontManager.ttflist[-1],weight=400)
ROMAN=fm.FontProperties(fname=str(REPO/'fonts/cmunrm.ttf')).get_name()
INK='#181b1d'; MUTED='#525960'; RULE='#d7dbdf'; TINT='#f1f3f5'
IR='#19598b'; LH='#346e39'; UWB='#553786'; IMU='#985506'; BAD='#b03724';TEAL='#00726e'
DARK={'#ffffff':'#08090a',INK:'#f4f3ed',MUTED:'#bfc2c6',RULE:'#383b3f',TINT:'#191d20',
    IR:'#78bce4',LH:'#9bc879',UWB:'#c3acf1',IMU:'#f4db5a',BAD:'#ff897b',TEAL:'#6ddbcc'}
mpl.rcParams.update({'svg.hashsalt':'ot-rd','svg.fonttype':'path','pdf.fonttype':42,'font.family':[ROMAN,'DejaVu Sans'],
    'font.size':13,'axes.titlesize':16,'axes.labelsize':12,'xtick.labelsize':11,'ytick.labelsize':11,
    'axes.titlepad':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.edgecolor':RULE,'axes.axisbelow':True,'axes.labelcolor':INK,'text.color':INK,'legend.frameon':False,
    'legend.fontsize':11.5,'axes.grid':True,'axes.grid.axis':'y','grid.color':RULE,'grid.linewidth':.64,
    'xtick.color':MUTED,'ytick.color':MUTED,'xtick.major.size':3,'ytick.major.size':0,
    'lines.linewidth':1.9,'figure.dpi':130,'savefig.dpi':168,'figure.facecolor':'#ffffff',
    'axes.facecolor':'#ffffff','axes.prop_cycle':mpl.cycler(color=[IR,UWB,LH,IMU,BAD,MUTED])})

def save(fig,name):
    """Standalone SVG switches palettes using the embedding surface's colour scheme."""
    out=folder('figures')
    fig.savefig(out/(name+'.png'),facecolor='white',bbox_inches='tight',pad_inches=.16)
    svg=out/(name+'.svg')
    fig.savefig(svg,facecolor='white',bbox_inches='tight',pad_inches=.16,metadata={'Date':None})
    data=svg.read_text()
    css='<style type="text/css">@media (prefers-color-scheme:dark){'
    for light,dark in DARK.items():
        for attr in ['fill','stroke']:
            css+=f'[style*="{attr}: {light}"]{{{attr}:{dark} !important}}'
    css+='}</style>'
    svg.write_text(data.replace('</svg>',css+'\n</svg>'))
    plt.close(fig)
