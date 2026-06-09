from wand.color import Color
from wand.drawing import Drawing
from wand.image import Image


def gravar(produto):
    for modelo in produto.modelos.all():
        data = {
            "filename": modelo.arte.path,
            "left": modelo.modelo_projeto.posicao_tag_x,
            "top": modelo.modelo_projeto.posicao_tag_y,
            "vertical": modelo.modelo_projeto.tag_vertical,
        }
        if len(produto.colecao.nome) <= 20:
            data["text"] = produto.colecao.nome
        else:
            data["text"] = produto.colecao.nome[:20]

        if data["left"] != 0 and data["top"] != 0:
                gravar_no_arquivo(**data)


def gravar_no_arquivo(
    filename="sample-template.jpg",
    left=2100,
    top=2885,
    text="",
    vertical=False,
):
    with Drawing() as draw:
        with Image(filename=filename) as image:

            """
            Nota:
            Quando a textura é rm RGB as cores são definidas normalmente de acordo com a cor definida para o projeto.
                rgb(150,155,165)
            Quando a textura é em CMYK ao aplicar uma cor RGB ela é aplicada como negativa, pois o equema de cores do CMYK é o inverso do RGB.
            A biblioteca Wand até o momento da implementação dessa funcionalidade não a opção de gravação em CMYK.
            Pelos motivos descritos a cima oque foi feito foi realizar a negativação da cor em RGB.
                 rgb(255,255,255)
                -rgb(150,155,165)
                =rgb(105,100,90)
            """

            if vertical:
                image.rotate(-90, "white", True)

            draw.fill_color = Color("rgb(255,255,255)")
            draw.stroke_color = Color("rgb(255,255,255)")
            if image.colorspace == "cmyk":
                draw.fill_color = Color("rgb(0,0,0)")
                draw.stroke_color = Color("rgb(0,0,0)")
            draw.rectangle(left=left, top=top, width=500, height=70, radius=30)
            draw(image)

            draw.fill_color = Color("rgb(150,155,165)")
            draw.stroke_color = Color("rgb(150,155,165)")
            if image.colorspace == "cmyk":
                draw.fill_color = Color("rgb(105,100,90)")
                draw.stroke_color = Color("rgb(105,100,90)")
            draw.font_size = 40
            draw.font = "Open-Sans-Semibold"
            draw.text_alignment = "center"
            draw.text(left + 250, top + 45, text)

            draw(image)
            if vertical:
                image.rotate(90, "white", True)
            image.save(filename=filename)
