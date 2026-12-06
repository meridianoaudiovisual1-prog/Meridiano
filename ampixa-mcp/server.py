import os
from mcp.server.fastmcp import FastMCP

mcp = FastMCP('Ampixa Meridiano', host='0.0.0.0', port=int(os.environ.get('PORT','10000')), stateless_http=True, json_response=True)

@mcp.tool()
def estado_ampixa() -> dict:
    '''Consulta el estado real de la integración audiovisual.'''
    return {'mcp':'online','render_engine':'not_installed','video_generation_available':False,'message':'El motor Ampixa requiere instalación y validación independientes. Este servidor no genera vídeos todavía.'}

if __name__ == '__main__':
    mcp.run(transport='streamable-http')
