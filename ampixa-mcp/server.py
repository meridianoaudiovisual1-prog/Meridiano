import os, subprocess, tempfile, threading, importlib.metadata
from mcp.server.fastmcp import FastMCP
mcp=FastMCP("Ampixa Meridiano",host="0.0.0.0",port=int(os.environ.get("PORT","10000")),stateless_http=True,json_response=True)
lock=threading.Lock()
result={"status":"not_started"}
@mcp.tool()
def estado_ampixa()->dict:
    """Check package and diagnostic status."""
    return {"package_version":importlib.metadata.version("ampixa-talkinghead"),"diagnostic":result.copy(),"custom_video_available":False}
def run_test():
    global result
    try:
        with tempfile.TemporaryDirectory() as d:
            out=os.path.join(d,"test.mp4")
            env=dict(os.environ,AMPIXA_TH_ORT_FALLBACK="cpu",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
            p=subprocess.run(["talkinghead","--example","-o",out],env=env,capture_output=True,text=True,timeout=600)
            result={"status":"success" if p.returncode==0 and os.path.isfile(out) else "failed","returncode":p.returncode,"bytes":os.path.getsize(out) if os.path.isfile(out) else 0,"log":(p.stderr or p.stdout)[-2000:]}
    except Exception as e: result={"status":"failed","error":str(e)}
    finally: lock.release()
@mcp.tool()
def prueba_motor()->dict:
    """Run one bundled example diagnostic per server lifetime."""
    global result
    if not lock.acquire(blocking=False): return result.copy()
    if result["status"]!="not_started":
        lock.release()
        return result.copy()
    result={"status":"running"}
    threading.Thread(target=run_test,daemon=True).start()
    return result.copy()
if __name__=="__main__":
    mcp.run(transport="streamable-http")
