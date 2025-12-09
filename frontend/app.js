document.addEventListener('DOMContentLoaded', () => {
    // 'api' est le nom du service que nous donnerons à l'API dans le docker-compose.yml
    const apiBaseUrl = 'http://api:5000'; 

    const statusMessage = document.getElementById('status-message');
    const itemsList = document.getElementById('items-list');

    // 1. Vérification du statut de l'API
    fetch(`${apiBaseUrl}/status`)
        .then(response => {
            if (response.ok) {
                return response.json();
            }
            throw new Error('API non disponible ou erreur de service');
        })
        .then(data => {
            statusMessage.textContent = `OK - DB: ${data.db_status}`;
            statusMessage.style.color = 'green';
            // Si le statut est OK, on récupère les items
            fetchItems();
        })
        .catch(error => {
            console.error('Erreur de statut API:', error);
            statusMessage.textContent = `ERREUR : ${error.message}`;
            statusMessage.style.color = 'red';
        });

    // 2. Récupération des items
    function fetchItems() {
        fetch(`${apiBaseUrl}/items`)
            .then(response => response.json())
            .then(data => {
                itemsList.innerHTML = ''; // Nettoie la liste
                if (Array.isArray(data) && data.length > 0) {
                    data.forEach(item => {
                        const li = document.createElement('li');
                        li.textContent = `ID: ${item.id} - Nom: ${item.name}`;
                        itemsList.appendChild(li);
                    });
                } else if (data.error) {
                     itemsList.innerHTML = `<li>Erreur de l'API: ${data.error}</li>`;
                } else {
                    itemsList.innerHTML = '<li>Aucun item trouvé en base de données.</li>';
                }
            })
            .catch(error => {
                console.error('Erreur lors de la récupération des items:', error);
                itemsList.innerHTML = `<li>Erreur réseau lors de l'appel API.</li>`;
            });
    }
});