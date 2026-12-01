"""Local An Phúc PPE application. Run python3 server.py --help."""
import argparse
import contextlib
from datetime import datetime, timedelta, timezone
import csv
import getpass
import hashlib
import hmac
import io
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from http.cookies import SimpleCookie
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get('PPE_DATABASE', ROOT / 'ppe.sqlite3'))
ROLES = ('viewer', 'operator', 'admin')
STATIC = {'/', '/index.html', '/style.css', '/app.js', '/backend.js', '/access.js', '/assets/site-camera.jpg'}
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, role TEXT, site TEXT, salt BLOB, digest BLOB);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, name TEXT, expires INTEGER);
CREATE TABLE IF NOT EXISTS events(site TEXT,id TEXT,payload TEXT,version INTEGER DEFAULT 0,PRIMARY KEY(site,id));
CREATE TABLE IF NOT EXISTS snapshots(site TEXT,id TEXT,photo BLOB,PRIMARY KEY(site,id));
CREATE TABLE IF NOT EXISTS reviews(site TEXT,id TEXT,actor TEXT,at TEXT,status TEXT,note TEXT);
CREATE TABLE IF NOT EXISTS failures(addr TEXT,at INTEGER);
"""

def digest(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)

def account(db, name, role, site, password):
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,48}', name) or not re.fullmatch(r'[A-Za-z0-9_-]{1,48}', site):
        raise ValueError('Use letters, numbers, underscores or hyphens for identifiers.')
    if len(password) < 12:
        raise ValueError('Use at least 12 characters for the password.')
    salt = secrets.token_bytes(16)
    db.execute('INSERT OR REPLACE INTO users VALUES(?,?,?,?,?)', (name,role,site,salt,digest(password,salt)))
    db.execute('DELETE FROM sessions WHERE name=?',(name,))

def reply(status, data, headers=()):
    return status, json.dumps(data).encode(), 'application/json', list(headers)

def dispatch(env, db):
    path, method = env['PATH_INFO'], env['REQUEST_METHOD']
    if method == 'GET' and path in STATIC:
        file = ROOT / ('index.html' if path=='/' else path[1:])
        return '200 OK',file.read_bytes(),mimetypes.guess_type(file)[0] or 'application/octet-stream',[]
    cookies = SimpleCookie()
    cookies.load(env.get('HTTP_COOKIE',''))
    token = hashlib.sha256((cookies['ppe'].value if 'ppe' in cookies else '').encode()).hexdigest()
    user = db.execute('SELECT name, role, site FROM users JOIN sessions USING(name) WHERE token=? AND expires>?',(token,time.time())).fetchone()
    body = {}
    if method == 'POST':
        if env.get('HTTP_X_PPE_REQUEST') != 'dashboard' or env.get('CONTENT_TYPE','').split(';')[0]!='application/json':
            return reply('403 Forbidden',{})
        size = int(env.get('CONTENT_LENGTH') or 0)
        if not 0 < size <= 65536:
            return reply('400 Bad Request',{})
        body = json.loads(env['wsgi.input'].read(size))
        if not isinstance(body,dict):
            return reply('400 Bad Request',{})
    if path == '/api/login' and method == 'POST':
        now, addr = int(time.time()), env['REMOTE_ADDR']
        db.execute('DELETE FROM failures WHERE at<?',(now-300,))
        if db.execute('SELECT count(*) FROM failures WHERE addr=?',(addr,)).fetchone()[0]>=12:
            return reply('429 Too Many Requests',{})
        row=db.execute('SELECT salt,digest FROM users WHERE name=?',(body.get('name'),)).fetchone()
        check=digest(str(body.get('password','')),row[0] if row else bytes(16))
        if not row or not hmac.compare_digest(check,row[1]):
            db.execute('INSERT INTO failures VALUES(?,?)',(addr,now))
            return reply('401 Unauthorized',{})
        raw=secrets.token_urlsafe(32)
        db.execute('DELETE FROM sessions WHERE expires<=? OR token=?',(now,token))
        db.execute('INSERT INTO sessions VALUES(?,?,?)',(hashlib.sha256(raw.encode()).hexdigest(),body['name'],now+28800))
        return reply('200 OK',{},[('Set-Cookie',f'ppe={raw}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800')])
    if not user:
        return reply('401 Unauthorized',{})
    name,role,site=user
    if path=='/api/session' and method=='GET':
        return reply('200 OK',dict(name=name,role=role,site=site))
    if path=='/api/logout' and method=='POST':
        db.execute('DELETE FROM sessions WHERE token=?',(token,))
        return reply('200 OK',{},[('Set-Cookie','ppe=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0')])
    if path=='/api/ppe/events' and method=='GET':
        rows=[dict(json.loads(p),version=v) for p,v in db.execute('SELECT payload,version FROM events WHERE site=?',(site,))]
        today=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
        return reply('200 OK',dict(as_of=today,events=rows))
    if path.startswith('/api/snapshot/') and method=='GET':
        ident=path.rsplit('/',1)[-1]
        row=db.execute('SELECT photo FROM snapshots WHERE site=? AND id=?',(site,ident)).fetchone()
        if not row:
            return reply('404 Not Found',{})
        return '200 OK',row[0],'image/jpeg',[]
    if path=='/api/accounts':
        if role!='admin':
            return reply('403 Forbidden',{})
        if method=='GET':
            return reply('200 OK',[dict(name=n,role=r) for n,r in db.execute('SELECT name,role FROM users WHERE site=? ORDER BY name',(site,))])
        if method=='POST':
            target=body.get('name')
            existing=db.execute('SELECT site FROM users WHERE name=?',(target,)).fetchone()
            if existing and (existing[0]!=site or target==name):
                return reply('403 Forbidden',{})
            if body.get('disable') is True:
                db.execute('DELETE FROM sessions WHERE name=?',(target,))
                db.execute('DELETE FROM users WHERE name=? AND site=?',(target,site))
            elif body.get('role') in ROLES:
                account(db,target,body['role'],site,body.get('password',''))
            else:
                return reply('400 Bad Request',{})
            return reply('200 OK',{})
    if path=='/api/export' and method=='POST':
        if role=='viewer':
            return reply('403 Forbidden',{})
        ids=body.get('ids')
        if not isinstance(ids,list):
            return reply('400 Bad Request',{})
        available={i:json.loads(p) for i,p in db.execute('SELECT id,payload FROM events WHERE site=?',(site,))}
        out=io.StringIO()
        writer=csv.writer(out)
        fields=['id','day','time','cam','kind','confidence','status','delivery','note','reviewer','reviewed_at']
        writer.writerow(fields)
        for i in ids:
            if i not in available:
                return reply('404 Not Found',{})
            values=[str(available[i].get(k,'')) for k in fields]
            writer.writerow(["'"+v if v.lstrip().startswith(('=','+','-','@')) or v.startswith(('\t','\r','\n')) else v for v in values])
        return '200 OK',out.getvalue().encode('utf-8-sig'),'text/csv',[]
    if path=='/api/review' and method=='POST':
        if role=='viewer':
            return reply('403 Forbidden',{})
        ident,status,note=map(body.get,('id','status','note'))
        if status not in ('pending','confirmed','dismissed') or not isinstance(note,str) or len(note)>500:
            return reply('400 Bad Request',{})
        row=db.execute('SELECT payload,version FROM events WHERE site=? AND id=?',(site,ident)).fetchone()
        if not row:
            return reply('404 Not Found',{})
        event=json.loads(row[0])
        stamp=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
        event.update(status=status,note=note,reviewer=name,reviewed_at=stamp)
        changed=db.execute('UPDATE events SET payload=?,version=version+1 WHERE site=? AND id=? AND version=?',(json.dumps(event),site,ident,body.get('version')))
        if not changed.rowcount:
            return reply('409 Conflict',{})
        db.execute('INSERT INTO reviews VALUES(?,?,?,?,?,?)',(site,ident,name,stamp,status,note))
        return reply('200 OK',dict(event,version=row[1]+1))
    return reply('404 Not Found',{})

def app(env,start):
    try:
        with contextlib.closing(sqlite3.connect(DB)) as db, db:
            status,body,mime,headers=dispatch(env,db)
    except (ValueError,TypeError,sqlite3.ProgrammingError):
        status,body,mime,headers=reply('400 Bad Request',{})
    start(status,[('Content-Type',mime),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),*headers])
    return [body]

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='cmd',required=True)
    add=sub.add_parser('account')
    add.add_argument('name'); add.add_argument('role',choices=ROLES); add.add_argument('site')
    imp=sub.add_parser('import-event')
    imp.add_argument('site'); imp.add_argument('json_file',type=Path); imp.add_argument('--snapshot',type=Path)
    sub.add_parser('seed-demo').add_argument('site')
    sub.add_parser('serve').add_argument('--port',type=int,default=8000)
    args=parser.parse_args()
    with contextlib.closing(sqlite3.connect(DB)) as db, db:
        db.executescript(SCHEMA)
        if args.cmd=='account':
            account(db,args.name,args.role,args.site,getpass.getpass('New password: '))
        elif args.cmd=='import-event':
            e=json.loads(args.json_file.read_text())
            if (not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',e['id']) or
                not re.fullmatch(r'CAM-(0[1-9]|1[0-6])',e['cam']) or
                e['kind'] not in ('no_helmet','no_vest') or not 0<=e['confidence']<=1 or
                e['delivery'] not in ('ack','buffered','retry')):
                raise ValueError('Invalid event fields')
            datetime.strptime(e['day']+' '+e['time'],'%Y-%m-%d %H:%M:%S')
            e={key:e[key] for key in ('id','cam','kind','confidence','delivery','day','time')}
            e.update(status='pending',note='',snapshot=bool(args.snapshot))
            db.execute('INSERT INTO events(site,id,payload) VALUES(?,?,?)',(args.site,e['id'],json.dumps(e)))
            if args.snapshot:
                photo=args.snapshot.read_bytes()
                if not photo.startswith(bytes.fromhex('ffd8ff')) or len(photo)>8*1024*1024:
                    raise ValueError('Expected JPEG up to 8 MiB')
                db.execute('INSERT INTO snapshots VALUES(?,?,?)',(args.site,e['id'],photo))
        elif args.cmd=='seed-demo':
            for event in json.loads((ROOT/'sample-events.json').read_text())['events']:
                event['day']=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
                db.execute('INSERT OR IGNORE INTO events(site,id,payload) VALUES(?,?,?)',(args.site,event['id'],json.dumps(event)))
    if args.cmd=='serve':
        print(f'Open http://127.0.0.1:{args.port}',flush=True)
        with make_server('127.0.0.1',args.port,app) as server:
            server.serve_forever()
