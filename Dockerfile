# --- Builder ---
FROM php:8.2-fpm-alpine as builder

RUN apk add --no-cache \
    bash \
    postgresql-dev \
    gcc \
    g++ \
    make \
    autoconf \
    libc-dev \
    pkgconf

# Compila extensões PHP
RUN docker-php-ext-install pdo pdo_pgsql pgsql

# --- Produção ---
FROM php:8.2-fpm-alpine

RUN apk add --no-cache \
    bash \
    tini \
    libpq \
    postgresql-client

WORKDIR /var/www/html

# Copia extensões compiladas
COPY --from=builder /usr/local/lib/php/extensions/ /usr/local/lib/php/extensions/
COPY --from=builder /usr/local/etc/php/conf.d/ /usr/local/etc/php/conf.d/

# Copia aplicação
COPY ./inventario_web ./  

# Copia entrypoint
COPY ./docker/php/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

RUN chown -R www-data:www-data /var/www/html \
    && chmod -R 755 /var/www/html

EXPOSE 9000

ENTRYPOINT ["tini", "--", "/usr/local/bin/docker-entrypoint.sh"]
CMD ["php-fpm"]
