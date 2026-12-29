"""LAB-SCAN-001. Python 3, Linux. Writes only to a new temporary directory."""
import json, os, tempfile, time
from pathlib import Path

def signature(path):
    s=path.stat()
    return (s.st_mtime_ns,s.st_size,s.st_dev,s.st_ino,s.st_ctime_ns)

def probe():
    results=[]
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        for mode in ('rewrite','replace','normal','unchanged'):
            path=folder/mode
            path.write_bytes(b'FAIL')
            before=signature(path)
            time.sleep(.025)
            if mode in ('rewrite','replace'):
                target=path if mode=='rewrite' else folder/'temporary'
                target.write_bytes(b'PASS')
                os.utime(target,ns=(target.stat().st_atime_ns,before[0]))
                if mode=='replace':os.replace(target,path)
            elif mode=='normal':path.write_bytes(b'UPDATED')
            after=signature(path)
            results.append(dict(mode=mode,content_changed=path.read_bytes()!=b'FAIL',
                mtime_changed=before[0]!=after[0],size_changed=before[1]!=after[1],
                inode_changed=before[3]!=after[3],ctime_changed=before[4]!=after[4],
                original_detected=before[:2]!=after[:2],expanded_detected=before!=after))
    return results

if __name__=='__main__':print(json.dumps(probe(),indent=2))
