import urllib.request as u, hashlib, tarfile, shutil, pathlib
base='https://static.rust-lang.org/dist/2025-02-20/rustc-1.85.0-x86_64-pc-windows-msvc.tar.xz'
sha=u.urlopen(base+'.sha256',timeout=12).read().decode().split()[0];print(sha,flush=True)
with u.urlopen(base,timeout=35) as r,open('rustc.tar.xz','wb') as out:shutil.copyfileobj(r,out)
assert hashlib.sha256(open('rustc.tar.xz','rb').read()).hexdigest()==sha
with tarfile.open('rustc.tar.xz','r|xz') as t:
 for m in t:
  if m.isfile() and (m.name.endswith('rust-lld.exe') or (m.name.lower().endswith('.dll') and '/bin/LLVM' in m.name)):
   print(m.name,flush=True);pathlib.Path(m.name.split('/')[-1]).write_bytes(t.extractfile(m).read())
