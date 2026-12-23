"""Largest unpacked picture (run-level data for the MDEC) of every movie, from the stream headers. See tools/moviesubs.py BLOB."""
import glob,struct,os,numpy as np
from collections import Counter
tot=0
for f in sorted(glob.glob('work/disc/STR/*.STR')):
    sz=os.path.getsize(f); 
    for S,o in ((2336,8),(2048,0),(2352,24)):
        if sz%S==0:
            a=np.fromfile(f,np.uint8).reshape(-1,S)[:,o:o+40]
            m=(a[:,0]==0x60)&(a[:,1]==1)&(a[:,2]==1)&(a[:,3]==0x80)
            if m.any(): break
    a=a[m]; u16=lambda k:a[:,k].astype(int)|a[:,k+1].astype(int)<<8
    ch=u16(4); first=ch==0
    codes=u16(32)[first]; mag=u16(34)[first]; w=u16(16)[first]; h=u16(18)[first]; hd=u16(20)[first]
    print('%-14s frames %5d size %s magic %s max words %6d = 0x%X bytes  hdr==data %s'%(os.path.basename(f),first.sum(),Counter(zip(w,h)).most_common(2),[hex(x) for x in set(mag)],codes.max(),4*(codes.max()+1),(hd==codes).all()))
