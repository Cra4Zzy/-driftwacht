"""python3 art/modelle.py [id ...]   Builds assets/modelle/<id>.bin. All shapes are own designs."""
import sys,os
here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,here)
import bpy # provides mathutils
from teile1 import ALL
import teile2,munition,antriebe,schiffe
out=here+'/../assets/modelle';os.makedirs(out,exist_ok=True)
for id in sys.argv[1:] or ALL:ALL[id]().save(out)
