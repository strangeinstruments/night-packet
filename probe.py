"""Offline reproduction for NP-W001. Requires Python and Node."""
import json, subprocess
for value in (0.0,float('nan'),float('inf'),float('-inf'),None):
    wire=json.dumps({'reading':value})
    result=subprocess.run(['node','-e',"""try { JSON.parse(require("fs").readFileSync(0,"utf8")); console.log("accepted") } catch {console.log("rejected")}"""],input=wire,text=True,capture_output=True,check=True,timeout=3)
    try: json.dumps({'reading':value},allow_nan=False); strict='sent'
    except ValueError: strict='blocked'
    print(wire,result.stdout.strip(),strict)
