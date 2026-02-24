# Add this function to crop the image tightly around the product
def crop_to_product(image):
    # Get the bounding box of the non-transparent pixels
    bbox = image.getbbox()
    if bbox:
        return image.crop(bbox)
    return image