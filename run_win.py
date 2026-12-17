from pathlib import Path
import sys, subprocess as sp, re
here = Path(__file__).resolve().parent
import os
source=Path(os.environ.get('AXI_PROJECT',here/'axi_full_2m3s_uvm_code')).resolve()
if not (source/'filelist.f').is_file():
    sys.exit('Set AXI_PROJECT to the extracted course directory containing filelist.f.')
import native
project=Path(os.path.relpath(source,Path.cwd()))
native.out=project/'build_win'
native.out.mkdir(exist_ok=True)
args=['verilator_bin.exe','--cc','--main','--exe','--timing','--assert','--top-module','tb_top','--prefix','Vtop','--output-groups','16','--Mdir',str(native.out),'-Wno-fatal','-Wno-TIMESCALEMOD','-Wno-WIDTHTRUNC','-Wno-WIDTHEXPAND','-DUVM_NO_DPI','+incdir+uvm/src','uvm/src/uvm_pkg.sv','-F',(project/'filelist.f').as_posix()]
import hashlib, argparse
tests=re.findall(r'^\s*(axi_\w+_test)\s*$',(project/'run_all.do').read_text(encoding='utf8'),re.M)
assert len(tests)==15
parser=argparse.ArgumentParser()
parser.add_argument('test',nargs='?',choices=tests+['all'],default='all')
parser.add_argument('--seed',type=int,default=12345)
parser.add_argument('--rebuild',action='store_true')
opt=parser.parse_args()
if not 1<=opt.seed<=2147483647: parser.error('Invalid seed')
exe=native.out/'Vtop.exe'
stamp=native.out/'windows.sha'
digest=hashlib.sha256(repr(args).encode())
for path in [project/'filelist.f',here/'native.py',native.root/'bin/verilator_bin.exe']+sorted(p for d in [project/'rtl',project/'tb',Path('uvm/src')] for p in d.rglob('*') if p.is_file()):
    digest.update(str(path).encode())
    digest.update(path.read_bytes())
key=digest.hexdigest()
if opt.rebuild or not exe.exists() or not stamp.exists() or stamp.read_text()!=key:
    sp.run(args,check=True)
    native.build()
    stamp.write_text(key)
logs=project/'logs'/'windows'
logs.mkdir(parents=True,exist_ok=True)
selected=tests if opt.test=='all' else [opt.test]
lines=[]
failed=0
print('Seed',opt.seed,'| Logs:',logs.resolve())
for test in selected:
    log=logs/(test+'_seed_'+str(opt.seed)+'.log')
    try:
        with log.open('wb') as f:
            p=sp.run([str(exe),'+UVM_TESTNAME='+test,'+verilator+seed+'+str(opt.seed)],stdout=f,stderr=sp.STDOUT,timeout=60)
        s=log.read_text(errors='replace')
        m=re.search(r'Scoreboard summary: pass=(\d+) fail=(\d+) writes=(\d+) reads=(\d+)',s)
        ok=(p.returncode==0 and 'Running test '+test+'...' in s and m and int(m[1])>0 and int(m[2])==0 and all(re.search(k+r'\s*:\s*0\b',s) for k in ('UVM_ERROR','UVM_FATAL')))
        if test==tests[0]: ok=ok and m.groups()[2:4]==('1','1')
        detail=m[0] if m else 'Missing scoreboard summary'
    except sp.TimeoutExpired:
        ok=False
        detail='Timeout after 60 seconds'
    failed+=int(not ok)
    lines.append(('PASS ' if ok else 'FAIL ')+test+'  '+detail)
    print(lines[-1],flush=True)
lines.append(f'{len(selected)-failed}/{len(selected)} tests passed')
print(lines[-1])
(logs/f'{opt.test}_seed_{opt.seed}_summary.txt').write_text('\n'.join(lines)+'\n')
sys.exit(int(failed>0))
