import asyncio, json, base64, sys, websockets
URL='ws://127.0.0.1:45699/debugger'
async def call(ws, ev, **kw):
    kw['event']=ev; kw['ticket']=ev; await ws.send(json.dumps(kw))
    while True:
        r=json.loads(await ws.recv())
        if r.get('ticket')==ev or r.get('event')=='error': return r
async def main():
    async with websockets.connect(URL, max_size=None) as ws:
        print(json.dumps(await call(ws,'game.status'))[:300])
        mods=await call(ws,'hle.module.list'); 
        for m in mods.get('modules',[]): print(m)
        if sys.argv[1:]==['dump']:
            out=open(sys.argv[0].replace('tools/ppsspp_dbg.py','ram_08800000.bin'),'wb') if False else open('H:/work/antiphona_tl/ram_08800000.bin','wb')
            a=0x08800000
            while a<0x0A000000:
                r=await call(ws,'memory.read',address=a,size=0x100000,replacements=False)
                out.write(base64.b64decode(r['base64'])); a+=0x100000
            print('dumped')
asyncio.run(main())
