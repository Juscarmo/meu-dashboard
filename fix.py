import sys

with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = lines[:440]
new_content = """    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        // Define a data atual
        const today = new Date();
        const options = { day: 'numeric', month: 'long', year: 'numeric' };
        document.getElementById('date-text').innerText = today.toLocaleDateString('pt-BR', options);

        // --- CHART JS ---
        const ctx = document.getElementById('emailsChart').getContext('2d');

        // Criar um gradiente com a cor de destaque (roxo para azulado)
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(168, 85, 247, 0.8)'); // Roxo do tema
        gradient.addColorStop(1, 'rgba(59, 130, 246, 0.1)'); // Azul claro transparente

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'],
                datasets: [{
                    label: 'E-mails recebidos',
                    data: [12, 5, 8, 20, 3, 15, 9],
                    backgroundColor: gradient,
                    borderColor: 'rgba(168, 85, 247, 1)',
                    borderWidth: 1,
                    borderRadius: 6,
                    barPercentage: 0.5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(30, 41, 59, 0.95)',
                        titleColor: '#f8fafc',
                        bodyColor: '#f8fafc',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1,
                        padding: 12,
                        cornerRadius: 12,
                        displayColors: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#94a3b8',
                            font: {
                                family: "'Outfit', sans-serif"
                            },
                            stepSize: 5
                        }
                    },
                    x: {
                        grid: {
                            display: false,
                            drawBorder: false
                        },
                        ticks: {
                            color: '#94a3b8',
                            font: {
                                family: "'Outfit', sans-serif"
                            }
                        }
                    }
                }
            }
        });

        // --- Lógica do Google Sign-In ---
        const CLIENT_ID = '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';
        const SCOPES = 'https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/calendar.readonly';

        let tokenClient;
        let gapiInited = false;
        let gisInited = false;

        function gapiLoaded() {
            gapi.load('client', initializeGapiClient);
        }

        async function initializeGapiClient() {
            await gapi.client.init({});
            await gapi.client.load('https://www.googleapis.com/discovery/v1/apis/gmail/v1/rest');
            await gapi.client.load('https://www.googleapis.com/discovery/v1/apis/calendar/v3/rest');
            gapiInited = true;
            maybeEnableButtons();
        }

        function gisLoaded() {
            tokenClient = google.accounts.oauth2.initTokenClient({
                client_id: CLIENT_ID,
                scope: SCOPES,
                callback: '', // definido no clique
            });
            gisInited = true;
            maybeEnableButtons();
        }

        function maybeEnableButtons() {
            if (gapiInited && gisInited) {
                document.getElementById('authorize_button').style.display = 'inline-flex';
            }
        }

        function handleAuthClick() {
            tokenClient.callback = async (resp) => {
                if (resp.error !== undefined) {
                    throw (resp);
                }
                document.getElementById('authorize_button').style.display = 'none';
                document.getElementById('signout_button').style.display = 'inline-flex';
                await fetchData();
            };

            if (gapi.client.getToken() === null) {
                tokenClient.requestAccessToken({prompt: 'consent'});
            } else {
                tokenClient.requestAccessToken({prompt: ''});
            }
        }

        function handleSignoutClick() {
            const token = gapi.client.getToken();
            if (token !== null) {
                google.accounts.oauth2.revoke(token.access_token);
                gapi.client.setToken('');
                document.getElementById('authorize_button').style.display = 'inline-flex';
                document.getElementById('signout_button').style.display = 'none';
                
                // Limpar dados
                document.getElementById('emails-count').innerText = '-';
                document.getElementById('meetings-count').innerText = '-';
                document.getElementById('agenda-list').innerHTML = `
                    <div class="agenda-item" style="justify-content: center; opacity: 0.5;">
                        Faça login com o Google para ver sua agenda
                    </div>`;
            }
        }

        async function fetchData() {
            try {
                // 1. Buscar emails não lidos
                const gmailResponse = await gapi.client.gmail.users.messages.list({
                    'userId': 'me',
                    'q': 'is:unread in:inbox'
                });
                const messages = gmailResponse.result.messages;
                const unreadCount = messages ? messages.length : 0;
                document.getElementById('emails-count').innerText = unreadCount;

                // 2. Buscar Eventos do Calendário para hoje
                const startOfDay = new Date();
                startOfDay.setHours(0, 0, 0, 0);
                const endOfDay = new Date();
                endOfDay.setHours(23, 59, 59, 999);

                const calendarResponse = await gapi.client.calendar.events.list({
                    'calendarId': 'primary',
                    'timeMin': startOfDay.toISOString(),
                    'timeMax': endOfDay.toISOString(),
                    'showDeleted': false,
                    'singleEvents': true,
                    'maxResults': 10,
                    'orderBy': 'startTime'
                });

                const events = calendarResponse.result.items || [];
                document.getElementById('meetings-count').innerText = events.length;

                const agendaList = document.getElementById('agenda-list');
                agendaList.innerHTML = ''; 

                if (events.length > 0) {
                    events.forEach(event => {
                        const start = event.start.dateTime || event.start.date;
                        const startDate = new Date(start);
                        
                        let timeString = 'Dia todo';
                        if (event.start.dateTime) {
                            timeString = startDate.toLocaleTimeString('pt-BR', {hour: '2-digit', minute:'2-digit'});
                        }
                        
                        let duration = "O dia todo";
                        if (event.end && event.end.dateTime && event.start.dateTime) {
                            const end = new Date(event.end.dateTime);
                            const diffMs = end - startDate;
                            const diffMins = Math.round(diffMs / 60000);
                            if (diffMins >= 60) {
                                const hours = Math.floor(diffMins / 60);
                                const mins = diffMins % 60;
                                duration = `${hours}h${mins > 0 ? ` ${mins}m` : ''}`;
                            } else {
                                duration = `${diffMins} min`;
                            }
                        }

                        const title = event.summary || "Sem título";

                        const itemHtml = `
                        <div class="agenda-item">
                            <div class="agenda-time">${timeString}</div>
                            <div class="agenda-details">
                                <div class="agenda-title">${title}</div>
                                <div class="agenda-duration">${duration}</div>
                            </div>
                        </div>`;
                        agendaList.innerHTML += itemHtml;
                    });
                } else {
                    agendaList.innerHTML = '<div class="agenda-item" style="justify-content: center; opacity: 0.8;">Nenhum evento hoje 🎉</div>';
                }
            } catch (err) {
                console.error("Erro ao buscar dados", err);
                alert("Houve um erro ao buscar os dados do Google. Verifique o console.");
            }
        }
    </script>
    <script async defer src="https://accounts.google.com/gsi/client" onload="gisLoaded()"></script>
    <script async defer src="https://apis.google.com/js/api.js" onload="gapiLoaded()"></script>
</body>
</html>"""
new_lines.append(new_content)
with open('index.html', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)
