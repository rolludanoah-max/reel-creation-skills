"""python tools/finish_still.py in.jpg out.jpg : the finishing used on every frame (soft glow, contrast, colour, darker corners)"""
import subprocess,sys
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-filter_complex',"format=gbrp,split[a][b];[b]scale=270:-2,curves=all='0/0 0.66/0 1/0.9',gblur=sigma=9,scale=1080:1920[g];[a][g]blend=all_mode=screen:all_opacity=0.35,eq=contrast=1.08:saturation=1.16:gamma=1.10,vignette=PI/7",'-frames:v','1','-q:v','2',sys.argv[2]],check=True)
