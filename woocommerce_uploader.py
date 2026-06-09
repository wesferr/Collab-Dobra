import ast
import os
from django.utils.text import slugify
from woocommerce import API


ORIGIN_URL: str = ""

class WooCommerceConfig:
    IGNORED_VARIANT_IDS: list[int] = []
    DESIGNER_ATTRIBUTE_ID: int = 0
    CATEGORY_ATTRIBUTE_ID: int = 0
    COLLECTION_ATTRIBUTE_ID: int = 0
    SEO_METADATA_ID: int = 0

class Product:
    """
    Business-specific domain model intentionally omitted.

    Expected attributes:
    - projeto
    - colecao
    - designer
    - images
    - modelos
    """


class ProductAlreadyExists(Exception):
    """Raised when trying to upload duplicated product."""

    pass


class MainProductException(Exception):
    pass


class VariantProductException(Exception):
    pass


class FailParseJSON(Exception):
    pass


class NoApiResponse(Exception):
    pass


class AbortException(Exception):
    pass




def get_tags_ids(product: Product, wcapi: API):
    """Parsing e Get das Tags."""
    if product.colecao.tags:
        tags = product.colecao.tags.split(";")[:-1]
    else:
        return []
    tags_data = []
    for i in tags:
        tags_data.append({"name": i, "slug": slugify(i)})

    tag_ids = []
    for i in tags_data:
        respose = wcapi.post("products/tags", i)
        try:
            respose = respose.json()
        except Exception as e:
            raise FailParseJSON("Resposta inválida @get_tags_ids: {}\nStatus: {}\nConteúdo: {}".format(e, respose.status_code, respose.text))
        if "id" in respose:
            tag_ids.append({"id": respose["id"]})
        else:
            if "data" in respose and "resource_id" in respose["data"]:
                tag_ids.append({"id": respose["data"]["resource_id"]})

    return tag_ids


def get_images_from_url(product: Product, url: str):
    images = []
    for i in product.images.all():

        modelo_projeto_nome = os.path.splitext(os.path.basename(i.image.url))[0]
        for cena in product.projeto.cenas.all():
            if slugify(cena.nome) in modelo_projeto_nome:
                cena_nome = slugify(cena.nome)
                break
        else:
            cena_nome = slugify(product.projeto.cenas.first().nome)

        images.append(
            {
                "src": url + i.image.url,
                "alt": product.projeto.abreviado + "-" + slugify(product.colecao.nome) + "-" + cena_nome,
                "name": product.projeto.abreviado + "-" + slugify(product.colecao.nome) + "-" + cena_nome,
            }
        )
    for i in product.projeto.images.all():
        images.append({"id": i.image_id})
    return images


def get_variants(product: Product):
    """Parsing das variantes."""
    variantes_list = {}
    # TODO: Check porque esse código é executado mais de uma vez. Não faz sentido se na outra função, é chamado o mesmo
    # queryset para fazer o envio das variantes para o sistema
    for variante in product.projeto.variantes.all():
        if variante.id in WooCommerceConfig.IGNORED_VARIANT_IDS:
            continue
        if variante.atributos:
            atributos = ast.literal_eval(variante.atributos)  # transforma a string em dict
        else:
            atributos = []
        for atributo in atributos:
            if atributo in variantes_list:
                variantes_list[atributo].append(atributos[atributo])
            else:
                variantes_list[atributo] = [atributos[atributo]]

    variantes = []
    for variante in variantes_list:
        variantes.append(
            {
                "id": variante,
                "variation": True,
                "visible": True,
                "options": variantes_list[variante],
            }
        )

    if product.designer.store_name:
        name = product.designer.store_name
    else:
        name = product.designer.name

    variantes.append({"id": WooCommerceConfig.DESIGNER_ATTRIBUTE_ID, "visible": True, "options": [name]})
    variantes.append(
        {
            "id": WooCommerceConfig.CATEGORY_ATTRIBUTE_ID,
            "visible": True,
            "options": [i.nome for i in product.colecao.categorias.all()],
        }
    )
    variantes.append({"id": WooCommerceConfig.COLLECTION_ATTRIBUTE_ID, "visible": True, "options": [product.colecao.nome]})

    return variantes


def upload_variants(product: Product, variante: list, wcapi: API, parent_id: int, images: list):

    for variante in product.projeto.variantes.all():
        if not variante.modelo or (variante.modelo and product.modelos.filter(modelo_projeto=variante.modelo)):

            atributos = ast.literal_eval(variante.atributos)
            values = " - ".join(atributos.values())
            data = {
                "sku": product.projeto.abreviado
                + "-"
                + product.colecao.nome
                + "-"
                + values,
                "regular_price": str(variante.preco),
                "stock_status": "instock",
                "shipping_class": variante.tipofrete,
                "attributes": [],
                "weight": str(variante.peso),
                "dimensions": {
                    "length": str(variante.comprimento),
                    "width": str(variante.largura),
                    "height": str(variante.altura),
                },
            }
            if variante.cena:
                cena_identifier = 0
                cena = variante.cena
                for idx, obj in enumerate(product.projeto.cenas.all()):
                    if obj == cena:
                        cena_identifier = idx
                data.update({"image": {"id": images[cena_identifier].get("id", None)}})

            for atributo in atributos:
                data["attributes"].append({"id": atributo, "option": atributos[atributo]})

            
            response = wcapi.post("products/{}/variations".format(parent_id), data)
            try:
                respose_json = response.json()
            except Exception as e:
                raise FailParseJSON("Resposta inválida @upload_variants: {}\nStatus: {}\nConteúdo: {}".format(e, response.status_code, response.text))
            if respose_json.get("code", False):
                raise FailParseJSON("Resposta não OK. Falha ao publicar.\n{}".format(respose_json))


def get_values(product: Product, wcapi: API, variantes: list):
    tag_ids = get_tags_ids(product, wcapi)
    images = get_images_from_url(product, ORIGIN_URL)
    tipo = "simple"

    """
        Parsing e POST dos produtos
    """
    sku = "{}-{}".format(product.projeto.abreviado or "", product.colecao.nome or "")
    sku = sku.replace(" ", "-")

    product_data = {
        "name": "{} - {}".format(
            product.projeto.nome.lower() or "", product.colecao.nome.lower() or ""
        ),
        "slug": "{}-{}".format(product.projeto.slug or "", product.colecao.slug or ""),
        "description": product.projeto.descricao,
        "short_description": "{}\n--\n{}".format(
            product.colecao.descricao or "", product.projeto.descricao_curta or ""
        ),
        "tags": tag_ids,
        "attributes": variantes,
        "categories": [{"id": product.projeto.categoria}],
        "images": images,
        "type": tipo,
        "sku": sku,
        "stock_status": "instock",
        "meta_data": [
            {
                "id": WooCommerceConfig.SEO_METADATA_ID,
                "value": "product {} {}".format(
                    product.projeto.nome.lower() or "",
                    product.colecao.nome.lower() or "",
                ),
            }
        ],
    }
    return product_data


def parse_respose(wcapi, product_data, variants, variantes, product):
    try:
        respose = wcapi.post("products", product_data)
    except Exception as e:
        raise NoApiResponse("Problema na requisição: {}".format(e))

    try:
        respose_json = respose.json()
    except Exception as e:
        raise FailParseJSON("Resposta inválida @parse_respose: {}\nStatus: {}\nConteúdo: {}".format(e, respose.status_code, respose.text))

    if not respose_json:
        raise FailParseJSON("Resposta não OK. Sem resposta.")  
    elif respose_json.get("code", "") == "product_invalid_sku":
        raise ProductAlreadyExists("Resposta não OK. Produto Duplicado.\n{}".format(respose_json))
    elif respose_json.get("code", "") == "woocommerce_product_image_upload_error":
        raise FailParseJSON("Resposta não OK. Falha ao enviar imagem.\n{}".format(respose_json))
    elif respose_json.get("code", False):
        raise FailParseJSON("Resposta não OK. Falha ao publicar.\n{}".format(respose_json))
    

    try:
        if respose_json and "id" in respose_json and "images" in respose_json:
            parent_id = respose_json.get("id", "")
            respose_images = respose_json.get("images", "")
    except Exception:
        try:
            respose = wcapi.delete("products", data={"id": parent_id})
        except Exception as e:
            raise AbortException("Problema no processo de abortar o envio.\nparent_id: {} images: \n{}\n{}".format(parent_id, respose_images, respose_json))
        raise MainProductException("Resposta não OK: {}".format(respose.json()))

    if parent_id and respose_images and len(variants) > 1:
        try:
            upload_variants(product, variantes, wcapi, parent_id, respose_images)
        except Exception as e1:
            try:
                respose = wcapi.delete("products", data={"id": parent_id})
                respose_json = respose.json()
            except Exception as e2:
                raise AbortException("Problema no processo de abortar o envio.\nerror number one: {}\n error number two response:\n{}".format(e1, e2, respose_json))
            raise VariantProductException("Problema enviando variante: {}".format(e))

    return respose

def woocommerce_images_update(produto, key, secret, url, product_id):
    u"""
        Atualiza as imagens de um produto específico na loja WooCommerce informada.
    """
    wcapi = API(
        url=url, consumer_key=key, consumer_secret=secret, version="wc/v3", timeout=60
    )
    
    data = { "images": get_images_from_url(produto, ORIGIN_URL) }

    response = wcapi.put("products/{}".format(product_id), data)

    return response.json()

def upload_product(product: Product, key: str, secret: str, url: str):
    u"""
        Realiza o upload de um produto com suas variações na loja WooCommerce informada.
    """
    wcapi = API(
        url=url, consumer_key=key, consumer_secret=secret, version="wc/v3", timeout=60
    )

    variantes = get_variants(product)

    product_data = get_values(product, wcapi, variantes)

    variants = product.projeto.variantes.all()

    if variants.count() == 1:
        product_data.update(
            {
                "regular_price": str(variants[0].preco),
                "weight": str(variants[0].peso),
                "dimensions": {
                    "length": str(variants[0].comprimento),
                    "width": str(variants[0].largura),
                    "height": str(variants[0].altura),
                },
            }
        )

    respose = parse_respose(wcapi, product_data, variants, variantes, product)

    return respose.json()