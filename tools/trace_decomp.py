import functools
print=functools.partial(print,flush=True)
import asyncio, json, websockets
URL='ws://127.0.0.1:45699/debugger'
class D:
    def __init__(s,ws): s.ws=ws; s.n=0; s.q=[]
    async def call(s,ev,**kw):
        s.n+=1; t=f"t{s.n}"; kw.update(event=ev,ticket=t); await s.ws.send(json.dumps(kw))
        while True:
            r=json.loads(await s.ws.recv())
            if r.get('ticket')==t: return r
            if r.get('event')=='error': print('ERR',r); return r
            s.q.append(r)
    async def wait(s,ev,timeout=30):
        while True:
            for i,r in enumerate(s.q):
                if r.get('event')==ev: return s.q.pop(i)
            s.q.append(json.loads(await asyncio.wait_for(s.ws.recv(),timeout)))
async def regs(d):
    r=await d.call('cpu.getAllRegs'); g=r['categories'][0]
    return dict(zip(g['registerNames'],g['uintValues']))
async def main():
    import subprocess,time
    for i in range(200):
        try:
            ws=await websockets.connect(URL,max_size=None); r=await D(ws).call('game.status')
            if r.get('game'): break
            await ws.close()
        except Exception: await asyncio.sleep(0.1)
    print('connected after',i)
    if True:
        d=D(ws)
        print(await d.call('cpu.breakpoint.add',address=0x884440c,enabled=True))
        hits=0
        while hits<6:
            for k in range(40):
                try:
                    await d.wait('cpu.stepping',3); break
                except asyncio.TimeoutError:
                    print('press',k)
                    await d.call('input.buttons.press',button=['cross','circle','start'][k%3],duration=6)
            R=await regs(d)
            a0=R['a0']; hdr=await d.call('memory.read',address=a0,size=16)
            print('isOOCH a0=%08x ra=%08x hdr=%s'%(a0,R['ra'],hdr.get('base64')))
            hits+=1
            import base64
            h=base64.b64decode(hdr['base64'])
            if h[:4]==b'OOCH':
                await d.call('cpu.breakpoint.remove',address=0x884440c)
                print(await d.call('memory.breakpoint.add',address=a0+0x800,size=4,read=True,write=False,enabled=True))
                await d.call('cpu.resume')
                for k in range(3):
                    await d.wait('cpu.stepping',60); R=await regs(d)
                    print('READ pc=%08x ra=%08x'%(R['pc'],R['ra']), {k:hex(R[k]) for k in ('a0','a1','a2','a3','sp')})
                    await d.call('cpu.resume')
                await d.call('memory.breakpoint.remove',address=a0+0x800,size=4)
                break
            await d.call('cpu.resume')
        await d.call('cpu.resume')
asyncio.run(main())
