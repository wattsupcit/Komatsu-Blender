import sys, ast, zipfile
K='/home/claude/kit/'; O='/home/claude/oil/'; tag=sys.argv[1]
tail=open(K+'part_tail.py').read().replace('f"tower_{TAG}.blend"','f"oilfull_{TAG}.blend"')
i=tail.index("        for s in (int(x) for x in ARG.split(\",\")):"); j=tail.index("except Exception:", i)
tail=tail[:i]+'''        for chunk in ARG.split(","):
            a, b = (int(x) for x in chunk.split("-"))
            sc.frame_start, sc.frame_end = G(1, a), G(1, b)
            sc.render.filepath = os.path.join(OUT, f"ch{a:04d}_{TAG}_")
            bpy.ops.render.render(animation=True); log("chunk done", a, b)
            open(os.path.join(OUT, f"ch{a:04d}_{TAG}.done"), "w").write("ok")
'''+tail[j:]
head=open(K+'part_head.py').read().replace('LEN = {1: 94, 2: 89, 3: 99, 4: 91, 5: 96, 6: 96, 7: 55, 8: 97, 9: 144, 10: 58, 11: 145, 12: 105}','LEN = {1: 1150}')
cls=open(O+'c_class.py').read().replace('FACES = ["deadpan", "blink", "sus", "smug", "shock", "happy"]','FACES = ["deadpan", "blink", "sus", "smug", "shock", "happy", "panic"]')
mid=''.join(open(O+f).read()+'\n' for f in ['w_mats_sky.py','w_builders.py','w_lantern.py','w_barrel.py','w_lights.py','w_ship.py','w_rival2.py','w_detail.py','w_harbour2.py','w_harbour3.py'])+open(K+'part_camcard.py').read()+'\n'+cls+'\n'+open(O+'c_fx.py').read()+'\n'+open(O+'c_look.py').read()+'\n'+open(O+'s_full.py').read()
mid_ind='\n'.join(('    '+l if l.strip() else l) for l in mid.split('\n'))
src=head+'\ntry:\n'+mid_ind+'\nexcept Exception:\n    log(traceback.format_exc()); raise\n'+tail
for a,b in [("a.inputs[4].default_value = 0.3", "a.inputs[4].default_value = 0.28"),
        ('bsdf.inputs["Roughness"].default_value = 0.02; bsdf.inputs["Metallic"].default_value = 0.92', 'bsdf.inputs["Roughness"].default_value = 0.04; bsdf.inputs["Metallic"].default_value = 0.3'),
        ('nt.links.new(br.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.15', 'nt.links.new(br.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.9')]:
    assert src.count(a)==1, a; src=src.replace(a,b)
ast.parse(src); open(O+f'build_full_{tag}.py','w').write(src)
z=zipfile.ZipFile(O+f'full_pkg_{tag}.zip','w',zipfile.ZIP_DEFLATED); z.write(O+f'build_full_{tag}.py',f'build_full_{tag}.py'); z.close(); print(len(src))
