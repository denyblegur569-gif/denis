const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const controlsPanel = document.getElementById('controls');
const statusIndicator = document.getElementById('status-indicator');

const imgOriginal = document.getElementById('img-original');
const imgProcessed = document.getElementById('img-processed');
const loadingSpinner = document.getElementById('loading-spinner');

const metaOrigDim = document.getElementById('meta-orig-dim');
const metaProcDim = document.getElementById('meta-proc-dim');
const metaTime = document.getElementById('meta-time');

let currentBase64 = null;
let debounceTimer = null;

// Controls
const sliders = ['scale-x', 'scale-y', 'translate-x', 'translate-y', 'rotation'];
const interpolation = document.getElementById('interpolation');
const keepEntire = document.getElementById('keep-entire');

// File Upload Handlers
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('border-blue-500', 'bg-blue-500/10');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('border-blue-500', 'bg-blue-500/10');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-blue-500', 'bg-blue-500/10');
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
        alert('Please upload a valid image file.');
        return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
        currentBase64 = e.target.result;
        imgOriginal.src = currentBase64;
        imgOriginal.onload = () => {
            metaOrigDim.textContent = `${imgOriginal.naturalWidth}x${imgOriginal.naturalHeight}`;
            imgOriginal.classList.remove('opacity-0');
        };
        
        // Enable controls
        controlsPanel.style.opacity = '1';
        controlsPanel.style.pointerEvents = 'auto';
        
        // Reset controls
        sliders.forEach(id => {
            const input = document.getElementById(id);
            const defaultVal = (id.startsWith('scale')) ? 1.0 : 0;
            input.value = defaultVal;
            document.getElementById(`${id}-val`).textContent = defaultVal;
        });
        
        processImage();
    };
    reader.readAsDataURL(file);
}

// Sliders and Inputs handlers
sliders.forEach(id => {
    const el = document.getElementById(id);
    el.addEventListener('input', (e) => {
        document.getElementById(`${id}-val`).textContent = e.target.value;
        triggerProcess();
    });
});

interpolation.addEventListener('change', triggerProcess);
keepEntire.addEventListener('change', triggerProcess);

window.resetSlider = function(id, val) {
    document.getElementById(id).value = val;
    document.getElementById(`${id}-val`).textContent = val;
    triggerProcess();
};

function triggerProcess() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(processImage, 150); // 150ms debounce for smoother UI
}

async function processImage() {
    if (!currentBase64) return;
    
    loadingSpinner.classList.remove('hidden');
    statusIndicator.textContent = 'Processing...';
    statusIndicator.classList.add('text-blue-400');
    statusIndicator.classList.remove('text-gray-400');

    const payload = {
        image: currentBase64,
        scale_x: parseFloat(document.getElementById('scale-x').value),
        scale_y: parseFloat(document.getElementById('scale-y').value),
        translate_x: parseFloat(document.getElementById('translate-x').value),
        translate_y: parseFloat(document.getElementById('translate-y').value),
        rotation: parseFloat(document.getElementById('rotation').value),
        interpolation: interpolation.value,
        keep_entire_image: keepEntire.checked
    };

    try {
        const response = await fetch('http://127.0.0.1:8000/api/process', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        if (data.error) {
            console.error('Backend Error:', data.error);
            alert('Error from backend: ' + data.error);
        } else {
            imgProcessed.src = data.image;
            imgProcessed.onload = () => {
                imgProcessed.classList.remove('opacity-0');
            }
            metaProcDim.textContent = `${data.width}x${data.height}`;
            metaTime.textContent = `${data.time_ms}ms`;
        }
    } catch (error) {
        console.error('Fetch Error:', error);
        statusIndicator.textContent = 'Backend Error';
        statusIndicator.classList.replace('text-blue-400', 'text-red-400');
    } finally {
        loadingSpinner.classList.add('hidden');
        if (statusIndicator.textContent === 'Processing...') {
            statusIndicator.textContent = 'Ready';
            statusIndicator.classList.replace('text-blue-400', 'text-gray-400');
        }
    }
}
