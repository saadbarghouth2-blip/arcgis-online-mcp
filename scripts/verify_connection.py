import asyncio,json,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT=Path(__file__).resolve().parents[1]
TOOL='connection_status'
async def main():
    params=StdioServerParameters(command=sys.executable,args=[str(ROOT/'launch.py')],env={**os.environ,'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'})
    async with asyncio.timeout(180):
        async with stdio_client(params) as (reader,writer):
            async with ClientSession(reader,writer) as session:
                await session.initialize()
                tools=await session.list_tools()
                result=await session.call_tool(TOOL,{})
                if result.isError:
                    raise RuntimeError('Connection tool returned an error; verify application/service setup.')
                data=json.loads(next(c.text for c in result.content if c.type=='text'))
                if data.get('connected') is False or data.get('status')=='error' or data.get('success') is False or data.get('error'):
                    raise RuntimeError('Service connection failed; verify endpoint, sign-in and bridge state.')
                print(json.dumps({'mcp_initialized':True,'tools':len(tools.tools),'service_check':data},ensure_ascii=False,indent=2))
if __name__=='__main__':
    try:
        asyncio.run(main())
    except Exception as exc:
        print('Verification failed: '+type(exc).__name__+'. Check your configuration and service.',file=sys.stderr)
        sys.exit(1)
