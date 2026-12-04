#!/usr/bin/env python3
"""Size estimates only; no flash addresses assigned."""
import json
def align(n): return (n+4095)//4096*4096
def budget(channels,contacts,zones):
 banks=(channels+127)//128
 parts={"channel_banks":align(banks*(16+128*56)),"contacts":align(contacts*24),"zones":align(zones*176),"header":4096}
 return {**parts,"total":sum(parts.values()),"native_budget":1048576,"remaining":1048576-sum(parts.values())}
if __name__=="__main__":
 for c,t,z in [(1024,1024,68),(2000,20000,250),(10000,20000,250)]:
  print(json.dumps({"channels":c,"contacts":t,"zones":z,**budget(c,t,z)}))
