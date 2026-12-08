# Evidências dos testes — API Biblioteca

**Autor:** Renato Moreira Santos Faria

Relatório gerado automaticamente por `gerar_evidencias.py` (banco temporário).

## Resumo

| Nº | Cenário | Requisição | Esperado | Obtido | OK |
|----|---------|------------|----------|--------|----|
| 1 | Cadastrar um autor | `POST /autores` | 201 | 201 | ✅ |
| 2 | Consultar todos os autores | `GET /autores` | 200 | 200 | ✅ |
| 3 | Consultar um autor pelo identificador | `GET /autores/1` | 200 | 200 | ✅ |
| 4 | Atualizar um autor | `PUT /autores/1` | 200 | 200 | ✅ |
| 5 | Excluir um autor | `DELETE /autores/2` | 204 | 204 | ✅ |
| 6 | Cadastrar um livro relacionado a um autor | `POST /livros` | 201 | 201 | ✅ |
| 7 | Consultar livros com informações dos autores (JOIN) | `GET /livros` | 200 | 200 | ✅ |
| 8 | Atualizar um livro | `PUT /livros/1` | 200 | 200 | ✅ |
| 9 | Excluir um livro | `DELETE /livros/2` | 204 | 204 | ✅ |
| 10 | Cadastrar um usuário (perfil comum) | `POST /cadastro` | 201 | 201 | ✅ |
| 11 | Realizar login e obter o JWT | `POST /login` | 200 | 200 | ✅ |
| 12 | Acessar /perfil com token válido | `GET /perfil` | 200 | 200 | ✅ |
| 13 | Tentar acessar /perfil sem token | `GET /perfil` | 401 | 401 | ✅ |
| 14 | Tentar cadastrar um livro como usuário comum | `POST /livros` | 403 | 403 | ✅ |
| 15 | Cadastrar um livro como administrador | `POST /livros` | 201 | 201 | ✅ |
| 16 | Tentar consultar um registro inexistente | `GET /livros/999` | 404 | 404 | ✅ |
| E1 | Cadastro com e-mail repetido | `POST /cadastro` | 409 | 409 | ✅ |
| E2 | Login com senha incorreta | `POST /login` | 401 | 401 | ✅ |
| E3 | Livro com título vazio | `POST /livros` | 400 | 400 | ✅ |
| E4 | Livro com autor_id inexistente | `POST /livros` | 404 | 404 | ✅ |
| E5 | Excluir autor que ainda possui livros | `DELETE /autores/1` | 409 | 409 | ✅ |
| E6 | Token inválido | `GET /perfil` | 401 | 401 | ✅ |
| E7 | Cadastrar autor sem token | `POST /autores` | 401 | 401 | ✅ |

## Detalhes de cada teste

### 1. Cadastrar um autor

**Requisição:** `POST /autores`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "nome": "Machado de Assis",
  "nacionalidade": "Brasileira"
}
```
**Resultado esperado:** HTTP 201  
**Resultado obtido:** HTTP 201 ✅

```json
{
  "autor": {
    "id": 1,
    "nacionalidade": "Brasileira",
    "nome": "Machado de Assis"
  },
  "mensagem": "Autor cadastrado com sucesso!"
}
```

### 2. Consultar todos os autores

**Requisição:** `GET /autores`  
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
[
  {
    "id": 1,
    "nacionalidade": "Brasileira",
    "nome": "Machado de Assis"
  }
]
```

### 3. Consultar um autor pelo identificador

**Requisição:** `GET /autores/1`  
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
{
  "id": 1,
  "nacionalidade": "Brasileira",
  "nome": "Machado de Assis"
}
```

### 4. Atualizar um autor

**Requisição:** `PUT /autores/1`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "nome": "Joaquim Maria Machado de Assis",
  "nacionalidade": "Brasileira"
}
```
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
{
  "mensagem": "Autor atualizado com sucesso!"
}
```

### 5. Excluir um autor

**Requisição:** `DELETE /autores/2`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Resultado esperado:** HTTP 204  
**Resultado obtido:** HTTP 204 ✅

_Resposta sem corpo._

### 6. Cadastrar um livro relacionado a um autor

**Requisição:** `POST /livros`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "Dom Casmurro",
  "ano": 1899,
  "autor_id": 1
}
```
**Resultado esperado:** HTTP 201  
**Resultado obtido:** HTTP 201 ✅

```json
{
  "livro": {
    "ano": 1899,
    "autor_id": 1,
    "id": 1,
    "titulo": "Dom Casmurro"
  },
  "mensagem": "Livro cadastrado com sucesso!"
}
```

### 7. Consultar livros com informações dos autores (JOIN)

**Requisição:** `GET /livros`  
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
[
  {
    "ano": 1899,
    "autor": {
      "id": 1,
      "nacionalidade": "Brasileira",
      "nome": "Joaquim Maria Machado de Assis"
    },
    "id": 1,
    "titulo": "Dom Casmurro"
  }
]
```

### 8. Atualizar um livro

**Requisição:** `PUT /livros/1`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "Dom Casmurro (edição revisada)",
  "ano": 1900,
  "autor_id": 1
}
```
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
{
  "mensagem": "Livro atualizado com sucesso!"
}
```

### 9. Excluir um livro

**Requisição:** `DELETE /livros/2`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Resultado esperado:** HTTP 204  
**Resultado obtido:** HTTP 204 ✅

_Resposta sem corpo._

### 10. Cadastrar um usuário (perfil comum)

**Requisição:** `POST /cadastro`  
**Body (JSON):**
```json
{
  "nome": "João Silva",
  "email": "joao@email.com",
  "senha": "123456"
}
```
**Resultado esperado:** HTTP 201  
**Resultado obtido:** HTTP 201 ✅

```json
{
  "mensagem": "Usuário cadastrado com sucesso!"
}
```

### 11. Realizar login e obter o JWT

**Requisição:** `POST /login`  
**Body (JSON):**
```json
{
  "email": "joao@email.com",
  "senha": "123456"
}
```
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
{
  "mensagem": "Login realizado com sucesso!",
  "token": "eyJhbGciOiJIUzI1NiIsInR5c..."
}
```

### 12. Acessar /perfil com token válido

**Requisição:** `GET /perfil`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Resultado esperado:** HTTP 200  
**Resultado obtido:** HTTP 200 ✅

```json
{
  "email": "joao@email.com",
  "id": 2,
  "nome": "João Silva",
  "perfil": "usuario"
}
```

### 13. Tentar acessar /perfil sem token

**Requisição:** `GET /perfil`  
**Resultado esperado:** HTTP 401  
**Resultado obtido:** HTTP 401 ✅

```json
{
  "erro": "Token ausente. Faça login e envie o token."
}
```

### 14. Tentar cadastrar um livro como usuário comum

**Requisição:** `POST /livros`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "Memórias Póstumas",
  "ano": 1881,
  "autor_id": 1
}
```
**Resultado esperado:** HTTP 403  
**Resultado obtido:** HTTP 403 ✅

```json
{
  "erro": "Acesso negado. Apenas administradores."
}
```

### 15. Cadastrar um livro como administrador

**Requisição:** `POST /livros`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "Memórias Póstumas de Brás Cubas",
  "ano": 1881,
  "autor_id": 1
}
```
**Resultado esperado:** HTTP 201  
**Resultado obtido:** HTTP 201 ✅

```json
{
  "livro": {
    "ano": 1881,
    "autor_id": 1,
    "id": 3,
    "titulo": "Memórias Póstumas de Brás Cubas"
  },
  "mensagem": "Livro cadastrado com sucesso!"
}
```

### 16. Tentar consultar um registro inexistente

**Requisição:** `GET /livros/999`  
**Resultado esperado:** HTTP 404  
**Resultado obtido:** HTTP 404 ✅

```json
{
  "erro": "Livro não encontrado."
}
```

---

## Casos de erro adicionais

### E1. Cadastro com e-mail repetido

**Requisição:** `POST /cadastro`  
**Body (JSON):**
```json
{
  "nome": "João Silva",
  "email": "joao@email.com",
  "senha": "123456"
}
```
**Resultado esperado:** HTTP 409  
**Resultado obtido:** HTTP 409 ✅

```json
{
  "erro": "E-mail já cadastrado."
}
```

### E2. Login com senha incorreta

**Requisição:** `POST /login`  
**Body (JSON):**
```json
{
  "email": "joao@email.com",
  "senha": "errada"
}
```
**Resultado esperado:** HTTP 401  
**Resultado obtido:** HTTP 401 ✅

```json
{
  "erro": "E-mail ou senha inválidos."
}
```

### E3. Livro com título vazio

**Requisição:** `POST /livros`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "  ",
  "autor_id": 1
}
```
**Resultado esperado:** HTTP 400  
**Resultado obtido:** HTTP 400 ✅

```json
{
  "erro": "titulo é obrigatório e não pode ser vazio."
}
```

### E4. Livro com autor_id inexistente

**Requisição:** `POST /livros`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Body (JSON):**
```json
{
  "titulo": "Livro X",
  "autor_id": 999
}
```
**Resultado esperado:** HTTP 404  
**Resultado obtido:** HTTP 404 ✅

```json
{
  "erro": "Autor não encontrado."
}
```

### E5. Excluir autor que ainda possui livros

**Requisição:** `DELETE /autores/1`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Resultado esperado:** HTTP 409  
**Resultado obtido:** HTTP 409 ✅

```json
{
  "erro": "Não é possível excluir: o autor possui livros cadastrados."
}
```

### E6. Token inválido

**Requisição:** `GET /perfil`  
**Cabeçalho:** `Authorization: Bearer <token>`  
**Resultado esperado:** HTTP 401  
**Resultado obtido:** HTTP 401 ✅

```json
{
  "erro": "Token inválido."
}
```

### E7. Cadastrar autor sem token

**Requisição:** `POST /autores`  
**Body (JSON):**
```json
{
  "nome": "Sem Token"
}
```
**Resultado esperado:** HTTP 401  
**Resultado obtido:** HTTP 401 ✅

```json
{
  "erro": "Token ausente. Faça login e envie o token."
}
```
