import cv2, numpy as np, subprocess, math, random
words=[25,7,5,40,10,18,11,23,8]  # narration words per scene (first 9 scenes)
total=30.0; fps=24; W,H=1920,1080
audio_len=56.29
# scene start times proportional to words over the preview length
tot=sum(words); starts=[]; t=0
for w in words: starts.append(t); t+=w/tot*audio_len
rng=random.Random(3)
imgs=[cv2.imread(f'img_{i:02d}.jpg') for i in range(9)]
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i','preview-9.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-shortest','/tmp/fastcut.mp4'],stdin=subprocess.PIPE)
f=0; t=0.0
while t<total:
    sc=max(i for i,s in enumerate(starts) if s<=t)
    shot=rng.uniform(1.4,2.4)
    img=cv2.resize(imgs[sc],(W,H))
    z0=rng.choice([1.0,1.15,1.35]); z1=z0+rng.uniform(0.08,0.2)*rng.choice([1,-1]) ; z1=max(1.0,z1)
    cx=rng.uniform(0.35,0.65); cy=rng.uniform(0.35,0.6)
    n=int(shot*fps)
    for k in range(n):
        if f>=int(total*fps): break
        p=k/max(1,n-1); e=p*p*(3-2*p)
        z=z0+(z1-z0)*e
        sx=3*math.sin(f*0.9)+2*math.sin(f*0.37); sy=3*math.cos(f*0.7)
        if k<4: punch=1+0.04*(4-k)/4
        else: punch=1
        s=z*punch
        M=np.float32([[s,0,W/2-s*W*cx+sx],[0,s,H/2-s*H*cy+sy]])
        fr=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
        if k<2: fr=cv2.addWeighted(fr,0.5,np.full_like(fr,255),0.5,0)
        proc.stdin.write(fr.tobytes()); f+=1
    t+=shot
proc.stdin.close(); proc.wait()
