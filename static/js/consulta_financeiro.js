const form = document.getElementById("form-resumo");

form.addEventListener("submit", async (evento) => {

    evento.preventDefault();

    const parametros = new URLSearchParams(new FormData(form));

    const resposta = await fetch(`${form.dataset.url}?${parametros}`);

    const dados = await resposta.json();

    const formato = { minimumFractionDigits: 2, maximumFractionDigits: 2 };

    document.getElementById("valor-receita").textContent =
        Number(dados.receita).toLocaleString("pt-BR", formato);

    document.getElementById("valor-despesa").textContent =
        Number(dados.despesa).toLocaleString("pt-BR", formato);
});