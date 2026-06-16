# API de Produtos — FastAPI + PostgreSQL + Pytest

API REST para gerenciamento de produtos de e-commerce, com testes automatizados contra banco PostgreSQL real via Docker.

## Pré-requisitos

- Docker e Docker Compose instalados
- Python 3.11+

## Como subir o banco de teste

```bash
docker-compose up -d db_test
```

Aguarde o container ficar `healthy`:

```bash
docker ps  # coluna STATUS deve mostrar "(healthy)"
```

## Como executar os testes

```bash
# Instalar dependências
pip install -r requirements.txt

# Rodar os testes com cobertura
docker-compose up -d db_test && pytest --cov=main -v
```

## Saída esperada do pytest

```
================================= test session starts ==================================
platform linux -- Python 3.11.x, pytest-8.3.3
collected 17 items

tests/test_produtos.py::test_listar_produtos_banco_vazio PASSED               [  5%]
tests/test_produtos.py::test_criar_produto_persistencia PASSED                [ 11%]
tests/test_produtos.py::test_criar_produto_aparece_na_listagem PASSED         [ 17%]
tests/test_produtos.py::test_buscar_produto_por_id PASSED                     [ 23%]
tests/test_produtos.py::test_buscar_produto_inexistente PASSED                [ 29%]
tests/test_produtos.py::test_deletar_produto PASSED                           [ 35%]
tests/test_produtos.py::test_deletar_produto_confirma_remocao PASSED          [ 41%]
tests/test_produtos.py::test_deletar_produto_inexistente PASSED               [ 47%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload0] PASSED  [ 52%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload1] PASSED  [ 58%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload2] PASSED  [ 64%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload3] PASSED  [ 70%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload4] PASSED  [ 76%]
tests/test_produtos.py::test_criar_produto_payload_invalido[payload5] PASSED  [ 82%]
tests/test_produtos.py::test_banco_isolado_entre_testes PASSED                [ 88%]
tests/test_produtos.py::test_listar_multiplos_produtos PASSED                 [ 94%]
tests/test_produtos.py::test_valores_padrao_produto PASSED                    [100%]

---------- coverage: platform linux, python 3.11 ----------
Name      Stmts   Miss  Branch  BranchPart  Cover
----------------------------------------------------------
main.py      46      1       6           1    97%
----------------------------------------------------------
================================= 17 passed in 3.42s ===================================
```

## Como o isolamento entre testes funciona

Cada teste recebe uma fixture `client` com escopo `function`. Isso significa que, para cada função de teste:

1. **`Base.metadata.create_all`** cria todas as tabelas do zero no banco de teste
2. **`app.dependency_overrides[get_db]`** substitui a sessão real pela sessão apontando ao banco de teste (porta 5433)
3. **`yield`** entrega o `TestClient` para o teste rodar
4. **`Base.metadata.drop_all`** destrói todas as tabelas após o teste terminar

Resultado: cada teste começa com banco limpo, sem interferência de outros testes, independente da ordem de execução.

## Estrutura do projeto

```
.
├── main.py              # API FastAPI + SQLAlchemy
├── conftest.py          # Fixtures pytest (client, produto_existente)
├── requirements.txt
├── docker-compose.yml   # Dois bancos: dev (5432) e teste (5433)
├── Dockerfile
├── pytest.ini
├── README.md
└── tests/
    ├── __init__.py
    └── test_produtos.py  # 12 funções de teste (17 casos com parametrize)
```

## Endpoints

| Método | Rota             | Status      | Descrição                        |
|--------|------------------|-------------|----------------------------------|
| GET    | /produtos        | 200         | Lista todos os produtos          |
| POST   | /produtos        | 201         | Cria novo produto                |
| GET    | /produtos/{id}   | 200 / 404   | Busca produto por id             |
| DELETE | /produtos/{id}   | 204 / 404   | Remove produto                   |

Documentação interativa disponível em `http://localhost:8000/docs` após subir a API.
