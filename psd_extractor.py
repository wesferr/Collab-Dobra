from psd_tools import PSDImage

def extract_structure(element):

    """
        Extrai recursivamente os dados relevantes para a renderização a partir do PSD utilizando o psd_tools.
    """

    structure = {}

    childrens = element._layers

    for children in childrens:
        structure[children.name] = {}
        structure[children.name]["name"] = children.name
        structure[children.name]["size"] = children.size
        structure[children.name]["blend"] = children.blend_mode
        if children.is_group():
            structure[children.name]["childrens"] = extract_structure(children)
        else:
            structure[children.name]["image"] = children.topil()
        if children.has_mask():
            structure[children.name]["mask"] = children.mask.topil()
            structure[children.name]["mask_offset"] = children.mask.bbox[:2]
            if children.kind == "smartobject":
                structure[children.name]["resize"] = children.size
        structure[children.name]["offset"] = children.offset
        structure[children.name]["opacity"] = children.opacity

    return structure


if __name__ == "__main__":
    psd = PSDImage.open("sample.psd")
    structure = {}
    structure = extract_structure(psd)
    print(structure)
