#!/usr/bin/env python3
"""Upgrade the inline Three.js vehicle primitives in the TMS demo.

This produces detailed, editable procedural models (not third-party GLB assets),
keeps the existing Scene3D APIs and adds rolling-wheel animation. It edits a copy
of the HTML in place and creates a .bak backup first.

Usage:
  python upgrade_vehicle_models.py path/to/tms-3d-full.html
"""
from pathlib import Path
import sys


def replace_function(source: str, name: str, replacement: str) -> str:
    """Replace one top-level `function name(...) { ... }` using brace matching."""
    needle = f"function {name}"
    start = source.find(needle)
    if start < 0:
        raise ValueError(f"找不到函数 {name}；请确认使用的是含 Scene3D 的最新版 HTML")
    brace = source.find("{", start)
    if brace < 0:
        raise ValueError(f"函数 {name} 缺少函数体")

    depth = 0
    i = brace
    state = "code"
    quote = ""
    while i < len(source):
        ch = source[i]
        nx = source[i + 1] if i + 1 < len(source) else ""
        if state == "code":
            if ch == "/" and nx == "/":
                state = "line_comment"
                i += 2
                continue
            if ch == "/" and nx == "*":
                state = "block_comment"
                i += 2
                continue
            if ch in ("'", '"', '`'):
                state, quote = "string", ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return source[:start] + replacement.strip("\n") + source[i + 1:]
        elif state == "string":
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                state = "code"
        elif state == "line_comment":
            if ch == "\n":
                state = "code"
        elif state == "block_comment":
            if ch == "*" and nx == "/":
                state = "code"
                i += 2
                continue
        i += 1
    raise ValueError(f"函数 {name} 的大括号未闭合")


TRUCK = r'''  function spinWheels(root, distance) {
    if (!root || !root.userData || !root.userData.vehicleWheels) return;
    root.userData.vehicleWheels.forEach(function (w) {
      w.rotation.x += distance / Math.max(0.1, w.userData.radius || 0.4);
    });
  }

  function makeTruck(lenM, cold, trailers) {
    var g = new THREE.Group();
    var L = 2.0 + lenM * 0.62, cabL = 2.4, boxL = L - cabL;
    var wheels = [];
    function wheel(x, z, radius, width) {
      var tire = cyl(radius, radius, width, 18, 0x20262d, { rough: 0.94 });
      tire.rotation.z = Math.PI / 2;
      tire.position.set(x, radius, z);
      tire.userData.radius = radius;
      tire.userData.vehicleWheel = true;
      wheels.push(tire); g.add(tire);
      var hub = cyl(radius * 0.48, radius * 0.48, width + 0.025, 16, 0x9ca8b5, { metal: 0.55, rough: 0.38 });
      hub.rotation.z = Math.PI / 2; hub.position.set(x, radius, z); g.add(hub);
      var cap = cyl(radius * 0.2, radius * 0.2, width + 0.04, 12, 0x4c5865, { metal: 0.62, rough: 0.32 });
      cap.rotation.z = Math.PI / 2; cap.position.set(x, radius, z); g.add(cap);
    }
    function axle(z) {
      var a = cyl(0.11, 0.11, 2.0, 10, 0x46515d, { metal: 0.55 });
      a.rotation.z = Math.PI / 2; a.position.set(0, 0.58, z); g.add(a);
    }
    var cabColor = cold ? C.cabCold : C.cabAmb;
    var cab = box(2.45, 2.3, cabL, cabColor, { rough: 0.34, metal: 0.18 });
    cab.position.set(0, 1.58, L / 2 - cabL / 2); g.add(cab);
    var hood = box(2.35, 0.34, 0.82, cold ? 0x177f83 : 0x24588f, { rough: 0.36, metal: 0.16 });
    hood.position.set(0, 2.78, L / 2 - 0.55); g.add(hood);
    var windshield = box(2.05, 0.94, 0.10, 0xa9d9ed, { opacity: 0.68, rough: 0.16, metal: 0.12, side: THREE.DoubleSide });
    windshield.position.set(0, 2.06, L / 2 - 0.10); g.add(windshield);
    [-1, 1].forEach(function (side) {
      var windowSide = box(0.08, 0.85, 1.18, 0x8bc4dc, { opacity: 0.56, rough: 0.18, side: THREE.DoubleSide });
      windowSide.position.set(side * 1.22, 2.02, L / 2 - 1.38); g.add(windowSide);
      var mirrorArm = box(0.12, 0.1, 0.62, 0x404b57, { metal: 0.5 });
      mirrorArm.position.set(side * 1.37, 2.08, L / 2 - 0.22); g.add(mirrorArm);
      var mirror = box(0.16, 0.34, 0.26, 0x273440, { metal: 0.35 });
      mirror.position.set(side * 1.47, 2.13, L / 2 + 0.05); g.add(mirror);
      var lamp = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.28, 0.08), mat(0xfff0bc, { emissive: 0xffd66b, ei: 0.22, rough: 0.24 }));
      lamp.position.set(side * 0.84, 1.42, L / 2 + 0.04); g.add(lamp);
      var marker = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.22, 0.08), mat(0xff5438, { emissive: 0xd82716, ei: 0.12 }));
      marker.position.set(side * 1.02, 1.25, -L / 2 - 0.02); g.add(marker);
    });
    var grille = box(1.05, 0.62, 0.08, 0x303b46, { rough: 0.52, metal: 0.3 });
    grille.position.set(0, 1.35, L / 2 + 0.045); g.add(grille);
    for (var gi = 0; gi < 5; gi++) {
      var slat = box(0.82, 0.035, 0.025, 0x9eabb7, { metal: 0.55 });
      slat.position.set(0, 1.13 + gi * 0.105, L / 2 + 0.10); g.add(slat);
    }
    var bumper = box(2.65, 0.28, 0.28, 0x4b5662, { metal: 0.28, rough: 0.58 });
    bumper.position.set(0, 0.55, L / 2 + 0.13); g.add(bumper);
    var body = box(2.55, 2.65, boxL, cold ? 0xf3f8fa : 0xf4f5f7, { rough: 0.56, metal: 0.08 });
    body.position.set(0, 1.83, -L / 2 + boxL / 2); g.add(body);
    var roof = box(2.58, 0.13, boxL + 0.12, 0xd6e0e8, { rough: 0.44, metal: 0.15 });
    roof.position.set(0, 3.17, -L / 2 + boxL / 2); g.add(roof);
    var stripe = box(2.59, 0.28, boxL + 0.03, cold ? 0x1e9ea0 : 0x4d83bb, { rough: 0.42, metal: 0.12 });
    stripe.position.set(0, 2.62, -L / 2 + boxL / 2); g.add(stripe);
    // 侧面压筋和门缝，让厢体不再像单个白盒子
    [-1, 1].forEach(function (side) {
      for (var ri = 0; ri < 5; ri++) {
        var rib = box(0.035, 2.05, 0.045, 0xc3cdd6, { metal: 0.2, rough: 0.68 });
        rib.position.set(side * 1.285, 1.88, -L / 2 + 0.25 + ri * Math.max(0.75, (boxL - 0.5) / 4)); g.add(rib);
      }
      var sill = box(0.08, 0.12, boxL - 0.2, 0x677786, { metal: 0.35 });
      sill.position.set(side * 1.30, 0.52, -L / 2 + boxL / 2); g.add(sill);
    });
    var rearDoor = box(2.44, 2.42, 0.075, 0xe7edf1, { metal: 0.12 });
    rearDoor.position.set(0, 1.82, -L / 2 - 0.05); g.add(rearDoor);
    [-1, 1].forEach(function (side) {
      var hinge = box(0.07, 2.3, 0.09, 0x667482, { metal: 0.5 });
      hinge.position.set(side * 0.96, 1.82, -L / 2 - 0.11); g.add(hinge);
    });
    var wheelZ = [L / 2 - 0.95, -L / 2 + 1.45, -L / 2 + 3.05];
    if (trailers) wheelZ.push(-L / 2 - 5.2, -L / 2 - 7.7);
    wheelZ.forEach(function (z, i) { axle(z); [-1.25, 1.25].forEach(function (x) { wheel(x, z, i ? 0.52 : 0.48, 0.38); }); });
    if (trailers) {
      var coupling = cyl(0.18, 0.18, 1.4, 12, 0x56616c, { metal: 0.5 });
      coupling.rotation.x = Math.PI / 2; coupling.position.set(0, 0.48, -L / 2 - 0.72); g.add(coupling);
      var tg = box(2.55, 2.62, 9.0, 0xf2f5f8, { rough: 0.58 });
      tg.position.set(0, 1.82, -L / 2 - 5.0); g.add(tg);
      var tRoof = box(2.58, 0.13, 9.12, 0xd6e0e8); tRoof.position.set(0, 3.17, -L / 2 - 5.0); g.add(tRoof);
      var ts = box(2.59, 0.28, 9.0, 0x9fb3c8); ts.position.set(0, 2.62, -L / 2 - 5.0); g.add(ts);
      [-1, 1].forEach(function (side) { for (var tr = 0; tr < 7; tr++) {
        var trb = box(0.035, 2.0, 0.045, 0xc3cdd6, { metal: 0.2 });
        trb.position.set(side * 1.285, 1.86, -L / 2 - 0.9 - tr * 1.35); g.add(trb);
      }});
    }
    g.userData.len = lenM; g.userData.cold = cold; g.userData.vehicleWheels = wheels;
    return g;
  }'''

FORKLIFT = r'''  function makeForklift() {
    var g = new THREE.Group(), wheels = [];
    function wheel(x, z, r, width) {
      var w = cyl(r, r, width, 16, 0x242a30, { rough: 0.96 });
      w.rotation.z = Math.PI / 2; w.position.set(x, r, z); w.userData.radius = r; wheels.push(w); g.add(w);
      var hub = cyl(r * 0.42, r * 0.42, width + 0.03, 12, 0x8b96a1, { metal: 0.48, rough: 0.4 });
      hub.rotation.z = Math.PI / 2; hub.position.set(x, r, z); g.add(hub);
    }
    var chassis = box(1.55, 0.42, 2.72, 0xd7a51b, { rough: 0.52, metal: 0.12 });
    chassis.position.set(0, 0.64, -0.02); g.add(chassis);
    var rearCounter = box(1.48, 0.83, 0.82, 0xe3ad19, { rough: 0.48, metal: 0.1 });
    rearCounter.position.set(0, 1.22, -0.83); g.add(rearCounter);
    var hood = box(1.34, 0.38, 1.05, 0xe7b626); hood.position.set(0, 1.26, 0.53); g.add(hood);
    // overhead guard, four uprights and roof
    [-0.66, 0.66].forEach(function (x) { [-0.58, 0.98].forEach(function (z) {
      var post = box(0.10, 1.75, 0.10, 0x424d59, { metal: 0.42 }); post.position.set(x, 2.18, z); g.add(post);
    }); });
    var guardRoof = box(1.55, 0.12, 1.78, 0x303b46, { metal: 0.3, rough: 0.58 });
    guardRoof.position.set(0, 3.08, 0.2); g.add(guardRoof);
    var seatBase = box(0.78, 0.12, 0.78, 0x343a42); seatBase.position.set(0, 1.5, -0.42); g.add(seatBase);
    var seat = box(0.78, 0.48, 0.18, 0x343a42); seat.position.set(0, 1.78, -0.77); g.add(seat);
    var seatPad = box(0.72, 0.13, 0.64, 0x4c535b); seatPad.position.set(0, 1.73, -0.42); g.add(seatPad);
    var steering = cyl(0.24, 0.24, 0.045, 16, 0x252b31, { metal: 0.25 });
    steering.position.set(0.0, 1.94, 0.0); steering.rotation.x = 0.48; g.add(steering);
    // twin mast channels and cross braces
    var mast = new THREE.Group();
    [-0.58, 0.58].forEach(function (x) {
      var rail = box(0.14, 2.75, 0.18, 0x56616e, { metal: 0.56, rough: 0.4 });
      rail.position.set(x, 1.78, 1.22); mast.add(rail);
      var inner = box(0.065, 2.34, 0.09, 0xa6b0ba, { metal: 0.68, rough: 0.32 });
      inner.position.set(x, 1.83, 1.35); mast.add(inner);
    });
    [0.55, 1.15, 2.45, 3.02].forEach(function (y) {
      var cross = box(1.28, 0.09, 0.12, 0x687480, { metal: 0.54 }); cross.position.set(0, y, 1.22); mast.add(cross);
    });
    g.add(mast);
    var fork = new THREE.Group();
    var carriage = box(1.24, 0.68, 0.16, 0x76818c, { metal: 0.5 }); carriage.position.set(0, 0.42, 1.30); fork.add(carriage);
    [-0.43, 0.43].forEach(function (x) {
      var blade = box(0.16, 0.12, 1.72, 0x9ba5ae, { metal: 0.62, rough: 0.35 });
      blade.position.set(x, 0.08, 2.06); fork.add(blade);
      var heel = box(0.18, 0.40, 0.14, 0x89949e, { metal: 0.55 }); heel.position.set(x, 0.23, 1.30); fork.add(heel);
    });
    var pack = box(1.12, 0.84, 1.02, C.boxAmb, { rough: 0.76 });
    pack.position.set(0, 0.82, 1.84); pack.visible = false; fork.add(pack);
    fork.position.set(0, 0.40, 0); g.add(fork);
    g.userData.fork = fork; g.userData.pack = pack; g.userData.vehicleWheels = wheels;
    // work lights and beacon
    [-0.55, 0.55].forEach(function (x) {
      var lamp = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.16, 0.12), mat(0xfff2bf, { emissive: 0xffd75e, ei: 0.3 }));
      lamp.position.set(x, 2.86, 0.94); g.add(lamp);
    });
    var beacon = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.2, 12), mat(0xff6a32, { emissive: 0xef3b16, ei: 0.45 }));
    beacon.position.set(0, 3.28, -0.52); g.add(beacon);
    wheel(-0.78, -0.82, 0.40, 0.30); wheel(0.78, -0.82, 0.40, 0.30);
    wheel(-0.72, 0.88, 0.31, 0.24); wheel(0.72, 0.88, 0.31, 0.24);
    return g;
  }'''

AGV = r'''  function makeAGV() {
    var g = new THREE.Group(), wheels = [];
    var base = box(1.82, 0.38, 2.62, 0x1688c3, { rough: 0.4, metal: 0.16 });
    base.position.y = 0.42; g.add(base);
    var bumper = box(1.94, 0.15, 2.74, 0x263744, { metal: 0.25, rough: 0.55 });
    bumper.position.y = 0.24; g.add(bumper);
    var deck = box(1.56, 0.12, 2.28, 0xdce9ef, { metal: 0.2, rough: 0.46 });
    deck.position.y = 0.68; g.add(deck);
    // visible mecanum-style rollers / wheel assemblies
    [[-0.78, -0.92], [0.78, -0.92], [-0.78, 0.92], [0.78, 0.92]].forEach(function (p) {
      var w = cyl(0.23, 0.23, 0.22, 14, 0x252b31, { rough: 0.92 });
      w.rotation.z = Math.PI / 2; w.position.set(p[0], 0.23, p[1]); w.userData.radius = 0.23; wheels.push(w); g.add(w);
      var hub = cyl(0.105, 0.105, 0.25, 12, 0x9baab5, { metal: 0.5 });
      hub.rotation.z = Math.PI / 2; hub.position.set(p[0], 0.23, p[1]); g.add(hub);
    });
    // safety lidar puck and scanner ring
    var lidar = cyl(0.24, 0.24, 0.20, 20, 0x303d48, { metal: 0.35 });
    lidar.position.set(0, 0.83, -0.82); g.add(lidar);
    var scan = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.035, 8, 24), mat(0x66d8ff, { emissive: 0x26bfff, ei: 0.55, metal: 0.22 }));
    scan.rotation.x = Math.PI / 2; scan.position.set(0, 0.94, -0.82); g.add(scan);
    var light = new THREE.Mesh(new THREE.SphereGeometry(0.16, 14, 10), mat(0xffd84a, { emissive: 0xffbd18, ei: 0.7 }));
    light.position.set(0, 0.82, 1.06); g.add(light);
    var sensors = [-1, 1].map(function (side) {
      var s = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), mat(0x6de1ff, { emissive: 0x18bfff, ei: 0.5 }));
      s.position.set(side * 0.73, 0.46, 1.34); g.add(s); return s;
    });
    var cargo = box(1.22, 1.0, 1.28, C.boxAmb, { rough: 0.72 });
    cargo.position.y = 1.25; cargo.visible = false; g.add(cargo);
    g.userData.cargo = cargo; g.userData.vehicleWheels = wheels; g.userData.beacon = light; g.userData.lidarRing = scan;
    return g;
  }'''


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("用法：python upgrade_vehicle_models.py <最新版HTML文件路径>")
    path = Path(sys.argv[1]).expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"找不到 HTML 文件：{path}")
    source = path.read_text(encoding="utf-8")
    backup = path.with_suffix(path.suffix + ".bak")
    if not backup.exists():
        backup.write_text(source, encoding="utf-8")

    for fn, body in (("makeTruck", TRUCK), ("makeForklift", FORKLIFT), ("makeAGV", AGV)):
        source = replace_function(source, fn, body)

    # Keep wheel rolling synchronized with the existing route animations.
    old_agent = "var step = a.speed * dt;"
    if old_agent not in source:
        raise SystemExit("找不到叉车/AGV 动画锚点 stepAgent；未写入修改")
    source = source.replace(old_agent, old_agent + "\n    spinWheels(a.obj, step);", 1)
    old_truck = "var step = 13 * dt;"
    if old_truck not in source:
        raise SystemExit("找不到货车动画锚点；未写入修改")
    source = source.replace(old_truck, old_truck + "\n      spinWheels(t, step);", 1)

    path.write_text(source, encoding="utf-8")
    print(f"完成：{path}\n备份：{backup}\n已替换叉车、AGV、货车程序化模型并加入车轮滚动动画。")
    print("说明：此补丁不包含第三方 GLB 文件；模型由网页现有 Three.js 几何生成，无额外模型下载请求。")


if __name__ == "__main__":
    main()
