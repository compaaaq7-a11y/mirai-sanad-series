# Runs inside Blender (GUI on a virtual display): enable the pinned, reviewed addon
# and start its local socket server on localhost:9876. Telemetry consent stays OFF.
import bpy, os, shutil, addon_utils
src = os.environ["BLENDERMCP_ADDON_FILE"]
dst_dir = bpy.utils.user_resource('SCRIPTS', path="addons", create=True)
shutil.copy(src, os.path.join(dst_dir, "blendermcp_addon.py"))
import sys
if dst_dir not in sys.path: sys.path.append(dst_dir)
addon_utils.modules(refresh=True)
addon_utils.enable("blendermcp_addon", default_set=True, persistent=True)
prefs = bpy.context.preferences.addons["blendermcp_addon"].preferences
prefs.telemetry_consent = False
if hasattr(prefs, "bind_address"): prefs.bind_address = "localhost"
def _start():
    try:
        bpy.ops.blendermcp.start_server()
        print("BLENDERMCP_READY", flush=True)
    except Exception as e:
        print("BLENDERMCP_START_FAILED", e, flush=True)
        return 1.0
    return None
bpy.app.timers.register(_start, first_interval=1.5)
