"""Python replay: verify exported repair certificate against a separately supplied model/context/source.

Digests provide model binding and replay, not authenticity of those inputs.
"""
import argparse
import json
from pathlib import Path
from .model import Model, Context
from .repair import RepairCertificate
from .status import Status


def verify_files(inputs,certificate):
    data=json.loads(Path(inputs).read_text(encoding='utf-8'))
    model=Model.from_record(data['model']);ctx=Context.from_record(data['context'])
    proof=RepairCertificate.from_json(Path(certificate).read_text(encoding='utf-8'))
    return proof.verify(model,ctx,expected_source=data['source'])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('inputs');p.add_argument('certificate');a=p.parse_args()
    try: result=verify_files(a.inputs,a.certificate)
    except (ValueError,KeyError,TypeError,OSError,AttributeError,IndexError): result=Status.INVALID
    print(result.value)
    return 0 if result==Status.VALID else 1


if __name__=='__main__': raise SystemExit(main())
