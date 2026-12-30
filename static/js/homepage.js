const canvas = document.getElementById("grafico-semana");

async function carregarGrafico() {
    const resposta = await fetch(canvas.dataset.url);
    const json = await resposta.json();

    const dias = json.dados.map(item =>
        new Date(item.dia).toLocaleDateString("pt-BR", {
            weekday: "long",
            timeZone: "UTC"
        })
    );

    const totais = json.dados.map(item => item.total);

    new Chart(canvas, {
        type: "pie",
        data: {
            labels: dias,
            datasets: [{
                label: "Cortes",
                data: totais
            }]
        },
        options: {
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}

carregarGrafico();