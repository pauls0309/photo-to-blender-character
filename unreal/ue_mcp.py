"""Small client for the Unreal MCP server.  ue_mcp.py list | ue_mcp.py call <tool> <args.json>"""
import json,sys,urllib.request
URL='http://127.0.0.1:8000/mcp'; sid=None
def post(m,timeout=110):
    global sid
    h={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
    if sid: h['Mcp-Session-Id']=sid
    r=urllib.request.urlopen(urllib.request.Request(URL,json.dumps(m).encode(),h),timeout=timeout); sid=r.headers.get('Mcp-Session-Id') or sid
    if 'id' not in m: return None
    if 'event-stream' not in (r.headers.get('Content-Type') or ''): return json.loads(r.read())
    for l in r:
        l=l.decode('utf-8').strip()
        if l.startswith('data:') and l[5:].strip():
            d=json.loads(l[5:])
            if d.get('id')==m['id']: return d
i=post(dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-06-18',capabilities={},clientInfo=dict(name='local-client',version='1'))))
post(dict(jsonrpc='2.0',method='notifications/initialized'))
if sys.argv[1]=='list':
    print(json.dumps(i)[:3500])
    for t in post(dict(jsonrpc='2.0',id=2,method='tools/list',params={}))['result']['tools']: print('TOOL',t['name'],'|',t.get('description','')[:400].replace('\n',' '),'|',json.dumps(t.get('inputSchema'))[:500])
else: print(json.dumps(post(dict(jsonrpc='2.0',id=2,method='tools/call',params=dict(name=sys.argv[2],arguments=json.load(open(sys.argv[3],encoding='utf-8'))))),ensure_ascii=False)[:60000])
