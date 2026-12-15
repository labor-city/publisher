#!/usr/bin/env python3
"""Validate data only. No contributor code execution or network access."""
import argparse, ipaddress, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
ASSET = re.compile(r'^assets/[a-z0-9-]+\.(webp|png|jpg|jpeg)$')
LIMIT = 5 * 1024 * 1024
LINKS = ['website','play','appStore','googlePlay','steam','itchio','trailer']
def require(ok, message):
    if not ok: raise ValueError(message)
def obj(v, keys):
    require(type(v) is dict and set(v)==set(keys), 'invalid object fields')
def string(v,n): require(type(v) is str and 0<len(v)<=n and bool(v.strip()), 'invalid text')
def slug(v): string(v,64); require(SLUG.fullmatch(v), 'invalid slug')
def arr(v,n,check):
    require(type(v) is list and 0<len(v)<=n and all(type(x) is str for x in v) and len(set(v))==len(v), 'invalid array')
    for x in v: check(x)
def choice(v,choices): require(type(v) is str and v in choices,'invalid choice')
def url(v):
    if v is None: return
    string(v,2048)
    u=urlsplit(v)
    require(not any(c.isspace() or ord(c)<32 for c in v) and u.scheme=='https' and u.hostname and not u.username and not u.password and u.port in (None,443) and '\\' not in v, 'invalid HTTPS URL')
    try:
        ipaddress.ip_address(u.hostname)
    except ValueError: pass
    else: raise ValueError('IP literals forbidden')
    require(u.hostname not in ('localhost','example.com','example.org','example.net') and '.' in u.hostname and not u.hostname.endswith(('.local','.internal','.localhost')), 'non-public or placeholder URL')
def media(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=LIMIT,'missing or oversized media')
    with path.open('rb') as f: h=f.read(16)
    ext=path.suffix
    require((ext=='.png' and h.startswith(b'\x89PNG\r\n\x1a\n')) or (ext in ('.jpg','.jpeg') and h.startswith(b'\xff\xd8\xff')) or (ext=='.webp' and h[:4]==b'RIFF' and h[8:12]==b'WEBP'),'image signature mismatch')
def validate(path, root):
    require(not path.is_symlink() and path.stat().st_size<=32768,'invalid manifest file')
    d=json.loads(path.read_text(encoding='utf-8'))
    obj(d,['schemaVersion','slug','title','tagline','description','developer','genres','engine','releaseStatus','platforms','languages','pricing','links','media','rightsConfirmed'])
    require(d['schemaVersion']=='1.0.0' and d['rightsConfirmed'] is True,'schema version or rights confirmation missing')
    slug(d['slug']); string(d['title'],100); string(d['tagline'],160); string(d['description'],2500); string(d['engine'],80)
    dev=d['developer']; obj(dev,['name','slug','website','github']); slug(dev['slug']); string(dev['name'],100); url(dev['website']); url(dev['github'])
    require(path.relative_to(root).as_posix()==f"games/{dev['slug']}/{d['slug']}/game.json",'manifest path mismatch')
    arr(d['genres'],6,lambda x:string(x,40))
    choice(d['releaseStatus'],['released','early-access'])
    arr(d['platforms'],7,lambda x:choice(x,['ios','android','web','windows','macos','linux','console']))
    arr(d['languages'],30,lambda x:require(re.fullmatch(r'[a-z]{2,3}(-[A-Za-z0-9]{2,8})*',x),'invalid language'))
    p=d['pricing'];obj(p,['model','containsAds','inAppPurchases']);choice(p['model'],['free','free-to-play','premium','pay-what-you-want']);require(type(p['containsAds']) is bool and type(p['inAppPurchases']) is bool,'invalid pricing flags')
    obj(d['links'],LINKS)
    for v in d['links'].values():url(v)
    require(any(d['links'][k] for k in ['play','appStore','googlePlay','steam','itchio']),'official playable or store link required')
    m=d['media'];obj(m,['cover','icon','screenshots']);arr(m['screenshots'],6,lambda x:require(ASSET.fullmatch(x),'invalid image path'))
    assets=[m['cover'],m['icon'],*m['screenshots']]
    for a in assets:
        require(type(a) is str and ASSET.fullmatch(a),'invalid image path')
        media(path.parent/a)
    require(len(set(assets))==len(assets),'duplicate image path')
    actual={x.relative_to(path.parent).as_posix() for x in path.parent.rglob('*') if x.is_file() or x.is_symlink()}
    require(actual==set(assets)|{'game.json'},'unexpected or missing game files')
    return d
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');p.add_argument('--base');p.add_argument('--head');a=p.parse_args();root=Path(a.root).resolve()
    if a.base and a.head:
        require(re.fullmatch(r'[0-9a-f]{40}',a.base) and re.fullmatch(r'[0-9a-f]{40}',a.head),'invalid revision')
        raw=subprocess.check_output(['git','-C',str(root),'diff','--no-renames','--name-only','-z',a.base,a.head,'--']).decode()
        paths=[x for x in raw.split('\0') if x]
        require(bool(paths),'empty submission')
        game_dirs=set()
        for path in paths:
            parts=path.split('/')
            require(len(parts)>=4 and parts[0]=='games' and SLUG.fullmatch(parts[1]) and SLUG.fullmatch(parts[2]), 'submission may modify only one game directory')
            require(parts[3:]==['game.json'] or (len(parts)==5 and ASSET.fullmatch('/'.join(parts[3:]))),'unexpected submission path')
            game_dirs.add(tuple(parts[1:3]))
        require(len(game_dirs)==1,'one game per submission')
    games=root/'games'
    if games.exists():
        for x in games.rglob('*'):
            require(not x.is_symlink(),'symlinks forbidden')
        manifests=list(games.glob('*/*/game.json'))
        expected=set()
        for m in manifests:
            validate(m,root)
            expected.update(x for x in m.parent.rglob('*') if x.is_file())
        actual={x for x in games.rglob('*') if x.is_file() and x!=games/'.gitkeep'}
        require(actual==expected,'orphan or unexpected catalog files')
    else: manifests=[]
    if a.base and a.head:
        for dev,game in game_dirs: require((games/dev/game/'game.json').is_file(),'deletion requires maintainer process')
    print(f'Validated {len(manifests)} game manifest(s). Editorial and link review still required.')
if __name__=='__main__':
    try: main()
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as e:
        print(f'Validation failed: {e}',file=sys.stderr);sys.exit(1)
