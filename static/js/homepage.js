async function carregarGrafico(idCanvas, legenda) {
    const canvas = document.getElementById(idCanvas);
    const resposta = await fetch(canvas.dataset.url);
    const json = await resposta.json();

    const dias = json.dados.map(item =>
        new Date(item.dia).toLocaleDateString("pt-BR", {
            weekday: "long",
            timeZone: "UTC"
        })
    );

    const totais = json.dados.map(item => Number(item.total));

    new Chart(canvas, {
        type: "bar",
        data: {
            labels: dias,
            datasets: [{ label: legenda, data: totais }]
        },
        options: {
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 }
                }
            }
        }
    });
}

carregarGrafico("grafico-semana", "Quantidade de Cortes");
carregarGrafico("grafico-valores", "Valores em Reais");