# Usar Python Alpine como base (imagem leve)
FROM python:3.11-alpine

# Definir variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Criar diretório de trabalho
WORKDIR /app

# Instalar dependências do sistema necessárias para compilar pacotes Python
RUN apk add --no-cache \
    gcc \
    musl-dev \
    linux-headers \
    postgresql-dev

# Copiar apenas requirements primeiro (cache layer)
COPY requirements.txt .

# Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Instalar Gunicorn para produção
RUN pip install --no-cache-dir gunicorn

# Copiar código da aplicação
COPY . .

# Criar diretório para o banco de dados
RUN mkdir -p instance

# Expor porta
EXPOSE 5000

# Comando para iniciar a aplicação
# Usar Gunicorn em produção com múltiplos workers
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--threads", "2", "--timeout", "60", "--access-logfile", "-", "--error-logfile", "-", "main:app"]
