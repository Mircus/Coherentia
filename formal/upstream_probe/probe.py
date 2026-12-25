"""Run a non-mutating compatibility probe against an explicitly checked-out upstream.
The upstream owns the Lean version. No floating dependency is added to Coherentia.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('checkout',type=Path)
    args=ap.parse_args();root=args.checkout.resolve()
    if not (root/'lean-toolchain').is_file(): ap.error('Not a Lean checkout')
    rev=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    print('upstream revision:',rev,flush=True)
    print('toolchain:',(root/'lean-toolchain').read_text().strip(),flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Probe.lean'
        path.write_text('import ComputationalPaths.Path.Basic.Core\nimport ComputationalPaths.Path.Rewrite.Step\n#check ComputationalPaths.Path\n',encoding='utf-8')
        subprocess.run(['lake','build','ComputationalPaths.Path.Basic.Core','ComputationalPaths.Path.Rewrite.Step'],cwd=root,check=True)
        subprocess.run(['lake','env','lean',str(path)],cwd=root,check=True)
    print('Import/API probe passed; no semantic bridge certified.')

if __name__=='__main__': main()
