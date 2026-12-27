"""Silent visual-only evidence timeline prototype. Inputs are locally supplied licensed archive photographs."""
import argparse, json, math, subprocess as sp, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=720,1280,30
GOLD=(226,187,111); WHITE=(239,241,237); MUTED=(153,177,185); INK=(9,21,33)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
def ff(*args):sp.run(['ffmpeg','-v','error','-y',*map(str,args)],check=True)
def t(d,xy,s,size=28,fill=WHITE,b=False,anchor='la'):d.text(xy,s,font=font(size,b),fill=fill,anchor=anchor)
def shot(photo,out,title,sub,credit,seconds,mode):
    # Documentary crop retains the photographic subject; no generated photo or fabricated motion.
    n=round(seconds*FPS);z=f'1.00+0.025*on/{n}' if mode=='push' else f'1.025-0.025*on/{n}'
    vf=f"scale=680:800:force_original_aspect_ratio=decrease,pad=720:840:(ow-iw)/2:(oh-ih)/2:color=0x091521,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=720x840:fps={FPS},pad=720:1280:0:155:color=0x091521,setsar=1"
    with tempfile.TemporaryDirectory() as tmp:
        overlay=Path(tmp)/'overlay.png';im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
        d.rectangle((0,0,W,182),fill=(9,21,33,226));d.rectangle((0,945,W,H),fill=(9,21,33,235))
        d.line((56,53,664,53),fill=GOLD,width=2);t(d,(56,69),'UNCHARTED EVIDENCE',19,GOLD,True)
        t(d,(56,110),'ARCHIVE PHOTOGRAPH  /  NASA',17,WHITE)
        for i,line in enumerate(title.split('|')):t(d,(56,967+i*61),line,51,WHITE,True)
        t(d,(56,1107),sub,22,MUTED);t(d,(56,1152),credit,17,GOLD)
        im.save(overlay)
        ff('-i',photo,'-i',overlay,'-filter_complex',f'[0:v]{vf}[base];[base][1:v]overlay=0:0,format=yuv420p[v]','-map','[v]','-frames:v',n,'-c:v','libx264','-preset','veryfast','-crf',18,'-threads',2,out)
def timeline(out):
    n=180
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','2',str(out)]
    p=sp.Popen(cmd,stdin=sp.PIPE)
    for frame in range(n):
        e=frame/(n-1); elapsed=min(56,56*e)
        im=Image.new('RGB',(W,H),INK);d=ImageDraw.Draw(im)
        # Graph is conceptual timeline of reported time stamps, not actual telemetry.
        for x in range(50,680,50):d.line((x,305,x,980),fill=(23,42,54),width=1)
        for y in range(305,981,50):d.line((50,y,670,y),fill=(23,42,54),width=1)
        d.line((56,53,664,53),fill=GOLD,width=2);t(d,(56,69),'UNCHARTED EVIDENCE',19,GOLD,True)
        t(d,(56,110),'DOCUMENTED EVENT TIMELINE',17,MUTED)
        t(d,(56,167),'A mission in',49,WHITE,True);t(d,(56,226),'electrical crisis.',49,WHITE,True)
        y0,y1=373,938; x=147
        d.line((x,y0,x,y1),fill=(55,79,90),width=5)
        yy=lambda sec:y0+(y1-y0)*sec/56
        d.line((x,y0,x,yy(elapsed)),fill=GOLD,width=7)
        for sec,label,desc in [(0,'LIFTOFF','Apollo 12'),(36.5,'FIRST STRIKE','Lightning discharge'),(52,'SECOND STRIKE','Electrical disturbance')]:
            py=yy(sec); active=elapsed>=sec; col=GOLD if active else MUTED
            d.ellipse((x-10,py-10,x+10,py+10),fill=col)
            t(d,(182,py-18),f'{sec:g} s  •  {label}',24,col,True);t(d,(182,py+17),desc,19,WHITE if active else MUTED)
        py=yy(elapsed);d.ellipse((x-20,py-20,x+20,py+20),outline=GOLD,width=3)
        t(d,(56,1010),f'T + {elapsed:04.1f} s',49,GOLD,True)
        t(d,(56,1080),'Time compressed for illustration.',20,MUTED)
        t(d,(56,1157),'SOURCE: NASA SCIENCE  /  14 NOV 1969',16,GOLD)
        p.stdin.write(im.tobytes())
    p.stdin.close();assert p.wait()==0
def main():
    a=argparse.ArgumentParser();a.add_argument('--asset-dir',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        q=Path(d);shot(args.asset_dir/'apollo1.jpg',q/'a.mp4','36 seconds later,|lightning struck.','Apollo 12  •  14 November 1969','NASA S69-58883',3,'push')
        timeline(q/'b.mp4')
        shot(args.asset_dir/'apollo2.jpg',q/'c.mp4','SCE to AUX.|Readings restored.','The crew completed the lunar mission.','NASA S69-58564',4,'pull')
        (q/'concat.txt').write_text("file a.mp4\nfile b.mp4\nfile c.mp4\n")
        ff('-f','concat','-safe',0,'-i',q/'concat.txt','-vf','scale=1080:1920:flags=lanczos,setsar=1','-c:v','libx264','-preset','veryfast','-crf',18,'-threads',3,'-an','-movflags','+faststart',out)
    ff('-i',out,'-f','null','-')
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate:format=duration,size','-of','json',out]))
    assert data['streams'][0]['width']==1080 and data['streams'][0]['height']==1920
    assert abs(float(data['format']['duration'])-13)<.1
    print(json.dumps(data,indent=2))
if __name__=='__main__':main()
