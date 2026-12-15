#!/usr/bin/env python3
"""Generate static catalog and game pages from reviewed Publisher main only."""
import argparse, html, json, shutil
from pathlib import Path
from validate_catalog import validate
def esc(s): return html.escape(str(s),quote=True)
def generate(root, output):
    output.mkdir(parents=True,exist_ok=True)
    games=[]
    for p in sorted((root/'games').glob('*/*/game.json')):
        g=validate(p,root)
        dest=output/g['developer']['slug']/g['slug']
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copytree(p.parent/'assets',dest/'assets',dirs_exist_ok=True)
        links=''.join(f'<li><a rel="noopener noreferrer" href="{esc(v)}">{esc(k)}</a></li>' for k,v in g['links'].items() if v)
        imgs=''.join(f'<img loading="lazy" src="{esc(x)}" alt="Game screenshot">' for x in g['media']['screenshots'])
        body=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(g['title'])} — Labor City</title><style>body{{background:#121814;color:#f1f5eb;font:18px/1.6 system-ui;max-width:900px;margin:auto;padding:24px}}a{{color:#c3f784}}img{{max-width:100%;height:auto;border-radius:8px;margin:12px 0}}p{{white-space:pre-wrap}}</style></head><body><nav><a href="/independents/">The Independents</a></nav><h1>{esc(g['title'])}</h1><p>By {esc(g['developer']['name'])}</p><img src="{esc(g['media']['cover'])}" alt="Game cover"><h2>{esc(g['tagline'])}</h2><p>{esc(g['description'])}</p><p>{esc(', '.join(g['platforms']))} · {esc(g['pricing']['model'])} · {esc(g['releaseStatus'])}</p><h2>Official links</h2><ul>{links}</ul><h2>Screenshots</h2>{imgs}<footer>Independent creator listing · Labor City</footer></body></html>"""
        (dest/'index.html').write_text(body,encoding='utf-8')
        games.append(g)
    (output/'catalog.json').write_text(json.dumps({'schemaVersion':'1.0.0','games':games},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Generated {len(games)} approved game pages')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--output',required=True);a=p.parse_args();generate(Path(a.root).resolve(),Path(a.output).resolve())
