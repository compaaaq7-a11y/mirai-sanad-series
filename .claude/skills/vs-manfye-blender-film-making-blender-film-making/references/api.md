# API cheat sheet

Units metres, angles in **degrees** for `fk.prim/empty/light` `rot`, radians for `rotation_euler` / `ck.keyobj`.
Colours are linear RGB tuples. Characters face −Y, stand on z = 0.

## filmkit (`fk`) - from the blender-film skill
```
fk.reset()                                        empty scene
fk.world(color, strength)                         background
fk.prim(kind, name, loc, rot_deg, scale, mat, parent, **kw)
     sphere(r, seg, rings) | ico(r, sub) | cube(size) | cyl(r, d, seg) | cone(r, r2, d, seg)
     | torus(R, r, seg) | plane(size)             scale: number or (x, y, z). Always pass parent= for rig parts.
fk.empty(name, loc, rot_deg, parent)              rig pivot
fk.instance(src, name, loc, rot_deg, scale, parent)      shares mesh data (snowflakes, bulbs)
fk.star_mesh(name, points, r_out, r_in, depth, mat=, parent=)
fk.curve_tube(name, pts, bevel, mat, parent)      whiskers, wires, mouths
fk.light("POINT"|"SPOT"|"AREA"|"SUN", name, loc, watts, color, rot_deg, size, parent)
fk.no_shadow(mesh)                                glowing shell around a light must not block it
fk.key(target, path, frame, value)                target: object, light data, camera data
fk.interp(obj, "LINEAR"|"CONSTANT", path="location")     call after baking every frame
fk.bind_shots(SHOTS)                              timeline markers: shot -> camera
fk.bloom(strength, threshold)                     compositor glare
```

## cinekit (`ck`)
```
ck.parse_args()                                   filmkit args, engine = cycles
ck.Tr((frame, value[, ease]), ...)(f)             ease into that key: io (default) in out back lin hold
ck.VTr((frame, (x, y, z)[, ease]), ...)(f)        -> Vector
ck.Spring(hz, zeta, x0).step(target)              call once per frame, in frame order
ck.hop(f, f0, f1, height, squash=0.25)            -> (progress 0..1, z, vertical scale)
ck.blink(f1, f2, ..., dur=3)(f)                   0 open .. 1 closed
ck.pulses((frame, amp, half_width), ...)(f)
ck.glow_curve(v)                                  square a 0..1 "looks lit" value before driving emission
ck.keyobj(obj, f, loc=, rot=, scale=)             rot in radians
ck.key_alpha(obj, f, v)                           per-object shader value (Object Info -> Alpha)
ck.spot(name, loc, target, watts, color, cone_deg, blend=0.5, size=0.3)
ck.area(name, loc, target, watts, color, size, shape="DISK")
ck.no_haze(*lights)        ck.glow_only(mesh)
ck.cam(shot, lens, pos, aim, fstop=2.0, focus=None, lens_keys=None)
     pos / aim / focus: [(frame, (x, y, z)), ...]  (Bezier-eased between keys). Sets shot["cam"].
ck.freeze_static(moving_prefixes=("hero_",))      after everything is built
ck.setup_cycles(args, res=(1920, 804), fps=24, seed=3)
ck.render_shots(SHOTS, args, env="FILM")          see its docstring for which flag renders what
```

## kit
```
n = kit.NT(name)            n.mat, n.bsdf; n.set("Base Color"|"Roughness"|..., value or socket)
n.new(node_type, **props)   n.math(op, a, b, clamp=)   n.vmath(op, a, b)   n.sep(vec) -> x, y, z
n.mix(fac, a, b)            fac 0 -> a, 1 -> b (colours)
n.smooth(x, lo, hi)         smoothstep; lo/hi are constants, not sockets
n.ramp(fac, [(pos, (r, g, b)), ...])              n.coord("Object"|"Generated"|"UV")
n.noise(scale, detail)      n.voronoi(scale)      n.attr("tint").outputs["Color"]
n.bump(height_socket, strength, distance)         n.sss(weight, radius_rgb, scale)
kit.mat_simple(name, color, rough, sss=, coat=, bump=, emit=, strength=)
kit.mat_haze(density=0.03, color, aniso)          put on a bounded cube
kit.lathe(name, [(radius, z), ...], mat=, parent=, loc=)        smooth body of revolution about Z
kit.grid_object(name, rings, bottom, top, mat=, parent=)       rings: (n_rings, n_seg, 3) array of ring points;
                                                  bottom/top: pole points or None for open ends
kit.raw_mesh(name, verts (n,3), quads (m,4), mat=, colors=(n,3))   bulk geometry as ONE mesh (quads only)
kit.catmull(points, n)      kit.snoise(p, freq, seed)           kit.get_co(obj) / kit.put_co(obj, co)
kit.set_tint(obj, fn)       fn(P) -> (n, 3): writes the 'tint' vertex colour mat_pelt / mat_fur read
kit.mat_pelt(name)          kit.mat_fur()
kit.fur(obj, n, length, mat, color, comb=(0,0,-1), comb_w=0.55, width=0.0011, keep=, lenf=, seed=, k=5,
        frizz=0.10, fluffed=(length, comb_w))     see docstring; env FUR_SCALE thins all coats
kit.mat_eye(name, radius, iris=(centre, rim), pupil_max)        pupil = eye object's colour alpha
kit.eyelid(name, radius, mat, parent, loc)        hemisphere shell; rotate about X
```

## synth (`sy`)
```
sy.init(seconds)   sy.fr(frame) -> s   sy.m("F#5") -> midi   sy.master("soundtrack.wav")
sy.put(signal, t, gain=1, pan=-1..1, send=0.25)
sy.strings(note, dur, vel, attack, release, bright, trem)   sy.horn(note, dur, vel)
sy.clarinet(note, dur, vel, to=None)      to: glide to this midi note
sy.bell(note, dur, vel, soft=False)       sy.pluck(note, dur, vel, bright)
sy.thump(f0, dur, vel, noise)             sy.noise_swell(dur, lo_hz, hi_hz, attack, release, vel)
sy.wind(dur, vel)   sy.chirp(f0, f1, dur, vel)   sy.buzz(dur, f0, f1, vel)
sy.mew(f0, f1, f2, dur, vel)              pitch start / peak / end in Hz      sy.purr(dur, vel)
sy.chord([names], t, dur, vel, **strings_kw)      (places itself; no put)
sy.arp([names], t0, step, vel, dur, pan0, pan1, inst=sy.bell, send)   (places itself)
```
`note` is a midi number: wrap names with `sy.m(...)`; `chord` / `arp` take names directly.
