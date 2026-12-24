import asyncio,edge_tts,json,sys
T="Someone raced twelve bees against twelve pigeons. This is the real page, from 1888. In Westphalia, Germany, they rolled the bees in flour, to mark them. Then they let everyone loose, about a league from home. You'd bet on the pigeons, right? The first bee got home a quarter of a minute before the first pigeon. And a New Zealand newspaper says the winner was a drone: the bee that never gathers honey. Page two eighty-seven. Look it up."
async def m():
    w=[]
    c=edge_tts.Communicate(T,"en-US-BrianMultilingualNeural",rate="+12%",pitch="+2Hz",boundary="WordBoundary")
    with open("v.mp3","wb") as f:
        async for k in c.stream():
            if k["type"]=="audio": f.write(k["data"])
            elif k["type"]=="WordBoundary": w.append([k["text"],round(k["offset"]/1e7,3),round((k["offset"]+k["duration"])/1e7,3)])
    tk=T.split(); print(len(tk),len(w))
    if len(tk)==len(w): w=[[a,b[1],b[2]] for a,b in zip(tk,w)]
    json.dump(w,open("w.json","w")); print(w)
asyncio.run(m())
