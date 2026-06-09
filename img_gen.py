# -*- coding: utf-8 -*-

import json
import sys
import time
from math import radians

import bpy


def render_setup(scene):
    u"""
    Define a configuração de renderização da cena.

    Parameters:
        scene: Cena a ser configurada
    Returns:
        None
    """
    # Acredito que o hack para versões mais novas será esse
    # bpy.data.scenes['Scene'].display.shading.light = 'FLAT'

    scene.render.resolution_x = 990
    scene.render.resolution_y = 850
    scene.render.alpha_mode = "SKY"
    scene.render.resolution_percentage = 100
    scene.render.use_antialiasing = True
    scene.render.antialiasing_samples = "8"
    scene.render.use_bake_antialiasing = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.use_free_image_textures = True
    scene.camera.data.lens = 35


def add_peculiaridades(opacidade):
    def add_rugosidade(material, color, distorcao):
        rugosidade = bpy.data.textures.new("rugosidade", "DISTORTED_NOISE")
        noise = bpy.types.DistortedNoiseTexture(rugosidade)
        noise.distortion = distorcao[0]
        noise.noise_scale = distorcao[1]

        tex_slot = material.texture_slots.add()
        tex_slot.texture = noise
        tex_slot.texture_coords = "GLOBAL"
        tex_slot.color = color
        tex_slot.blend_type = "MIX"
        tex_slot.use_map_normal = True
        tex_slot.normal_factor = distorcao[2]
        tex_slot.bump_method = "BUMP_LOW_QUALITY"
        tex_slot.bump_objectspace = "BUMP_OBJECTSPACE"

    def add_opacity(material, opacidade):

        imagem = bpy.data.images.load(filepath=opacidade)
        textura = bpy.data.textures.new("opacidade", "IMAGE")
        textura.image = imagem
        slot = material.texture_slots.add()
        slot.texture = textura
        slot.blend_type = "MIX"

    if "material_a" in bpy.data.materials:
        material_a = bpy.data.materials["material_a"]
        add_rugosidade(material_a, (0, 0, 0), (0.001, 0.001, -0.005))

    if "Material_A_dark" in bpy.data.materials:
        Material_A_dark = bpy.data.materials["Material_A_dark"]
        add_opacity(Material_A_dark, opacidade)
        add_rugosidade(Material_A_dark, (0.01, 0.01, 0.01), (0.001, 0.001, -0.005))

    if "Material_A_light" in bpy.data.materials:
        Material_A_light = bpy.data.materials["Material_A_light"]
        add_rugosidade(Material_A_light, (0.7, 0.7, 0.7), (0.001, 0.001, -0.005))

    if "Material_B_light" in bpy.data.materials:
        Material_B_light = bpy.data.materials["Material_B_light"]
        add_rugosidade(Material_B_light, (0.7, 0.7, 0.7), (0.001, 0.007, -0.03))

    if "SolaMaterial_B_darkp" in bpy.data.materials:
        Material_B_dark = bpy.data.materials["Material_B_dark"]
        add_opacity(Material_B_dark, opacidade)
        add_rugosidade(Material_B_dark, (0.01, 0.01, 0.01), (0.001, 0.007, -0.03))


def add_arquivo(material, file, name, type):
    # adicionando arquvio de opacidade
    imagem = bpy.data.images.load(filepath=file)
    textura = bpy.data.textures.new(name, "IMAGE")
    textura.image = imagem
    slot = material.texture_slots.add()
    slot.blend_type = type
    slot.texture = textura


def add_arte(**kwargs):

    if "arte" in bpy.data.materials:
        material = bpy.data.materials["arte"]
    else:
        print("Sem material de arte", file=sys.stderr)
        raise Exception("Sem material de arte")

    if "arte" in bpy.data.materials and bpy.data.materials["arte"]:
        arte = kwargs.get("arte")
        add_arquivo(material, arte, "arte", "MIX")

    if "opacidade" in kwargs:
        opacidade = kwargs.get("opacidade")
        add_arquivo(material, opacidade, "opacidade", "MIX")

    if "papel" in kwargs:
        papel = kwargs.get("papel")
        add_arquivo(material, papel, "papel", "OVERLAY")

    if "marmore" in kwargs:
        marmore = kwargs.get("marmore")
        add_arquivo(material, marmore, "marmore", "OVERLAY")

    if "texturas" in kwargs:
        for textura in kwargs.get("texturas"):
            if (
                textura.get("material") in bpy.data.materials
                and bpy.data.materials[textura.get("material")]
            ):
                material = bpy.data.materials[textura.get("material")]
                add_arquivo(
                    material, textura.get("arquivo"), textura.get("nome"), "MIX"
                )

    add_peculiaridades(kwargs.get("opacidade"))


def scene_setup(cena):
    u"""
    Carrega a cena, camera e mundo preparada para renderização.

    Parameters:
        None
    Returns:
        scene: objeto da cena ja configurada
    """
    # cria uma cena vazia
    bpy.ops.scene.new(type="EMPTY")

    for i in bpy.data.materials:
        bpy.data.materials.remove(i)

    # Cria a camera para a cena
    cam_data = bpy.data.cameras.new("camera")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100
    cam = bpy.data.objects.new("camera", cam_data)
    bpy.context.scene.camera = cam

    scene = bpy.context.scene

    if scene.world is None:
        scene.world = bpy.data.worlds.new("New World")

    scene.world.light_settings.use_ambient_occlusion = True
    scene.world.light_settings.ao_factor = 1.5
    scene.world.horizon_color = (1.0, 1.0, 1.0)

    render_setup(scene)

    return scene


def object_setup(cena, **kwargs):
    u"""
    Importa o objeto para a renderização e as texturas.

    Parameters:
        object_url: URL do objeto de fato
        arte: URL da arte a ser aplicada
        estetica: URL da estetica adicional a ser aplciada
    Returns:
        None
    """
    print("CARREGANDO OBJETO", file=sys.stderr)
    ti = time.time()
    bpy.ops.import_scene.fbx(filepath=cena.get("objeto_arquivo"))
    print(
        "FIM DO CARREGAMENTO DO OBJETO. TEMPO DECORRIDO: {0:.3f}s".format(
            time.time() - ti
        ),
        file=sys.stderr,
    )

    print("CARREGANDO TEXTURAS", file=sys.stderr)
    ti = time.time()
    add_arte(**kwargs)
    print(
        "FIM DO CARREGAMENTO DE TEXTURAS. TEMPO DECORRIDO: {0:.3f}s".format(
            time.time() - ti
        ),
        file=sys.stderr,
    )


def render(scene, cena, **kwargs):
    u"""
    Método que faz a renderização da iamgem e salva no respectivo arquivo.

    Parameters:
        scene: cena a ser renderizada
        cena: configuração de camera e objeto na cena, bem como arquivo de sair
    Returns:
        None
    """
    for object in bpy.context.selected_objects:
        if object.name != "new spot" and object.name != "camera":
            object.rotation_mode = "XYZ"
            object.location = (
                cena["objeto_posicao_x"],
                cena["objeto_posicao_y"],
                cena["objeto_posicao_z"],
            )
            object.rotation_euler = list(
                map(
                    radians,
                    (
                        cena["objeto_rotacao_x"],
                        cena["objeto_rotacao_y"],
                        cena["objeto_rotacao_z"],
                    ),
                )
            )

    if "chao" in kwargs and kwargs["chao"]:
        vertices = [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)]
        faces = [(0, 1, 2, 3)]
        chao = bpy.data.meshes.new("chao_mesh")
        chao.from_pydata(vertices, [], faces)
        chao_objeto = bpy.data.objects.new("Chao", chao)
        chao_objeto.location = [0, 0, 0]
        bpy.context.scene.objects.link(chao_objeto)

        chao_material = bpy.data.materials.new("chao_material")
        chao_material.diffuse_color = (1.0, 1.0, 1.0)
        chao.materials.append(chao_material)

    camera = scene.camera
    camera.rotation_mode = "XYZ"
    camera.location = (
        cena["camera_posicao_x"],
        cena["camera_posicao_y"],
        cena["camera_posicao_z"],
    )
    camera.rotation_euler = list(
        map(
            radians,
            (
                cena["camera_rotacao_x"],
                cena["camera_rotacao_y"],
                cena["camera_rotacao_z"],
            ),
        )
    )

    if cena["inverted_z"]:
        camera.scale[0] = -1
        camera.scale[2] = -1

    # renderiza a cena
    scene.render.image_settings.compression = 100
    scene.render.filepath = "{}/{}.png".format(
        kwargs.get("output_folder"), cena["output_file"]
    )
    bpy.ops.render.render(write_still=True)


def image_generator(**kwargs):
    u"""
    Método que gera a imagem do produto.

    Parameters:
        object_url: caminho de origem do arquivo obj
        arte: caminho de origem doa arquivo de arte a ser aplicado
        cenas: lista de cenas(rotações do objeto) para ser renderizado
        estetica: estetica a ser aplicado aos modelos(marmore)
    Returns:
        None
    """
    for cena in kwargs.get("cenas"):

        print("CONFIGURANDO CENA", file=sys.stderr)
        scene = scene_setup(cena)
        print("FIM DA CONFIGURAÇÃO DE CENA", file=sys.stderr)

        print("IMPORTANDO OBJETO DE CENA", file=sys.stderr)
        object_setup(cena, **kwargs)
        print("RENDERIZANDO", file=sys.stderr)
        ti = time.time()
        render(scene, cena, **kwargs)
        print(
            "FIM DA RENDERIZAÇÃO. TEMPO DECORRIDO: {0:.3f}s".format(time.time() - ti),
            file=sys.stderr,
        )


args = json.loads(sys.argv[4])
image_generator(**args)
bpy.ops.wm.quit_blender()
