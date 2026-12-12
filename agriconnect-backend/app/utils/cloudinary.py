import cloudinary
import cloudinary.uploader
from fastapi import UploadFile, HTTPException, status
from app.config import settings


def init_cloudinary():
    """Initialize Cloudinary SDK with credentials from settings."""
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


async def upload_image(
    file: UploadFile,
    folder: str = "agriconnect",
    public_id: str = None,
) -> str:
    """
    Upload an image file to Cloudinary.
    Returns the secure URL of the uploaded image.
    
    Args:
        file: FastAPI UploadFile object
        folder: Cloudinary folder path (e.g., 'agriconnect/products')
        public_id: Optional custom public ID for the image
    
    Returns:
        str: Secure HTTPS URL of the uploaded image
    """
    if not settings.CLOUDINARY_API_KEY:
        # Development fallback: return placeholder URL
        return f"https://placehold.co/400x300/2E7D32/white?text={file.filename}"

    allowed_types = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}",
        )

    # Max 5 MB
    max_size = 5 * 1024 * 1024
    contents = await file.read()
    if len(contents) > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image size must not exceed 5 MB",
        )

    try:
        import io
        upload_params = {
            "folder": folder,
            "resource_type": "image",
            "transformation": [
                {"width": 800, "height": 800, "crop": "limit"},
                {"quality": "auto:good"},
                {"format": "webp"},
            ],
        }
        if public_id:
            upload_params["public_id"] = public_id

        result = cloudinary.uploader.upload(io.BytesIO(contents), **upload_params)
        return result["secure_url"]
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image upload failed: {str(exc)}",
        ) from exc


async def delete_image(public_id: str) -> bool:
    """Delete an image from Cloudinary by its public ID."""
    try:
        cloudinary.uploader.destroy(public_id)
        return True
    except Exception:
        return False
