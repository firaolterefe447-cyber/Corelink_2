from PIL import Image, ImageOps
from io import BytesIO
from django.core.files.base import ContentFile
import os


# ENGINE A: FOR AVATARS (Square Crop)
def optimize_avatar(image_field, size=(1024, 1024)):
    """
    Ultra-Res Image Engine:
    - Forced 1024px density.
    - Lanczos Sharpness.
    - 95% Quality WebP.
    """
    if not image_field:
        return None

    img = Image.open(image_field)
    img = ImageOps.exif_transpose(img)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    img.thumbnail(size, Image.Resampling.LANCZOS)

    output = BytesIO()
    img.save(output, format='WebP', quality=95, method=6)
    output.seek(0)

    name = os.path.splitext(os.path.basename(image_field.name))[0]
    return ContentFile(output.read(), name=f"{name}.webp")
# ENGINE B: FOR PROJECTS/COVERS (Maintain Aspect Ratio)
def optimize_standard_image(image_field, max_size=(1200, 1200)):
    if not image_field: return None
    img = Image.open(image_field)
    img = ImageOps.exif_transpose(img)

    # Resize while keeping aspect ratio
    img.thumbnail(max_size, Image.Resampling.LANCZOS)

    output = BytesIO()
    img.save(output, format='WebP', quality=80, method=6)
    output.seek(0)
    return ContentFile(output.read(), name=f"{os.path.splitext(image_field.name)[0]}.webp")