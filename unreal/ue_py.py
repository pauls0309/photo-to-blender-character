"""Run a Python file inside the open Unreal editor; @ROOT@ in it becomes this repo's folder.  ue_py.py <file.py>  |  ue_py.py --tool <name> <json args>"""
import sys,json,subprocess,tempfile,os
TS='editor_toolset.toolsets.python_scripting.PythonScriptingTools'
if sys.argv[1]=='--tool': n,a=sys.argv[2],json.loads(sys.argv[3])
else: n,a='execute_python',{'script':{'content':open(sys.argv[1],encoding='utf-8').read().replace('@ROOT@',os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'))}}
f=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False,encoding='utf-8'); json.dump({'toolset_name':TS,'tool_name':n,'arguments':a},f); f.close()
try: o=subprocess.run([sys.executable,'-X','utf8',os.path.join(os.path.dirname(os.path.abspath(__file__)),'ue_mcp.py'),'call','call_tool',f.name],capture_output=True,text=True,encoding='utf-8')
finally: os.unlink(f.name)
print((o.stdout+o.stderr).replace('\\\\n','\n').replace('\\n','\n').replace('\\"','"'))
