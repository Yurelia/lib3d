document.addEventListener("DOMContentLoaded", function () {
    getKeywords();
});

async function getKeywords() {
    const response = await fetch('/r/get_labels');
    const options = await response.json();

    const keyOptions = document.getElementById('key-options');
    keyOptions.innerHTML = '';
    options.forEach(option => {
        const label = document.createElement('label');
        label.textContent = option.text;
        label.setAttribute('data-id', option.id);
        label.addEventListener('click', toggleOption);
        keyOptions.appendChild(label);
    });
}

function toggleKeywords() {
    const keyOptions = document.getElementById('key-options');
    keyOptions.style.display = keyOptions.style.display === 'block' ? 'none' : 'block';
}

function addKeywords() {
    const newKey = document.getElementById('keywords').value.trim();
    if (newKey != '') {
        const keyOptions = document.getElementById('key-options');
        const label = document.createElement('label');
        label.textContent = newKey;
        label.setAttribute('data-id', 0);
        label.addEventListener('click', toggleOption);
        keyOptions.appendChild(label);
    }
    document.getElementById('keywords').value = '';
}

function toggleOption(event) {
    event.target.classList.toggle('selected');
    const count = document.querySelectorAll('#key-options .selected').length;
    document.getElementById('keywords').setAttribute('placeholder', `Selected ${count}`);
}

async function uploadModel() {
    const selectedOptions = Array.from(document.querySelectorAll('#key-options .selected'))
        .map(option => ({id: option.getAttribute('data-id'), text: option.textContent}));
    const metaData = {
        name: document.getElementById('name').value,
        description: document.getElementById('desc').value,
        keywords: JSON.stringify(selectedOptions),
        creator: document.getElementById('creator').value,
        license: document.getElementById('license').value,
    };
    
    const formData = new FormData();
    formData.append('meta', JSON.stringify(metaData));
    formData.append('file', document.getElementById('file').files[0]);

    const response = await fetch('/r/upload_models', {
        method: 'POST',
        body: formData
    });
    document.getElementById('upload-msg').textContent = await response.text();
    getKeywords();
}