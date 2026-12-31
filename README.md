# Gerenciador de Salão

Aplicação web para ajudar uma cabeleireira a gerenciar a agenda e o financeiro do salão.

## Objetivo

Hoje, para marcar um horário, o cliente precisa enviar uma mensagem no WhatsApp da cabeleireira. Torna-se um processo trabalhoso ter que ficar sempre checando o WhatsApp para verificar se existe alguém querendo os serviços dela.

O projeto busca resolver esse problema e reunir em um só lugar:

- As sessões marcadas;
- As receitas e despesas do salão;
- Dados da agenda e do financeiro salvos em banco de dados para a tomada de decisõess.

## Etapas do projeto

### Etapa 1: gestão manual (em andamento)

Os cortes, os gastos e as receitas são registrados manualmente pela própria cabeleireira.

- [ ] Modelagem do banco de dados (criar um audit log e uma tabela para o bot do WhatsApp)
- [X] ~~Cadastros pelo Django Admin~~
- [X] ~~Regras de negócio nas tabelas do banco de dados~~
- [X] ~~Tela de Homepage~~
- [ ] Tela de consulta de cortes
- [ ] Tela de agendamento de cortes
- [ ] Tela consulta financeira
- [ ] Tela de lançamento financeiro
- [ ] Tela de login (apenas a cabeleireira terá acesso ao site)
- [ ] Views dos apps

### Etapa 2: automação pelo WhatsApp (não iniciada)

Os clientes vão entrar em contato com o salão e marcar os cortes pelo WhatsApp, sem que a cabeleireira precise acompanhar o celular. Para ver a agenda, basta acessar o site.

- [ ] Decidir como fazer a automação do WhatsApp e qual tecnologia usar

## Deploy (planejado)

A ideia atual é hospedar a aplicação e o banco de dados na mesma instância EC2, atualizada a partir do GitHub por linha de comando, com backups periódicos do banco no Amazon S3.

## Tecnologias

| Área                      | Tecnologia             |
| -------------------------- | ---------------------- |
| Back-end                   | Python e Django 5.2    |
| Banco de dados             | PostgreSQL             |
| Front-end                  | HTML, CSS e JavaScript |
| Infraestrutura (planejada) | AWS EC2 e S3           |
| Versionamento              | Git e GitHub           |
