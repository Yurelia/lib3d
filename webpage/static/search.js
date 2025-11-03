
async function initq() {
    const response = await fetch('/r/get_labels');
    const labels = await response.json();
    const dropdownOptions = document.getElementById('dropdown-options');

    labels.forEach(label => {
        const labelElement = document.createElement('label');
        labelElement.textContent = label.text;
        labelElement.setAttribute('data-id', label.id);
        labelElement.addEventListener('click', toggleOption);

        dropdownOptions.appendChild(labelElement);
    });
};

        // Toggle the visibility of the dropdoropdownwn
        function toggleDropdown() {
            const dropdownOptions = document.getElementById('dropdown-options');
            dropdownOptions.style.display = dropdownOptions.style.display === 'block' ? 'none' : 'block';
        }

        // Toggle selection of each option when clicked
        function toggleOption(event) {
            const labelElement = event.target;
            labelElement.classList.toggle('selected');
            updateDropdownText();  // Update the text after selection change
        }

        // Update the text inside the dropdown based on the number of selected labels
        function updateDropdownText() {
            const selectedLabelsCount = document.querySelectorAll('.dropdown-options .selected').length;
            const dropdown = document.getElementById('dropdown');

            if (selectedLabelsCount === 0) {
                dropdown.textContent = 'Select Labels';  // Default text when no labels are selected
            } else {
                dropdown.textContent = `Selected ${selectedLabelsCount} label${selectedLabelsCount > 1 ? 's' : ''}`;
            }
        }

        // Perform the search and send the selected labels to Flask
        async function performSearch() {
            const searchQuery = document.getElementById('search-bar').value;

            // Get selected labels (those with the "selected" class)
            const selectedLabels = Array.from(document.querySelectorAll('.dropdown-options .selected'))
                .map(option => option.getAttribute('data-id'));


            /*if (selectedLabels.length === 0) {
                selectedLabels = Array.from(document.querySelectorAll('.dropdown-options .unselected'))
                .map(option => option.getAttribute('data-id'));
            }*/

            const data = {
                search_query: searchQuery,
                selected_labels: selectedLabels
            };

            const response = await fetch('/r/search_models', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            let tableHTML = "";
            result.forEach(row => {
                tableHTML += "<tr>";
                Object.values(row).forEach(cell => {
                    tableHTML += "<td>"+cell+"</td>";
                });
                tableHTML += "<td>modify     delete</td></tr>";
            });
            document.getElementById("mtbody").innerHTML = tableHTML;
        }