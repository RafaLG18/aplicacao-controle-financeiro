# 💰 Controle de Gastos

Aplicativo web completo para gerenciamento de gastos pessoais desenvolvido com Flask.

## ✨ Funcionalidades

- **Dashboard interativo** com gráficos e estatísticas em tempo real
- **CRUD completo** de gastos (criar, visualizar, editar, deletar)
- **Visualização mensal** com navegação entre meses e comparação com mês anterior
- **Exportação em CSV** (todos os gastos ou por mês específico)
- **Importação via CSV** com validação e tratamento de erros
- **Filtros avançados** por categoria, data, mês e descrição
- **7 categorias** predefinidas: Alimentação, Transporte, Moradia, Lazer, Saúde, Educação, Outros
- **Gráficos visuais** (pizza por categoria, linha de tendência temporal)
- **Estatísticas por categoria** com percentuais e totais
- **Tema dark mode** moderno e responsivo
- **Validação de dados** no servidor

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.7+
- pip

### Instalação

1. Clone o repositório e entre na pasta:
```bash
cd tutorial-hastag
```

2. Ative o ambiente virtual:
```bash
source venv/bin/activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. (Opcional) Popule o banco com dados de exemplo:
```bash
python populate_db.py
```

5. Execute o aplicativo:
```bash
python main.py
```

6. Acesse no navegador:
```
http://127.0.0.1:5001
```

### Instalação com Docker 🐳

**Pré-requisitos:** Docker e Docker Compose instalados

#### Opção 1: Script Interativo (Recomendado)

```bash
cd docker
./run.sh
```

Escolha a opção desejada no menu:
- Opção 1: Produção (porta 5000)
- Opção 2: Desenvolvimento (porta 5001)

#### Opção 2: Comandos Diretos

**Produção:**
```bash
cd docker
docker-compose up -d
# Acesse: http://localhost:5000
```

**Desenvolvimento:**
```bash
cd docker
docker-compose -f docker-compose.dev.yml up -d
# Acesse: http://localhost:5001
```

**Parar:**
```bash
cd docker
docker-compose down
```

**Ver logs:**
```bash
cd docker
docker-compose logs -f
```

📖 **Documentação completa:** Veja `docker/README.md` para mais detalhes

## 📁 Estrutura do Projeto

```
tutorial-hastag/
├── app/
│   ├── __init__.py          # Application factory
│   ├── models.py            # Modelo de dados (Expense)
│   ├── routes.py            # Rotas e lógica de negócio
│   ├── static/
│   │   ├── css/style.css    # Estilo dark mode
│   │   └── js/charts.js     # Gráficos Chart.js
│   └── templates/
│       ├── base.html            # Template base
│       ├── index.html           # Dashboard
│       ├── expenses.html        # Lista de gastos
│       ├── monthly_expenses.html # Visualização mensal
│       ├── expense_form.html    # Formulário
│       └── import_expenses.html # Importação CSV
├── docker/
│   ├── Dockerfile           # Imagem Python Alpine
│   ├── docker-compose.yml   # Produção
│   ├── docker-compose.dev.yml # Desenvolvimento
│   ├── run.sh              # Script auxiliar
│   └── README.md           # Docs Docker
├── instance/
│   └── expenses.db          # Banco SQLite
├── .dockerignore            # Arquivos ignorados no build
├── .gitignore              # Arquivos ignorados no Git
├── config.py               # Configurações
├── main.py                 # Entry point
├── populate_db.py          # Script de dados de exemplo
├── README.md               # Esta documentação
└── requirements.txt        # Dependências
```

## 🛠️ Tecnologias

- **Backend:** Flask 3.1.2, SQLAlchemy, Gunicorn
- **Frontend:** HTML5, CSS3 (Dark Mode), JavaScript
- **Gráficos:** Chart.js 4.4.0
- **Banco de dados:** SQLite
- **Formulários:** Flask-WTF, WTForms
- **Containers:** Docker, Docker Compose
- **Base Image:** Python 3.11 Alpine Linux

## 📊 Rotas Disponíveis

| Rota | Método | Descrição |
|------|--------|-----------|
| `/` | GET | Dashboard com estatísticas e gráficos |
| `/expenses` | GET | Lista de gastos com filtros |
| `/expenses/monthly` | GET | Visualização mensal (mês atual) |
| `/expenses/monthly/<ano>/<mes>` | GET | Visualização de mês específico |
| `/expenses/new` | GET/POST | Adicionar novo gasto |
| `/expenses/<id>/edit` | GET/POST | Editar gasto existente |
| `/expenses/<id>/delete` | POST | Deletar gasto |
| `/expenses/export/csv` | GET | Exportar todos os gastos em CSV |
| `/expenses/export/csv/<ano>/<mes>` | GET | Exportar gastos de um mês em CSV |
| `/expenses/import` | GET/POST | Importar gastos via CSV |
| `/expenses/import/template` | GET | Baixar modelo CSV de exemplo |
| `/api/expenses/stats` | GET | API JSON para estatísticas |

## 💡 Uso

### Adicionar um gasto
1. Clique em **"+ Novo Gasto"** no menu ou no dashboard
2. Preencha o valor, descrição, categoria e data
3. Clique em **"Adicionar Gasto"**

### Visualizar gastos por mês
1. Clique em **"📅 Por Mês"** no menu
2. Use os botões **"← Mês Anterior"** e **"Próximo Mês →"** para navegar
3. Veja estatísticas do mês, comparação com mês anterior e gastos por categoria
4. A variação percentual mostra se você gastou mais ou menos que no mês anterior

### Filtrar gastos
1. Vá para **"Meus Gastos"**
2. Use o **"Mês Rápido"** para selecionar um mês completo automaticamente
3. Ou use filtros personalizados por categoria, intervalo de datas ou busca
4. Clique em **"Filtrar"**

### Editar/Deletar
1. Na lista de gastos, clique em **"Editar"** ou **"Deletar"**
2. Confirme a ação

### Exportar gastos em CSV
1. **Para exportar um mês específico:**
   - Vá para **"📅 Por Mês"** e selecione o mês desejado
   - Clique em **"📥 Exportar Mês em CSV"**
2. **Para exportar todos os gastos:**
   - Vá para **"Meus Gastos"**
   - Clique em **"📥 Exportar Todos CSV"**

### Importar gastos via CSV
1. Prepare seu arquivo CSV seguindo o formato:
   ```
   Data;Descrição;Categoria;Valor
   25/12/2024;Almoço no restaurante;Alimentação;45,50
   ```
2. Vá para **"Meus Gastos"** e clique em **"📤 Importar CSV"**
3. Ou baixe o **modelo de exemplo** na página de importação
4. Selecione seu arquivo e clique em **"Importar"**
5. O sistema validará automaticamente:
   - Formato de data (dd/mm/yyyy ou yyyy-mm-dd)
   - Categorias válidas
   - Valores numéricos positivos
6. Erros serão reportados para correção

## 🎨 Personalização

### Alterar cores do tema
Edite as variáveis CSS em `app/static/css/style.css`:

```css
:root {
    --bg-primary: #0f1419;
    --accent: #4a9eff;
    /* ... outras variáveis */
}
```

### Adicionar categorias
Edite a lista `CATEGORIES` em `app/models.py`:

```python
CATEGORIES = [
    'Alimentação',
    'Transporte',
    # Adicione suas categorias aqui
]
```

## 🔧 Configuração

As configurações estão em `config.py`:

- **Desenvolvimento:** Debug ativado, SQLite local
- **Produção:** Configure `SECRET_KEY` e `DATABASE_URL` via variáveis de ambiente

## 📝 Licença

Este projeto é de código aberto e está disponível para uso livre.

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.
