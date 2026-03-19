let currentFileId = null;
let eventSource = null;

const uploadSection = document.getElementById('uploadSection');
const progressSection = document.getElementById('progressSection');
const completeSection = document.getElementById('completeSection');
const errorSection = document.getElementById('errorSection');

const fileInput = document.getElementById('fileInput');
const uploadButton = document.getElementById('uploadButton');
const progressBar = document.getElementById('progressBar');
const progressText = document.getElementById('progressText');
const progressPercentage = document.getElementById('progressPercentage');
const statusDetails = document.getElementById('statusDetails');
const downloadButton = document.getElementById('downloadButton');
const newUploadButton = document.getElementById('newUploadButton');
const retryButton = document.getElementById('retryButton');
const errorMessage = document.getElementById('errorMessage');

function showSection(section) {
    uploadSection.style.display = 'none';
    progressSection.style.display = 'none';
    completeSection.style.display = 'none';
    errorSection.style.display = 'none';
    section.style.display = 'block';
}

function showError(message) {
    errorMessage.textContent = message;
    showSection(errorSection);
}

function resetUI() {
    fileInput.value = '';
    currentFileId = null;
    if (eventSource) {
        eventSource.close();
        eventSource = null;
    }
    showSection(uploadSection);
}

uploadButton.addEventListener('click', async () => {
    const file = fileInput.files[0];

    if (!file) {
        alert('Please select a file first');
        return;
    }

    const allowedTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'];
    if (!allowedTypes.includes(file.type) && !file.name.match(/\.(pdf|docx|txt)$/i)) {
        alert('Please select a PDF, DOCX, or TXT file');
        return;
    }

    uploadButton.disabled = true;
    uploadButton.textContent = 'Uploading...';

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const data = await response.json();
        currentFileId = data.file_id;

        showSection(progressSection);
        startProgressStream(currentFileId);

    } catch (error) {
        console.error('Upload error:', error);
        showError(error.message || 'Failed to upload file');
        uploadButton.disabled = false;
        uploadButton.textContent = 'Upload and Process';
    }
});

function startProgressStream(fileId) {
    eventSource = new EventSource(`/progress/${fileId}`);

    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);

            if (data.error) {
                showError(data.error);
                eventSource.close();
                return;
            }

            if (data.progress !== undefined) {
                progressBar.style.width = `${data.progress}%`;
                progressPercentage.textContent = `${data.progress}%`;
            }

            if (data.message) {
                progressText.textContent = data.message;
            }

            if (data.status === 'processing' && data.current_chunk && data.total_chunks) {
                statusDetails.textContent = `Processing chunk ${data.current_chunk} of ${data.total_chunks}`;
            } else if (data.status === 'chunking_complete' && data.total_chunks) {
                statusDetails.textContent = `Document split into ${data.total_chunks} chunks`;
            } else {
                statusDetails.textContent = '';
            }

            if (data.status === 'complete') {
                eventSource.close();
                showSection(completeSection);
            }

        } catch (error) {
            console.error('Error parsing progress event:', error);
        }
    };

    eventSource.onerror = (error) => {
        console.error('EventSource error:', error);
        eventSource.close();
        showError('Connection lost. Please try again.');
    };
}

downloadButton.addEventListener('click', () => {
    if (currentFileId) {
        window.location.href = `/download/${currentFileId}`;
    }
});

newUploadButton.addEventListener('click', () => {
    resetUI();
});

retryButton.addEventListener('click', () => {
    resetUI();
});
