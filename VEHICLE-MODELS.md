# TMS vehicle model upgrade

This branch contains a safe, repeatable patch utility for the latest single-file TMS demo. The current repository only contains the HTML page; it does not contain GLB assets. Rather than silently adding unlicensed third-party models or broken remote URLs, the patch upgrades the existing Three.js vehicle constructors with more detailed procedural geometry and rolling-wheel animation. Forklift fork-lift animation, AGV cargo visibility, truck fleet identity/state, weather, and warehouse data remain in the existing scene code.

## Apply to your downloaded HTML

1. Download `tms-3d-full (3).html` from this repository and save it on your computer.
2. Download `tools/upgrade_vehicle_models.py` from this branch into the same folder (or note its path).
3. Run Python 3 from a terminal in that folder:

   ```bash
   python upgrade_vehicle_models.py "tms-3d-full (3).html"
   ```

   If the script is in `tools/`, run `python tools/upgrade_vehicle_models.py "tms-3d-full (3).html"`.
4. The script creates a `.bak` backup, edits the HTML, and prints a completion message. Open the updated HTML using the same method you use for the current site and inspect the warehouse, truck, forklift, and AGV animations. If anything goes wrong, restore the `.bak` file.

This enhancement uses the Three.js already embedded in the HTML, so it adds no external network dependency or binary model download. It is a procedural-model upgrade, **not** a set of `.glb` files. If you later obtain GLB assets, verify their license and source before integrating them.
