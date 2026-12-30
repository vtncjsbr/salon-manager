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
        type: "bar",
        data: {
            labels: dias,
            datasets: [{
                label: "Quantidade de Cortes",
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

const canvasValores = document.getElementById("grafico-valores")

async function carregarGraficoValores() {
    const resposta = await fetch(canvasValores.dataset.url);
    const json = await resposta.json();

    const valores = json.dados.map(item =>
        new Date(item.dia).toLocaleDateString("pt-BR", {
            weekday: "long",
            timeZone: "UTC"
        })
    );

    const totais = json.dados.map(item => item.total);

    new Chart(canvasValores, {
        type: "bar",
        data: {
            labels: valores,
            datasets: [{
                label: "Valores em Reais",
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

carregarGraficoValores()