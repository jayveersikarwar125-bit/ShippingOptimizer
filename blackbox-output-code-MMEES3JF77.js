document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const processBtn = document.getElementById('process-btn');
    const loading = document.getElementById('loading');
    const results = document.getElementById('results');
    const gallery = document.getElementById('gallery');

    let selectedFile = null;

    // Drag and Drop Events
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#FF6F61';
        dropZone.style.background = '#fff5f4';
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.style.borderColor = '#ddd';
        dropZone.style.background = '#fff';
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.style.borderColor = '#ddd';
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    function handleFile(file) {
        if (!file.type.startsWith('image/')) {
            alert('Please upload an image file.');
            return;
        }
        selectedFile = file;
        dropZone.innerHTML = `
            <i class="fas fa-check-circle" style="color: green; font-size: 3rem;"></i>
            <p style="color: green; font-weight: bold;">${file.name} Selected</p>
        `;
        processBtn.disabled = false;
    }

    // Process Button Click
    processBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('category', document.getElementById('category').value);

        processBtn.classList.add('hidden');
        loading.classList.remove('hidden');
        results.classList.add('hidden');

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                displayImages(data.images);
            } else {
                alert('Error: ' + data.error);
                loading.classList.add('hidden');
                processBtn.classList.remove('hidden');
            }
        } catch (error) {
            console.error(error);
            alert('An error occurred while processing.');
            loading.classList.add('hidden');
            processBtn.classList.remove('hidden');
        }
    });

    function displayImages(images) {
        gallery.innerHTML = '';
        images.forEach(imgName => {
            const imgContainer = document.createElement('div');
            imgContainer.className = 'img-card';
            
            const img = document.createElement('img');
            img.src = `/static/generated/${imgName}`;
            img.alt = 'Optimized Product Image';

            const downloadLink = document.createElement('a');
            downloadLink.href = `/static/generated/${imgName}`;
            downloadLink.download = imgName;
            downloadLink.innerHTML = '<i class="fas fa-download"></i> Download';
            downloadLink.className = 'download-btn';

            imgContainer.appendChild(img);
            imgContainer.appendChild(downloadLink);
            gallery.appendChild(imgContainer);
        });

        loading.classList.add('hidden');
        results.classList.remove('hidden');
    }
});

function downloadAll() {
    // Simple download trigger for all images
    const links = document.querySelectorAll('.download-btn');
    links.forEach((link, index) => {
        setTimeout(() => {
            link.click();
        }, index * 200); // Stagger downloads
    });
}