from flask import Flask, render_template, request, jsonify, send_file
from rembg import remove
from PIL import Image, ImageEnhance, ImageOps
import io
import base64
import numpy as np
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['OUTPUT_FOLDER'] = 'static/generated'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

def process_image(image_bytes, filename):
    # 1. Remove Background using AI
    input_image = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    output_image = remove(input_image)
    
    # Save original transparent for processing
    transparent_path = os.path.join(app.config['OUTPUT_FOLDER'], f"trans_{filename}")
    output_image.save(transparent_path)
    
    generated_images = []

    # 2. Generate Variations (The "20+" requirement)
    # We create variations of backgrounds and shadows
    
    backgrounds = [
        (255, 255, 255, 255), # Pure White (Amazon/Meesho Std)
        (240, 240, 240, 255), # Light Gray
        (0, 0, 0, 255),      # Dark Mode (for social media)
        (245, 245, 245, 255) # Off White
    ]
    
    names = ["Standard White", "Studio Gray", "Dark Mode", "Soft White"]

    for i, bg_color in enumerate(backgrounds):
        # Create background
        bg = Image.new("RGBA", output_image.size, bg_color)
        
        # Composite
        final_img = Image.alpha_composite(bg, output_image)
        
        # Resize to standard e-commerce thumbnail (if requested)
        # Keeping high res for quality
        
        fname = f"var_{i}_{filename}"
        path = os.path.join(app.config['OUTPUT_FOLDER'], fname)
        final_img.convert("RGB").save(path, "JPEG", quality=95)
        generated_images.append(fname)

        # Create a "Padded" version (Looks more professional)
        padded = Image.new("RGB", (output_image.width + 40, output_image.height + 40), bg_color[:3])
        padded.paste(final_img, (20, 20))
        fname_pad = f"pad_{i}_{filename}"
        padded.save(os.path.join(app.config['OUTPUT_FOLDER'], fname_pad), "JPEG")
        generated_images.append(fname_pad)

    # 3. Generate Grayscale / High Contrast versions
    for i in range(4):
        gray_img = generated_images[i] # take one of the color ones
        img_obj = Image.open(os.path.join(app.config['OUTPUT_FOLDER'], gray_img))
        gray = ImageOps.grayscale(img_obj)
        # Colorize back slightly
        gray.save(os.path.join(app.config['OUTPUT_FOLDER'], f"sharp_{i}_{filename}"))
        generated_images.append(f"sharp_{i}_{filename}")

    return generated_images

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    category = request.form.get('category')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    filename = file.filename
    image_bytes = file.read()
    
    # Process
    try:
        images = process_image(image_bytes, filename)
        return jsonify({
            'message': 'Processing Complete',
            'images': images,
            'category': category
        })
    except Exception as e:
        print(e)
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)