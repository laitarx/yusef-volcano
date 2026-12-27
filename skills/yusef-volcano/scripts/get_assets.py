#!/usr/bin/env python3
"""Fetch the scanned rock, ground, metal and sky for a world. All Poly Haven, CC0.  usage: get_assets.py canyon ./assets"""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
PACK={'canyon':dict(models=['namaqualand_cliff_01','namaqualand_cliff_02','namaqualand_boulder_02','namaqualand_boulder_04','rock_face_02'],
 textures=dict(rocky_trail='2k',dirt_floor='2k',green_metal_rust='2k',rusty_metal_04='2k'),sky='kloppenheim_06_puresky'),
'volcano':dict(models=['namaqualand_cliff_01','namaqualand_cliff_02','namaqualand_boulder_02','namaqualand_boulder_04','rock_face_02'],
 textures=dict(rocky_trail='2k',mud_cracked_dry_03='2k',green_metal_rust='2k',rusty_metal_04='2k'),sky='kloppenheim_06_puresky')}
def api(p):return json.loads(subprocess.check_output(['curl','-sf','https://api.polyhaven.com/files/'+p]))
def get(j):
    u,f=j
    if not u.startswith('https://dl.polyhaven.org/') or '..' in f or f.startswith('/'):raise SystemExit('unexpected file '+u)
    if os.path.exists(f):return 0
    os.makedirs(os.path.dirname(f),exist_ok=True);return subprocess.run(['curl','-sf','--retry','2','-o',f,u]).returncode
def main(world,out):
    p=PACK[world];J=[]
    for m in p['models']:
        g=api(m)['gltf']['2k']['gltf'];J.append((g['url'],f'{out}/{m}/{m}.gltf'));J+=[(v['url'],f'{out}/{m}/{k}') for k,v in g['include'].items()]
    for t,r in p['textures'].items():
        d=api(t)
        for key,s in(('Diffuse','d'),('nor_gl','n'),('arm','arm')):
            if key in d:J.append((d[key][r]['jpg']['url'],f'{out}/tex/{t}_{s}.jpg'))
    J.append((api(p['sky'])['hdri']['4k']['hdr']['url'],f'{out}/sky.hdr'))
    with ThreadPoolExecutor(8) as e:bad=sum(map(bool,e.map(get,J)))
    print(len(J),'files,',bad,'failed')
if __name__=='__main__':main(*sys.argv[1:3])
