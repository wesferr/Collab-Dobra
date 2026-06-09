from dataclasses import dataclass
import subprocess
import PIL.Image
from django.utils.text import slugify
from os.path import basename, dirname
import json
from pathlib import Path
import os

class Settings:
    BASE_DIR: Path = Path(__file__).resolve().parent
    DEBUG: bool = False
    BLENDER_PATH: str = "/usr/bin/blender"
    MEDIA_ROOT: str = "outputs"

@dataclass 
class Cena:
    objeto_arquivo: Path

    objeto_posicao_x: float = 0.0
    objeto_posicao_y: float = 0.0
    objeto_posicao_z: float = 0.0

    objeto_rotacao_x: float = 0.0
    objeto_rotacao_y: float = 0.0
    objeto_rotacao_z: float = 0.0

    camera_posicao_x: float = 0.0
    camera_posicao_y: float = 0.0
    camera_posicao_z: float = 0.0

    camera_rotacao_x: float = 0.0
    camera_rotacao_y: float = 0.0
    camera_rotacao_z: float = 0.0

    inverted_z: bool = False

    output_file: str = "render"
    
class Project:
    """
    Business-specific domain model intentionally omitted.
    """

class Product:
    """
    Business-specific domain model intentionally omitted.
    """
    
settings = Settings()

def converte_para_rgb(arte_entrada_url: str):
    magick = settings.BASE_DIR / "magick"
    profile_cmyk = settings.BASE_DIR / "SWOPV2.icm"
    profile_rgb = settings.BASE_DIR / "aRGB.icc"

    with PIL.Image.open(arte_entrada_url) as imagem_designer:

        if imagem_designer.mode == "CMYK":

            arte_temp_url = arte_entrada_url + ".new"
            subprocess.check_call([
                str(magick),
                "convert",
                str(arte_entrada_url),
                "-profile",
                str(profile_cmyk),
                str(arte_temp_url),
            ])

            extension = os.path.splitext(arte_entrada_url)[1]
            arte_final_url = (
                dirname(arte_entrada_url)
                + slugify(basename(arte_entrada_url))
                + extension
            )
            
            subprocess.check_call([
                str(magick),
                "convert",
                str(arte_temp_url),
                "-profile",
                str(profile_rgb),
                str(arte_final_url),
            ])

            return arte_final_url

    return arte_entrada_url

def executa_blender(projeto: Project | None = None, produto: Product | None = None):

    # greacefull degradation
    if not produto and not projeto:
        return

    parametros = {"output_folder": settings.MEDIA_ROOT, "cenas": [], "texturas": []}

    if produto:
        projeto = produto.projeto
        parametros["arte"] = produto.arquivo_convertido.path
        
    cenas_list = []
    cenas_list.append(Cena(
        objeto_arquivo=Path("modelo.fbx"),
        camera_posicao_z=5,
        camera_rotacao_x=45,
        output_file="tenis_frente"
    ))


    if not produto and cenas_list:
        cenas_list = [cenas_list[0]]
        parametros["arte"] = converte_para_rgb(projeto.modelos.first().exemplo.path)

    parametros = get_texturas(projeto, parametros)
    parametros = get_cenas(cenas_list, projeto, produto, parametros)


    script = "img_gen.py"
    command_img = [
        settings.BLENDER_PATH,
        "-b",
        "--python",
        script,
        json.dumps(parametros, separators=(",", ":")),
    ]

    try:
        print("Executando blender")
        subprocess.check_call(command_img)
    except Exception as e:
        print("erro no blender: {}".format(e))

    arquivos = []
    for cena in parametros["cenas"]:
        arquivos.append(parametros["output_folder"] + "/" + cena["output_file"])
    return arquivos


def get_cenas(cenas: list[Cena], projeto: Project, produto: Product | None, parametros: dict):

    count = 0
    for cena in cenas:

        if produto:
            output_file = (
                "render-"
                + produto.projeto.abreviado
                + "-"
                + produto.colecao.slug
                + "-"
                + str(count)
            )
        else:
            output_file = "render-" + projeto.slug

        parametros["cenas"].append(
            {
                "objeto_arquivo": str(cena.objeto_arquivo),
                "objeto_posicao_x": cena.objeto_posicao_x,
                "objeto_posicao_y": cena.objeto_posicao_y,
                "objeto_posicao_z": cena.objeto_posicao_z,
                "objeto_rotacao_x": cena.objeto_rotacao_x,
                "objeto_rotacao_y": cena.objeto_rotacao_y,
                "objeto_rotacao_z": cena.objeto_rotacao_z,
                "camera_posicao_x": cena.camera_posicao_x,
                "camera_posicao_y": cena.camera_posicao_y,
                "camera_posicao_z": cena.camera_posicao_z,
                "camera_rotacao_x": cena.camera_rotacao_x,
                "camera_rotacao_y": cena.camera_rotacao_y,
                "camera_rotacao_z": cena.camera_rotacao_z,
                "inverted_z": cena.inverted_z,
                "output_file": output_file,
            }
        )
        count += 1

    return parametros


def get_texturas(projeto: Project, parametros: dict):

    for textura in projeto.texturas.all():
        parametros["texturas"].append(
            {
                "material": textura.material,
                "nome": textura.nome,
                "arquivo": textura.arquivo.path,
            }
        )

    return parametros