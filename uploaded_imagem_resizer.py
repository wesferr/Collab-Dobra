import PIL.Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile

def resize_uploaded_image(file, width: int, height: int) -> InMemoryUploadedFile:

    """
    Resize an uploaded image and return a new InMemoryUploadedFile.
    """
    
    with PIL.Image.open(file) as initial_image:
        resized_image = initial_image.resize((width, height))
        file_format = initial_image.format
    
    resized_image_file = BytesIO()
    resized_image.save(resized_image_file, file_format)
    resized_image_file.seek(0)

    return  InMemoryUploadedFile(
                file=resized_image_file,
                field_name=None,
                name=file.name,
                content_type=file.content_type,
                size=resized_image_file.getbuffer().nbytes,
                charset=file.charset,
                content_type_extra=file.content_type_extra
            )