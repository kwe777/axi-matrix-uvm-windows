from pathlib import Path
import os,sys,subprocess as sp,msvcrt,hashlib,re,time
base=Path(os.environ.get('UVM_LOCAL',Path(__file__).resolve().parent.parent/'uvm-local'))
if not (base/'win-tools/ucrt64/bin/verilator_bin.exe').is_file() or not (base/'uvm/src/uvm_pkg.sv').is_file():
    sys.exit('Check UVM_LOCAL: missing Verilator or UVM source. See README.md.')
os.chdir(base)
lock=open('win-tools/native.lock','a+b')
try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
except OSError: sys.exit("Already compiling. Check the first window.")
root=Path('win-tools/ucrt64')
os.environ['PATH']=str((root/'bin').resolve())+os.pathsep+os.environ['PATH']
os.environ['VERILATOR_ROOT']=(root/'share/verilator').as_posix()
from concurrent.futures import ThreadPoolExecutor
def build():
    inc=root/'share/verilator/include'
    files=re.findall(r'^  (\w+) ',(out/'Vtop_classes.mk').read_text(),re.M)
    assert files and 'verilated' in files
    headers=hashlib.sha256()
    for path in sorted(out.glob('*.h')):headers.update(path.read_bytes())
    flags=['-std=gnu++20','-O0','-Wa,-mbig-obj','-I'+str(inc),'-I'+str(inc/'vltstd'),'-I'+str(out),'-DVM_TIMING=1','-DVL_TIME_CONTEXT','-DVM_COVERAGE=0','-DVM_TRACE=0','-DVM_SC=0','-Wno-attributes']
    pch=out/'Vtop__pch.h.gch'
    header_id=out/'pch.stamp'
    fingerprint=headers.hexdigest()+repr(flags)
    if not pch.exists() or not header_id.exists() or header_id.read_text()!=fingerprint:
        print('Preparing C++ headers...',flush=True)
        header_id.write_text('')
        sp.run(['g++',*flags,'-x','c++-header',str(out/'Vtop__pch.h'),'-o',str(pch)],check=True)
        header_id.write_text(fingerprint)
    def compile_one(pair):
        idx,name=pair
        cpp=(inc if name.startswith('verilated') else out)/(name+'.cpp')
        obj=out/(name+'.o')
        stamp=out/(name+'.sha')
        data=cpp.read_bytes()
        sig=hashlib.sha256(data+repr(flags).encode())
        if cpp.parent==out:sig.update(headers.digest())
        for p in re.findall(rb'#include "([^"]+\.cpp)"',data):sig.update((out/p.decode()).read_bytes())
        if obj.exists() and stamp.exists() and stamp.read_text()==sig.hexdigest():return obj
        print(f'[{idx}/{len(files)}] {name}',flush=True)
        stamp.write_text('')
        sp.run(['g++',*flags,'-c',str(cpp),'-o',str(obj)],check=True)
        stamp.write_text(sig.hexdigest())
        return obj
    print('[2/3] Building Windows executable. First build may take several minutes.')
    with ThreadPoolExecutor(2) as pool:objects=list(pool.map(compile_one,enumerate(files,1)))
    sp.run(['g++',*map(str,objects),'-o',str(out/'Vtop.exe'),'-latomic','-lws2_32','-lpsapi','-Wl,--stack,33554432'],check=True)
