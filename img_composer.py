import cv2
import numpy as np
from imutils import rotate_bound
from PIL import Image
from psd_tools import PSDImage
from psd_tools.composer import blend

from psd_extractor import extract_stucture

REPLACE_LAYER_NAME = "arte-substituir-"
ROOT_LAYER_NAME = "produto"

def blend_images(img1, img2, blend_mode, opacity):
    """
        Prepara as camadas e aplica o blend.
    """
    r, g, b, a = img2.split()
    a = a.point(lambda i: i * opacity)
    img2 = Image.merge("RGBA", (r, g, b, a))

    img_result = blend(img1, img2, (0, 0), blend_mode)
    return img_result



def format_image(image, angle=0, size=(100, 100), translate=(0, 0), resize=None):

    """
        Função responsavel por rotacionar, transladar o tamanho de uma imagem.
    """

    image = np.asarray(image)

    if angle != 0:
        image = rotate_bound(image=image, angle=angle)
        if resize and resize != image.shape[0:1]:
            image = cv2.resize(image, resize, interpolation=cv2.INTER_AREA)

    M = np.float32([[1.0, 0.0, translate[0]], [0.0, 1.0, translate[1]]])

    image = cv2.warpAffine(image, M, size)

    image = Image.fromarray(image)

    return image


def compose_image(structure, arte, rotacoes):

    """
        Função que recursivamente junta as partes extraidas utilizando a função blend do psd_tools, aplicano as mascaras se necessário.
    """

    if isinstance(structure, dict):

        blend_list = []
        base_image = Image.new("RGBA", (990, 850), (255, 255, 255, 0))

        if "childrens" in structure:

            group = structure.get("childrens", "")

            # Para todas as camadas do grupo.
            for children in list(group):

                image = None

                if "image" in group[children]:
                    image = group[children].get("image")

                    # Caso a imagem em questão siga o padrão de substituição, troca a imagem pela arte do designer.
                    if REPLACE_LAYER_NAME in group[children].get("name"):
                        new_image = Image.open(arte).convert("RGBA")
                        new_image.thumbnail(image.size)
                        image = new_image

                else:
                    # Chamada recursiva caso não seja um filho na arvore de layers.
                    image = compose_image(group[children], arte, rotacoes)

                if image:

                    # Se existe uma mascara carrega ela.
                    if "mask" in group[children]:
                        mask = group[children].get("mask")
                        mask = format_image(
                            mask,
                            size=(990, 850),
                            translate=group[children].get("mask_offset"),
                        )
                        if mask.size != image.size:
                            # Se o tamanho da mascara e da camada não for o mesmo, aplica as transformações na camada.
                            if "childrens" in group[children]:
                                image = format_image(image, size=(990, 850))
                            else:
                                layer_name = group[children].get("name")
                                # Se a layer tem rotação aplica ela e o tamanho correto que é alterado pela rotação.
                                if layer_name in rotacoes.keys():
                                    image = format_image(
                                        image,
                                        angle=rotacoes[layer_name],
                                        size=(990, 850),
                                        translate=group[children].get("offset"),
                                        resize=group[children].get("resize", None),
                                    )
                                else:
                                    image = format_image(
                                        image,
                                        size=(990, 850),
                                        translate=group[children].get("offset"),
                                    )

                        # Quando forem do mesmo tamanho, aplica a mascara na imagem.
                        blank_image = Image.new("RGBA", (990, 850), (255, 255, 255, 0))
                        blank_image.paste(image, mask=mask)
                        image = blank_image
                    else:
                        if "childrens" in group[children]:
                            image = format_image(image, size=(990, 850))
                        else:
                            image = format_image(
                                image,
                                size=(990, 850),
                                translate=group[children].get("offset"),
                            )

                    # Adiciona a camada atual na lista de junção.
                    data = {
                        "image": image,
                        "blend": group[children].get("blend"),
                        "opacity": group[children].get("opacity"),
                    }
                    if "mask" in group[children]:
                        data.update(
                            {
                                "mask": group[children].get("mask"),
                                "mask_offset": group[children].get("mask_offset"),
                            }
                        )
                    blend_list.append(data)

        # junta as camadas de um grupo em uma camada só.
        if blend_list:
            for image in blend_list:
                base_image = blend_images(
                    base_image,
                    image.get("image"),
                    image.get("blend"),
                    image.get("opacity") / 255,
                )
            return base_image


def load(psd, arte, output, rotacoes):

    """
        Agrupa o extractor e o composer.
    """
    psd = PSDImage.open(psd)
    structure = extract_stucture(psd)[ROOT_LAYER_NAME]
    image = compose_image(structure=structure, arte=arte, rotacoes=rotacoes)
    image = image.convert("RGB")
    image.save(output)
