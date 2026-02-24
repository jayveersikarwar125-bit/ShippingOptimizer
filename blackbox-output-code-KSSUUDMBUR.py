def resize_for_platform(img, platform):
    if platform == "amazon":
        # Amazon prefers 1000x1000 or 500x500
        img = img.resize((1000, 1000), Image.Resampling.LANCZOS)
    elif platform == "instagram":
        # Instagram prefers 1080x1080
        img = img.resize((1080, 1080), Image.Resampling.LANCZOS)
    return img