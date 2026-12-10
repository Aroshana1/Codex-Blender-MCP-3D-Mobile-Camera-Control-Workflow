from pathlib import Path
import bpy
p=Path(bpy.path.abspath('//'))/'phone_camera'/'phone_camera_control.py'
exec(compile(p.read_text(),str(p),'exec'),{'__name__':'__main__'})
bpy.ops.phone.start()
