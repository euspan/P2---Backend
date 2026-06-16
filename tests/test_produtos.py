import pytest


# 1. Listar produtos com banco vazio
def test_listar_produtos_banco_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []


# 2. Criar produto e verificar persistência
def test_criar_produto_persistencia(client):
    payload = {"nome": "Notebook", "preco": 3500.00, "estoque": 5}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["nome"] == "Notebook"
    assert data["preco"] == 3500.00
    assert data["estoque"] == 5
    assert data["ativo"] is True


# 3. Criar produto e verificar que aparece na listagem
def test_criar_produto_aparece_na_listagem(client):
    client.post("/produtos", json={"nome": "Mouse", "preco": 89.90})
    response = client.get("/produtos")
    assert response.status_code == 200
    nomes = [p["nome"] for p in response.json()]
    assert "Mouse" in nomes


# 4. Buscar produto por id — sucesso
def test_buscar_produto_por_id(produto_existente, client):
    pid = produto_existente["id"]
    response = client.get(f"/produtos/{pid}")
    assert response.status_code == 200
    assert response.json()["id"] == pid
    assert response.json()["nome"] == produto_existente["nome"]


# 5. Buscar produto com id inexistente — 404
def test_buscar_produto_inexistente(client):
    response = client.get("/produtos/99999")
    assert response.status_code == 404
    assert "não encontrado" in response.json()["detail"].lower()


# 6. Deletar produto — 204
def test_deletar_produto(produto_existente, client):
    pid = produto_existente["id"]
    response = client.delete(f"/produtos/{pid}")
    assert response.status_code == 204


# 7. Deletar produto e confirmar remoção com GET subsequente
def test_deletar_produto_confirma_remocao(produto_existente, client):
    pid = produto_existente["id"]
    client.delete(f"/produtos/{pid}")
    response = client.get(f"/produtos/{pid}")
    assert response.status_code == 404


# 8. Deletar produto inexistente — 404
def test_deletar_produto_inexistente(client):
    response = client.delete("/produtos/99999")
    assert response.status_code == 404


# 9. Payloads inválidos — 422
@pytest.mark.parametrize("payload", [
    {"nome": "", "preco": 10.0},           # nome vazio
    {"nome": "  ", "preco": 10.0},         # nome só espaços
    {"nome": "Produto", "preco": 0},       # preco zero
    {"nome": "Produto", "preco": -5.0},    # preco negativo
    {"preco": 10.0},                       # sem nome
    {"nome": "Produto"},                   # sem preco
])
def test_criar_produto_payload_invalido(client, payload):
    response = client.post("/produtos", json=payload)
    assert response.status_code == 422


# 10. Banco isolado entre execuções
def test_banco_isolado_entre_testes(client):
    # Este teste verifica que o banco está limpo (sem dados de testes anteriores)
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == [], (
        "Banco não está isolado: dados de outro teste estão presentes"
    )


# 11. Múltiplos produtos na listagem
def test_listar_multiplos_produtos(client):
    client.post("/produtos", json={"nome": "Teclado", "preco": 150.0})
    client.post("/produtos", json={"nome": "Monitor", "preco": 1200.0})
    response = client.get("/produtos")
    assert response.status_code == 200
    assert len(response.json()) == 2


# 12. Valores padrão do modelo
def test_valores_padrao_produto(client):
    response = client.post("/produtos", json={"nome": "Caneta", "preco": 2.50})
    assert response.status_code == 201
    data = response.json()
    assert data["estoque"] == 0
    assert data["ativo"] is True
