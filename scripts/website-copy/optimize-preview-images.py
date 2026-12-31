#!/usr/bin/env python3
"""Create responsive website previews from native captures; leave full JPEGs untouched."""
import argparse, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--raw',type=Path,required=True,help='Root of sanitized native PNG capture directories')
args=parser.parse_args()
for lang in ('en','zh','de','es','fr','it','ja','ko'):
    dest=ROOT/'screenshots'/lang
    for i in range(1,9):
        stem=f'{i:06d}'
        source=args.raw/lang/(stem+'.png')
        assert source.is_file(),source
        for width in (480,840,1200):
            subprocess.run(['cwebp','-quiet','-q','86','-alpha_q','100','-sharp_yuv','-m','5','-resize',str(width),'0',str(source),'-o',str(dest/f'{stem}-{width}.webp')],check=True)
    for kind in ('browsers','router'):
        for width in (640,1280,1600):
            subprocess.run(['cwebp','-quiet','-q','86','-sharp_yuv','-m','5','-resize',str(width),'0',str(dest/f'laptop-{kind}.jpg'),'-o',str(dest/f'laptop-{kind}-{width}.webp')],check=True)
