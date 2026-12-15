import asyncio, json, websockets, sys, functools
print=functools.partial(print,flush=True)
URL='ws://127.0.0.1:45699/debugger'
class D:
    def __init__(s,ws): s.ws=ws; s.n=0; s.q=[]
    async def call(s,ev,**kw):
        s.n+=1; t=f"t{s.n}"; kw.update(event=ev,ticket=t); await s.ws.send(json.dumps(kw))
        while True:
            r=json.loads(await asyncio.wait_for(s.ws.recv(),15))
            if r.get('ticket')==t: return r
            if r.get('event')=='error': return r
            s.q.append(r)
    async def wait(s,ev,timeout):
        while True:
            for i,r in enumerate(s.q):
                if r.get('event')==ev: return s.q.pop(i)
            s.q.append(json.loads(await asyncio.wait_for(s.ws.recv(),timeout)))
async def main():
    A=int(sys.argv[1],16)
    async with websockets.connect(URL,max_size=None) as ws:
        d=D(ws)
        print(await d.call('memory.breakpoint.add',address=A,size=4,read=False,write=True,enabled=True,log=False))
        await d.call('input.buttons.press',button='circle',duration=4)
        for k in range(4):
            try: await d.wait('cpu.stepping',20)
            except asyncio.TimeoutError: print('timeout'); break
            r=await d.call('cpu.getAllRegs'); g=r['categories'][0]; R=dict(zip(g['registerNames'],g['uintValues']))
            print('HIT', {k:hex(v) for k,v in R.items() if k in ('pc','ra','a0','a1','a2','a3','v0','v1','s0','s1','s2','s3','s4','s5','s6','s7','t0','t1','t2','t3','sp')})
            await d.call('cpu.resume')
        await d.call('memory.breakpoint.remove',address=A,size=4)
        await d.call('cpu.resume')
asyncio.run(main())
