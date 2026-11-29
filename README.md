# DownClip API

API REST desenvolvida com Django REST Framework para gerenciamento de plataformas, vídeos e solicitações de download.

## Tecnologias

- Python
- Django
- Django REST Framework
- Simple JWT
- SQLite

## Funcionalidades

- Cadastro e autenticação de usuários
- Autenticação JWT
- Gerenciamento de plataformas
- Gerenciamento de vídeos
- Solicitações de download
- Isolamento de dados por usuário
- Soft Delete
- Paginação
- Pesquisa
- Cache
- Documentação Swagger
- Testes automatizados

## Como executar

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute as migrações:

```bash
python manage.py migrate
```

Inicie o servidor:

```bash
python manage.py runserver
```
## Configuração do ambiente

Crie um arquivo chamado `.env` na raiz do projeto, junto do `manage.py`.

Adicione as seguintes variáveis:

```env
SECRET_KEY=sua-chave-secreta
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

Substitua `sua-chave-secreta` por uma chave secreta Django válida.

O arquivo `.env` não deve ser enviado ao GitHub.

## Documentação

Swagger: http://127.0.0.1:8000/api/docs/

## Executar testes

```bash
python manage.py test
```

## Autor

Projeto acadêmico.