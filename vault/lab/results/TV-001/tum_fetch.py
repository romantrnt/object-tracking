"""Fetch the two calibration sequences and author models only. TUM VI, CC BY 4.0.
Schubert et al., IROS 2018. https://cvg.cit.tum.de/data/datasets/visual-inertial-dataset
No third-party media is distributed by this script. It verifies downloads on the reader's machine.
"""
from pathlib import Path
from urllib.request import urlopen
import shutil,hashlib,sys,time
ROOT=Path(__file__).resolve().parents[2]
RAW=ROOT/'library/datasets/TUM-VI'
BASE='https://cvg.cit.tum.de/'
ATTRIBUTION='D. Schubert, T. Goll, N. Demmel, V. Usenko, J. Stueckler, D. Cremers. The TUM VI Benchmark for Evaluating Visual-Inertial Odometry. IROS, 2018. CC BY 4.0. https://creativecommons.org/licenses/by/4.0/'
files={
 'april_6x6_80x80cm.zip':('215dd418317efb11908d60ee79dd42d27da5063d94c4ae869d9ecd5875821a53',200000),
 'pinhole-equi-512.zip':('75a86682894465e1bdf17d922517c559cba5b516599bca5387146a4bf6a97135',6000000),
 'dataset-calib-cam3_512_16.tar':('20c93609a7d38ee14b4a330a033f6ac3',250000000),
 'dataset-calib-imu4_512_16.tar':('d07a7430fccb2f5052757d87a8c71034',530000000)}
def check(file,key):
    known=files[key][0]
    kind='md5' if len(known)==32 else 'sha256'
    with file.open('rb') as f:
        if hashlib.file_digest(f,kind).hexdigest()!=known:raise ValueError('content mismatch for '+key)
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def download(key):
    path=RAW/key
    base=BASE+('tumvi/exported/euroc/512_16/' if key.endswith('.tar') else '_media/data/datasets/visual-inertial-dataset/')
    if not path.exists():
        tmp=RAW/(key+'.part')
        if shutil.disk_usage(RAW).free<files[key][1]+2_000_000_000:raise OSError('Insufficient free space for '+key)
        print('Reading',base+key,flush=True)
        with urlopen(base+key,timeout=90) as response,tmp.open('xb') as f:
            if not response.url.startswith('https://') or response.status!=200:raise ValueError('Unexpected response')
            for block in iter(lambda:response.read(1024*1024),b''):
                if f.tell()+len(block)>files[key][1]:raise ValueError('larger than expected')
                f.write(block)
        check(tmp,key)
        tmp.rename(path)
    print(key,path.stat().st_size,check(path,key),flush=True)
if __name__=='__main__':
    RAW.mkdir(exist_ok=True,parents=True)
    print(ATTRIBUTION)
    for k in files:download(k)
