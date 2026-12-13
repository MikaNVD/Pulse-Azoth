"""Azoth transient RGB protocol. ACK-aware, never writes flash/save commands."""
import time,os,json
from pathlib import Path
import hid
class HeroDevices:
    k=None
    def keyboard(self):
        path=next((x['path'] for x in hid.enumerate(0xb05,0x1a85) if x['usage_page']==0xff00 and x['interface_number']==1),None)
        if not path:raise RuntimeError('No Azoth receiver')
        self.k=hid.device()
        self.k.open_path(path)
    def stop(self):
        if self.k:self.k.close()
        self.k=None
def rgb(s):return tuple(bytes.fromhex(s.lstrip('#')))
class DeviceUnavailable(Exception):pass
class Rejected(Exception):pass
class AzothDriver:
    def __init__(self):self.dev=HeroDevices();self.mode=None;self.connected=False;self.last=None;self.saved=None
    def exchange(self,body,timeout=.12):
        k=self.dev.k
        if not k:raise DeviceUnavailable("No keyboard handle")
        for _ in range(32):
            if not k.read(65):break
        packet=bytes([0,*body]).ljust(65,b"\0")
        if k.write(packet)!=65:raise DeviceUnavailable("Short USB write")
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            r=k.read(65)
            if r:
                if r[0]==0:r=r[1:]
                if r[:2]==[255,170]:raise Rejected("Receiver rejected command (FF AA)")
                if list(r[:2])==list(body[:2]) or (body[:2]==[192,129] and list(r[:3])==[192,130,body[2]]):return r
            time.sleep(.001)
        raise DeviceUnavailable("No matching response from keyboard")
    def connect(self,ids,prefer_perkey=True):
        self.dev.keyboard();self.dev.k.set_nonblocking(1)
        try:self.exchange([0x12,0x01],.35)
        except (Rejected,DeviceUnavailable) as e:
            self.close(False);raise DeviceUnavailable("Keyboard asleep/offline or not responding: "+str(e))
        self.connected=True
        try:
            q=Path(os.environ["APPDATA"])/"GHelper/config.json"
            c=json.loads(q.read_text(encoding="utf-8-sig"))
            prefix="kb_AzothWireless_p"+str(c.get("keyboard_profile_AzothWireless",0))+"_"
            self.saved={k[len(prefix):]:v for k,v in c.items() if k.startswith(prefix)}
        except Exception:self.saved=None
        self.mode="native"
        if prefer_perkey:
            try:self.direct([(i,(20,20,20)) for i in ids[:14]]);self.mode="perkey"
            except (Rejected,DeviceUnavailable):self.mode="native"
        return self.mode
    def direct(self,entries):
        p=[0xc0,0x81,len(entries),0]
        for k,c in entries:p.extend([k,*c])
        self.exchange(p,.08)
    def static(self,c,brightness=100):
        self.exchange([0x51,0x2c,0,0,30,brightness,0,0,2,*c,0,0,0],.15)
    def native(self,profile,state,brightness):
        a,b,style=profile;a,b=rgb(a),rgb(b)
        key=(tuple(a),tuple(b),style,state,brightness)
        if key==self.last:return False
        if state in ("Damage","Critical"):a,b=(255,5,10),(12,0,0)
        elif state=="Healing":a,b=(10,255,90),a
        elif state=="Reload":a,b=b,a
        # Native gradients move smoothly in firmware rather than resetting every frame.
        try:
            if state in ("Critical","Damage") or style=="pulse":
                self.exchange([0x51,0x2c,1,0,15,brightness,16,255,255,*a,*b,0,0,0])
            else:
                speed=85 if state=="Normal" else 35
                direction={"Ability 1":0,"Ability 2":8,"Primary":2,"Secondary":6,"Ultimate cast":8}.get(state,0 if style=="sweep" else 2 if style=="wave" else 8)
                stops=[(0,*a),(24,0,0,0),(50,*b),(76,0,0,0),(100,*a),(255,0,0,0),(255,0,0,0)]
                self.exchange([0x51,0x2c,4,2,speed,brightness,0,direction,1,5,*stops[0],*stops[1]])
                self.exchange([0x51,0x2c,4,1,*[z for row in stops[2:6] for z in row]])
                self.exchange([0x51,0x2c,4,0,*stops[6],0,0,0])
            self.mode="native"
        except (Rejected,DeviceUnavailable):
            self.static(a,brightness);self.mode="static"
        self.last=key;return True
    def restore(self):
        if not self.saved:return False
        s=self.saved
        def col(name,default):
            x=s.get(name,default)
            return tuple((int(x)>>k)&255 for k in (16,8,0))
        mode=int(s.get("mode",0));bright=int(s.get("brightness",100));a=col("color",-65536);b=col("color2",-16777216)
        speed={0:255,1:30,2:10}.get(s.get("speed"),30)
        if mode in (4,5,7):
            tag=1 if mode==7 else 2
            for i in range(tag,-1,-1):
                p=[0x51,0x2c,mode,i,speed if i==tag else 0,bright if i==tag else 0,1 if i==tag else 0,0,2 if i==tag else 0,0,0,0,0,0,0,0]
                self.exchange(p)
        elif mode==15:
            # G-Helper custom key colors cannot be restored by a single native command.
            colors=s.get("key_colors","").split(",")
            if colors and len(set(colors))==1:self.static(tuple(bytes.fromhex(colors[0][-6:])),bright)
            else:return False
        else:self.exchange([0x51,0x2c,mode,0,speed,bright,16 if b!=(0,0,0) else 0,0,2,*a,*b,0,0,0])
        return True
    def close(self,restore=True):
        if self.connected and restore:
            try:self.restore()
            except Exception:pass
        self.dev.stop();self.connected=False;self.last=None

ids=list(bytes.fromhex('00 08 10 18 20 28 30 38 40 48 50 58 60 01 09 11 19 21 29 31 39 41 49 51 59 61 69 79 02 0A 12 1A 22 2A 32 3A 42 4A 52 5A 62 6A 7A 03 0B 13 1B 23 2B 33 3B 43 4B 53 5B 6B 7B 04 14 1C 24 2C 34 3C 44 4C 54 5C 64 74 7C 05 0D 15 35 55 5D 65 6D 75 7D'))

class Wireless(AzothDriver):
    def __init__(self):
        super().__init__()
        self.connect(ids,False)
        self.old={}
        self.retries=0
        self.mode='perkey'
        self.refresh=0
    def write(self,colors):
        if time.monotonic()>self.refresh:
            self.old.clear()
            self.refresh=time.monotonic()+1
        changes=[(i,c) for i,c in zip(ids,colors,strict=True) if self.old.get(i)!=c]
        for j in range(0,len(changes),14):
            part=changes[j:j+14]
            for attempt in range(4):
                try:
                    self.direct(part)
                    self.old.update(part)
                    break
                except (Rejected,DeviceUnavailable):
                    self.retries+=1
                    if attempt==3:raise DeviceUnavailable('Wake the Azoth and reconnect. Per-key update timed out.')
                    time.sleep(.007*(attempt+1))
