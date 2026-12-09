from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from concurrent.futures import ThreadPoolExecutor
import math, random, subprocess as sp, wave, os

p=Path(__file__).resolve().parent
os.chdir(p)
W,H=720,1280
gold='#e7b775'; ivory='#f7efdb'; blue='#a2ceca'
serif='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
sans='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(sz, face=sans):return ImageFont.truetype(face,sz)
def label(d, s, y, sz=25, color=ivory, face=sans):
    d.text((360,y),s,font=font(sz,face),fill=color,anchor='mt',stroke_width=0)
def ff(*args):
    sp.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
def secs(f):
    return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],text=True))
def gear(d,c,r,n,phase):
    cx,cy=c
    pts=[]
    for j in range(4*n):
        a=phase+j*math.tau/(4*n)
        rr=r if j%4 in (1,2) else r*.86
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill='#956841',outline='#e2ae69',width=3)
    d.ellipse((cx-r*.69,cy-r*.69,cx+r*.69,cy+r*.69),fill='#352c2b',outline=gold,width=2)
    for j in range(6):
        a=phase+j*math.tau/6
        d.line((cx,cy,cx+r*.70*math.cos(a),cy+r*.70*math.sin(a)),fill='#ad8358',width=max(3,int(r*.07)))
    d.ellipse((cx-r*.15,cy-r*.15,cx+r*.15,cy+r*.15),fill='#ccab77')
subtitles=(p/'script.txt').read_text().splitlines()
panels=[
('THE BRONZE THAT','SHOULDN’T EXIST','FRAGMENT A  /  FRONT','front.webp'),
('A SHIPWRECK','OFF GREECE','ANTIKYTHERA  /  1900','sea'),
('A ROCK WITH','GEAR TEETH','FRAGMENT A  /  BACK','back.webp'),
('AN ANCIENT','GEARED MACHINE','MODERN RECONSTRUCTION','model.jpg'),
('30 GEARS','SURVIVE','ILLUSTRATION  /  GEAR TRAIN','gear'),
('TURNING','THROUGH TIME','ILLUSTRATION  /  ASTRONOMICAL DIAL','dial'),
('223 LUNAR','MONTHS','ILLUSTRATION  /  ECLIPSE CYCLE','eclipse'),
('ANCIENT','GAMES','AN ATHLETIC FESTIVAL CALENDAR','dial'),
('A BRONZE','USER GUIDE','FRAGMENT A  /  FRONT','front.webp'),
('THE MISSING','GEARS','FRAGMENT A  /  BACK','back.webp'),
('A PUZZLE','IN FRAGMENTS','THE ANTIKYTHERA MECHANISM','front.webp'),
('WHAT ELSE','WAS LOST?','ECHOES ACROSS TIME','sea'),
]
noise=random.Random(22)
stars=[(noise.randrange(50,670),noise.randrange(320,855),noise.randrange(1,4)) for _ in range(140)]
gradient=Image.new('RGB',(1,H)); gradient.putdata([(round(8+12*y/H),round(18+16*y/H),round(24+12*y/H)) for y in range(H)])
backdrop=gradient.resize((W,H))

def layout(i,phase=0):
    im=backdrop.copy(); d=ImageDraw.Draw(im)
    a,b,tag,kind=panels[i]
    d.line((60,110,660,110),fill='#8b7559',width=1)
    label(d,'E C H O E S   A C R O S S   T I M E',67,18,gold)
    label(d,a,148,45,ivory,serif); label(d,b,204,48,ivory,serif)
    if '.' in kind:
        photo=Image.open(kind).convert('RGB'); photo.thumbnail((671,570),Image.Resampling.LANCZOS)
        im.paste(photo,((W-photo.width)//2,326+(570-photo.height)//2))
    else:
        for x,y,r in stars:
            d.ellipse((x,y,x+r,y+r),fill='#31545b')
        if kind=='gear':
            for c,r,n,direction in [((280,583),137,22,1),((477,657),86,14,-1),((462,443),71,12,-1)]:
                gear(d,c,r,n,phase*direction)
        elif kind in ('dial','eclipse'):
            cx,cy=360,595
            for r in (107,156,198,230):
                d.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#516f71',width=2)
            for j in range(72):
                theta=j*math.tau/72
                r=218 if j%6==0 else 224
                d.line((cx+r*math.cos(theta),cy+r*math.sin(theta),cx+231*math.cos(theta),cy+231*math.sin(theta)),fill=gold,width=2)
            if kind=='eclipse':
                d.ellipse((285,520,435,670),fill='#f2c788')
                d.ellipse((287+int(55*math.cos(phase)),517,441+int(55*math.cos(phase)),671),fill='#14242a',outline='#d1a16b',width=3)
            else:
                for j,r,sz,col in [(0,156,14,gold),(1,107,9,ivory)]:
                    theta=phase*(1+j*.5)+j*.9
                    x,y=cx+r*math.cos(theta),cy+r*math.sin(theta)
                    d.line((cx,cy,x,y),fill='#a4b6ab',width=3)
                    d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=col)
        else:
            d.polygon([(160,318),(266,318),(450,862),(329,862)],fill='#18353d')
            for x,y,r in stars:
                y=326+(y-326+int(60*phase))%510
                d.ellipse((x,y,x+r,y+r),fill='#5b8e8e')
            for j in range(5):
                y=610+j*33
                d.arc((118-j*9,y-50,620+j*8,y+155),5,173,fill='#345e64',width=2)
            label(d,'ANTIKYTHERA',579,30,gold,serif)
            label(d,'AEGEAN SEA',621,17,blue)
    d.rectangle((48,305,672,890),outline='#8b7559',width=1)
    label(d,tag,916,17,gold)
    for j in range(len(panels)):
        x=63+j*50
        d.rectangle((x,1160,x+40,1163),fill=gold if j<=i else '#405255')
    return im

def stamp(sec):
    n=round(sec*100)
    return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'

voices=[]
for i,line in enumerate(subtitles):
    dst=f'raw{i}.wav'
    source=f'voice{i}.wav'
    if Path(source).exists() and Path(source).stat().st_size>1000:
        ff('-i',source,'-ac',1,'-ar',48000,dst)
    else:
        Path('flite.txt').write_text(line.replace('’',"'"),encoding='utf-8')
        ff('-f','lavfi','-i','flite=textfile=flite.txt:voice=slt','-ac',1,'-ar',48000,dst)
    voices.append(secs(dst))
speed=sum(voices)/(87-0.4*len(voices))
frames=[round((q/speed+.4)*24) for q in voices]
frames[-1]+=87*24-sum(frames)

def make_scene(i):
    n=frames[i]; duration=n/24
    mode=panels[i][-1]
    motion='.' not in mode
    if motion:
        proc=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast','-crf','19','-pix_fmt','yuv420p',f'shot{i}.mp4'],stdin=sp.PIPE)
        for j in range(n):
            proc.stdin.write(layout(i,j/24*.41).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Video render failed')
    else:
        layout(i).save(f'card{i}.png')
        zoom = f'1.005+0.046*on/{n}' if i%2==0 else f'1.05-0.044*on/{n}'
        ff('-i',f'card{i}.png','-filter_threads',1,'-vf',f'scale=1440:2560,zoompan=z={zoom}:x=iw/2-iw/zoom/2:y=ih/2-ih/zoom/2:d={n}:s=720x1280:fps=24,setsar=1','-frames:v',n,'-an','-c:v','libx264','-threads',2,'-preset','fast','-crf',19,'-pix_fmt','yuv420p',f'shot{i}.mp4')
    ff('-i',f'raw{i}.wav','-af',f'atempo={speed:.5f},highpass=f=65,apad','-t',duration,'-ar',48000,'-ac',1,f'a{i}.wav')

with ThreadPoolExecutor(4) as pool:list(pool.map(make_scene,range(len(panels))))
end=backdrop.copy(); d=ImageDraw.Draw(end)
label(d,'ECHOES ACROSS TIME',340,38,gold,serif)
label(d,'ANCIENT MYSTERIES',400,25)
label(d,'THE ANTIKYTHERA MECHANISM',550,22,blue)
for j,line in enumerate(Path('credits.txt').read_text().splitlines()):label(d,line,680+j*30,15)
end.save('credit.png')
ff('-loop',1,'-framerate',24,'-i','credit.png','-t',3,'-an','-c:v','libx264','-threads',2,'-preset','fast','-pix_fmt','yuv420p','credit.mp4')
ff('-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',3,'credit.wav')
Path('vlist').write_text(''.join(f'file shot{i}.mp4\n' for i in range(len(panels)))+'file credit.mp4\n')
Path('alist').write_text(''.join(f'file a{i}.wav\n' for i in range(len(panels)))+'file credit.wav\n')
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,32,&H00FFF7E5,&H00FFF7E5,&H000E1519,&H000E1519,-1,0,0,0,100,100,0,0,1,2,0,2,63,63,164,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
t=0
for i,line in enumerate(subtitles):
    words=line.split()
    chunks=[' '.join(words[j:j+7]) for j in range(0,len(words),7)]
    weights=[len(c) for c in chunks]; final=t+frames[i]/24
    for j,c in enumerate(chunks):
        a=t+(final-t-.26)*sum(weights[:j])/sum(weights)
        b=t+(final-t-.26)*sum(weights[:j+1])/sum(weights)
        ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},Caption,,0,0,0,,{c}\n'
    t=final
Path('captions.ass').write_text(ass)
ff('-f','concat','-safe',0,'-i','vlist','-f','concat','-safe',0,'-i','alist',
   '-filter_threads',1,'-vf','ass=captions.ass','-af','alimiter=limit=0.92',
   '-c:v','libx264','-threads',4,'-preset','fast','-crf',19,'-c:a','aac','-b:a','112k',
   '-movflags','+faststart','../Echoes-Across-Time-Antikythera.mp4')
