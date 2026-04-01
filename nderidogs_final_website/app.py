# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from datetime import datetime
import os
import glob

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'nderi-kennels-secret-key-2024')
app.config['UPLOAD_FOLDER'] = os.path.dirname(os.path.abspath(__file__))

# Mock data for demonstration (will be replaced with database in production)
INQUIRIES = []

# Supported image extensions
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}

def get_images_from_root():
    """Get all image files from the static/images folder or root"""
    # First check static/images folder
    static_images = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images')
    image_files = []

    # Check static/images folder
    if os.path.exists(static_images):
        for file in os.listdir(static_images):
            file_path = os.path.join(static_images, file)
            if os.path.isfile(file_path):
                ext = os.path.splitext(file)[1].lower()
                if ext in ALLOWED_EXTENSIONS:
                    image_files.append({
                        'filename': file,
                        'path': f'static/images/{file}',
                        'size': os.path.getsize(file_path),
                        'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d')
                    })

    # Also check root directory for images
    root_dir = os.path.dirname(os.path.abspath(__file__))
    for file in os.listdir(root_dir):
        file_path = os.path.join(root_dir, file)
        if os.path.isfile(file_path):
            ext = os.path.splitext(file)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                image_files.append({
                    'filename': file,
                    'path': file,
                    'size': os.path.getsize(file_path),
                    'modified': datetime.fromtimestamp(os.path.getmtime(file_path)).strftime('%Y-%m-%d')
                })

    # Sort by modified date (newest first)
    image_files.sort(key=lambda x: x['modified'], reverse=True)
    return image_files

@app.route('/')
def index():
    """Homepage with hero section and featured services"""
    return render_template('index.html', year=datetime.now().year)

@app.route('/ratecard')
def ratecard():
    """Ratecard page with all pricing and services"""
    return render_template('ratecard.html', year=datetime.now().year)

@app.route('/services')
def services():
    """Detailed services page"""
    return render_template('services.html', year=datetime.now().year)

@app.route('/training')
def training():
    """Training programs page"""
    return render_template('training.html', year=datetime.now().year)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page with form submission"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        service = request.form.get('service')
        message = request.form.get('message')

        inquiry = {
            'name': name,
            'email': email,
            'phone': phone,
            'service': service,
            'message': message,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        INQUIRIES.append(inquiry)

        flash('Thank you for your inquiry! We will get back to you within 24 hours.', 'success')
        return redirect(url_for('contact'))

    return render_template('contact.html', year=datetime.now().year)

@app.route('/gallery')
def gallery():
    """Gallery page with images"""
    images = get_images_from_root()
    return render_template('gallery.html', images=images, year=datetime.now().year)

@app.route('/about')
def about():
    """About page with company history"""
    return render_template('about.html', year=datetime.now().year)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve files from root or static/images"""
    # Check if file exists in static/images first
    static_path = os.path.join(app.static_folder, 'images', filename)
    if os.path.exists(static_path):
        return send_from_directory(os.path.join(app.static_folder, 'images'), filename)
    # Otherwise serve from root
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/inquiries', methods=['GET'])
def get_inquiries():
    """API endpoint for inquiries (admin use)"""
    return jsonify(INQUIRIES)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
