import os
import cloudinary
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Read Cloudinary credentials
cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
api_key = os.getenv("CLOUDINARY_API_KEY")
api_secret = os.getenv("CLOUDINARY_API_SECRET")

# Validate credentials
if not all([cloud_name, api_key, api_secret]):
    raise ValueError("Cloudinary credentials are missing from .env")

# Configure Cloudinary
cloudinary.config(
    cloud_name=cloud_name,
    api_key=api_key,
    api_secret=api_secret,
    secure=True
)

print("Cloudinary configuration loaded successfully!")
print("Cloud Name:", cloudinary.config().cloud_name)
