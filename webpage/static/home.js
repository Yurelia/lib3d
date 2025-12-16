document.addEventListener("DOMContentLoaded", async function () {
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
});

function toggleKeywords() {
    const dropdownOptions = document.getElementById('key-options');
    dropdownOptions.style.display = dropdownOptions.style.display === 'block' ? 'none' : 'block';
}

function toggleOption(event) {
    const labelElement = event.target;
    labelElement.classList.toggle('selected');
    updateDropdownText();
}

function updateDropdownText() {
    const selectedLabelsCount = document.querySelectorAll('#key-options .selected').length;
    const keyMsg = document.getElementById('key-msg');

    keyMsg.textContent = `Selected ${selectedLabelsCount}`;
}

async function searchAll() {
    const searchQuery = document.getElementById('search-bar').value;
    const selectedLabels = Array.from(document.querySelectorAll('#key-options .selected'))
        .map(option => option.getAttribute('data-id'));

            const data = {
                search_query: searchQuery,
                selected_labels: selectedLabels
            };

            const response = await fetch('/r/search_all', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            const result = await response.json();

            let tableHTML = '';
            result.forEach(row => {
                const id = Object.values(row)[0];
                tableHTML += "<tr>";
                Object.values(row).forEach(cell => {
                    tableHTML += "<td>"+cell+"</td>";
                });
                tableHTML += `<td><a href="#" onclick="deleteModel('${id}')">delete</a></td></tr>`;
            });
            document.getElementById("ttbody").innerHTML = tableHTML;
        }

function deleteModel(uuid) {
    const data = {
        id: uuid,
    };

    const response = fetch('/r/delete', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });

    searchAll();
}