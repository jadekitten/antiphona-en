"""Tiny PPSSPP websocket controller. usage: ctl.py cmd [args]
  shot FILE | press BTN [n] | regs | read ADDR SIZE OUT | clearbp | status | pause | resume"""
import asyncio, json, base64, sys, websockets; sys.stdout.reconfigure(encoding="utf-8")
URL='ws://127.0.0.1:'+__import__('os').environ.get('PPORT','45699')+'/debugger'
async def call(ws,ev,**kw):
    kw.update(event=ev,ticket='x'); await ws.send(json.dumps(kw))
    while True:
        r=json.loads(await asyncio.wait_for(ws.recv(),10)); print('<',str(r)[:150]) if '-v' in sys.argv else None
        if r.get('ticket')=='x' or r.get('event') in ('error',ev): return r
async def main(a):
    async with websockets.connect(URL,max_size=None) as ws:
        c=a[0]
        if c=='shot':
            await call(ws,'cpu.stepping'); await asyncio.sleep(0.3)
            r=await call(ws,'gpu.buffer.screenshot',type='base64')
            await call(ws,'cpu.resume')
            if 'base64' in r:
                open(a[1],'wb').write(base64.b64decode(r['base64'])); print('ok',r.get('width'),r.get('height'))
            else: print({k:v for k,v in r.items() if k!='uri'} if 'uri' not in r else 'uri'); 
            if 'uri' in r: open(a[1],'wb').write(base64.b64decode(r['uri'].split(',',1)[1])); print('ok')
        elif c=='press':
            for i in range(int(a[2]) if len(a)>2 else 1):
                d=int(__import__('os').environ.get('DUR','4'))   # PPSSPP 2.0 may not answer a press: send and don't wait
                await ws.send(json.dumps(dict(event='input.buttons.press',button=a[1],duration=d))); await asyncio.sleep(d/60+0.3)
            print('pressed')
        elif c=='read':
            r=await call(ws,'memory.read',address=int(a[1],16),size=int(a[2],16),replacements=False)
            open(a[3],'wb').write(base64.b64decode(r['base64'])); print('ok')
        elif c=='clearbp':
            for bp in (await call(ws,'cpu.breakpoint.list')).get('breakpoints',[]):
                await call(ws,'cpu.breakpoint.remove',address=bp['address'])
            for mc in (await call(ws,'memory.breakpoint.list')).get('breakpoints',[]):
                await call(ws,'memory.breakpoint.remove',address=mc['address'],size=mc['size'])
            print(await call(ws,'cpu.resume'))
        else: print(await call(ws,{'status':'game.status','pause':'cpu.stepping','resume':'cpu.resume','regs':'cpu.getAllRegs'}[c]))
asyncio.run(main(sys.argv[1:]))
