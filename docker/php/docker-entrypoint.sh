#!/bin/sh
set -e

# =================================================================
# --- INÍCIO: Lógica para popular o volume compartilhado ---
# =================================================================

# Diretório de origem do código, dentro desta imagem
SOURCE_DIR="/var/www/html"

# Diretório de destino, no volume compartilhado.
# Usaremos /app_data para não criar conflito.
DEST_DIR="/app_data"

# Verifica se o diretório de destino está vazio
if [ -z "$(ls -A $DEST_DIR 2>/dev/null)" ]; then
   echo "-> Volume compartilhado em $DEST_DIR está vazio. Populando com o código da aplicação..."
   # Copia todo o conteúdo do código para o volume
   cp -Rp $SOURCE_DIR/. $DEST_DIR/
   # Ajusta as permissões para o usuário do PHP-FPM (www-data)
   chown -R www-data:www-data $DEST_DIR
   echo "-> Cópia concluída."
else
   echo "-> Volume compartilhado em $DEST_DIR já contém arquivos. Pulando a cópia."
fi

# =================================================================
# --- FIM: Lógica do volume compartilhado ---
# =================================================================


# --- Ler variáveis de ambiente ou secrets --- #
POSTGRES_HOST="${DB_HOST:-db}"
POSTGRES_PORT="${DB_PORT:-5432}"
POSTGRES_DB="${DB_DATABASE:-inventario_db}"

# Ler secrets se existirem
if [ -n "$DB_USERNAME_FILE" ] && [ -f "$DB_USERNAME_FILE" ]; then
    POSTGRES_USER=$(cat "$DB_USERNAME_FILE" | tr -d '\r\n')
else
    POSTGRES_USER="${DB_USERNAME:-inventario_usuario}"
fi

if [ -n "$DB_PASSWORD_FILE" ] && [ -f "$DB_PASSWORD_FILE" ]; then
    POSTGRES_PASSWORD=$(cat "$DB_PASSWORD_FILE" | tr -d '\r\n')
else
    POSTGRES_PASSWORD="${DB_PASSWORD:-C350600a}"
fi

echo "Aguardando o banco de dados em $POSTGRES_HOST:$POSTGRES_PORT..."

# --- Retry para o DB ficar pronto --- #
MAX_RETRIES=30
COUNT=0

until PGPASSWORD="$POSTGRES_PASSWORD" pg_isready -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" > /dev/null 2>&1; do
    COUNT=$((COUNT+1))
    if [ "$COUNT" -ge "$MAX_RETRIES" ]; then
        echo "❌ PostgreSQL não respondeu após $MAX_RETRIES tentativas. Abortando."
        exit 1
    fi
    >&2 echo "PostgreSQL indisponível - aguardando... ($COUNT/$MAX_RETRIES)"
    sleep 2
done

echo "✅ PostgreSQL pronto. Iniciando PHP-FPM..."

# --- Inicia o PHP-FPM --- #
# O comando original `docker-php-entrypoint` é usado para iniciar o php-fpm
exec "$@"