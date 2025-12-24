# 🐳 Docker - Controle de Gastos

Configuração Docker para executar o aplicativo de Controle de Gastos em containers.

## 📋 Pré-requisitos

- Docker 20.10+
- Docker Compose 2.0+

## 🚀 Início Rápido

### Opção 1: Script Interativo (Recomendado)

```bash
cd docker
./run.sh
```

O script oferece menu interativo com opções:
1. Iniciar em Produção (porta 5000)
2. Iniciar em Desenvolvimento (porta 5001)
3. Parar containers
4. Ver logs
5. Rebuild
6. Limpar volumes
7. Executar comandos
8. Popular banco com dados

### Opção 2: Comandos Manuais

#### Produção

```bash
cd docker
docker-compose up -d
```

Acesse: http://localhost:5000

#### Desenvolvimento

```bash
cd docker
docker-compose -f docker-compose.dev.yml up -d
```

Acesse: http://localhost:5001

## 📁 Estrutura

```
docker/
├── Dockerfile              # Imagem baseada em Python Alpine
├── docker-compose.yml      # Configuração de produção
├── docker-compose.dev.yml  # Configuração de desenvolvimento
├── run.sh                  # Script auxiliar interativo
└── README.md              # Esta documentação
```

## 🔧 Configurações

### Variáveis de Ambiente

Crie um arquivo `.env` no diretório `docker/`:

```env
SECRET_KEY=sua-chave-secreta-aqui
FLASK_ENV=production
```

### Volumes

- **Produção:** `gastos-data` - Persiste o banco SQLite
- **Desenvolvimento:** `gastos-data-dev` - Banco separado para dev

## 📊 Comandos Úteis

### Ver logs em tempo real
```bash
cd docker
docker-compose logs -f
```

### Parar containers
```bash
cd docker
docker-compose down
```

### Rebuild completo
```bash
cd docker
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Executar comandos no container
```bash
docker-compose exec app sh
```

### Popular banco de dados
```bash
docker-compose exec app python populate_db.py
```

### Backup do banco de dados
```bash
docker cp controle-gastos:/app/instance/expenses.db ./backup_$(date +%Y%m%d).db
```

### Restaurar banco de dados
```bash
docker cp ./backup.db controle-gastos:/app/instance/expenses.db
docker-compose restart
```

## 🔍 Troubleshooting

### Container não inicia
```bash
docker-compose logs app
```

### Limpar tudo e reiniciar
```bash
docker-compose down -v
docker system prune -a
docker-compose up -d --build
```

### Verificar health do container
```bash
docker ps
# Status deve mostrar "healthy"
```

## 🏗️ Detalhes Técnicos

### Dockerfile
- **Base:** `python:3.11-alpine`
- **Servidor:** Gunicorn (4 workers, 2 threads)
- **Porta:** 5000
- **Health check:** Ativo (30s interval)

### Otimizações
- Multi-stage não necessário (Alpine já é leve)
- Cache de layers do pip
- .dockerignore para build eficiente
- Volume para persistência de dados

## 🌐 Produção

Para deploy em produção:

1. **Configure SECRET_KEY:**
   ```bash
   export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
   ```

2. **Use proxy reverso (Nginx/Traefik):**
   ```nginx
   location / {
       proxy_pass http://localhost:5000;
       proxy_set_header Host $host;
       proxy_set_header X-Real-IP $remote_addr;
   }
   ```

3. **Configure SSL/TLS**

4. **Monitore logs:**
   ```bash
   docker-compose logs -f --tail=100
   ```

## 📝 Notas

- Em desenvolvimento, o código é montado via volume (hot reload)
- Em produção, usa Gunicorn para melhor performance
- Banco SQLite está em volume persistente
- Health check garante disponibilidade

## 🆘 Suporte

Para problemas, verifique:
1. Logs: `docker-compose logs`
2. Status: `docker ps`
3. Health: `docker inspect controle-gastos`
