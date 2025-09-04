-- Habilita a extensão PostGIS para trabalhar com dados geográficos
CREATE EXTENSION IF NOT EXISTS postgis;

-- Tabela principal para armazenar os dados de cada computador
CREATE TABLE IF NOT EXISTS computadores (
    id SERIAL PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    usuario_nome VARCHAR(255),
    usuario_local VARCHAR(255), 
    usuario_setor VARCHAR(255),
    usuario_endereco TEXT,
    -- Coluna para armazenar a geometria do ponto (Latitude e Longitude)
    coordenadas GEOMETRY(Point, 4326), 
    sistema_operacional VARCHAR(255),
    cpu_modelo VARCHAR(255),
    cpu_nucleos_fisicos INT,
    memoria_total_gb NUMERIC(10, 2),
    placa_mae_modelo VARCHAR(255),
    placa_mae_serial VARCHAR(255) UNIQUE NOT NULL,
    data_coleta TIMESTAMP,
    -- Armazena informações detalhadas dos discos em formato JSON
    discos_info JSONB,
    gpu_info JSONB,
    ram_info JSONB,
    ultima_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela para os discos (opcional, mas mais organizada)
-- Se preferir, pode usar apenas o campo JSONB da tabela principal
CREATE TABLE IF NOT EXISTS discos (
    id SERIAL PRIMARY KEY,
    computador_id INT REFERENCES computadores(id) ON DELETE CASCADE,
    dispositivo VARCHAR(255),
    ponto_montagem VARCHAR(255),
    total_gb NUMERIC(10, 2),
    usado_gb NUMERIC(10, 2)
);

-- Função para atualizar o campo "ultima_atualizacao" automaticamente
CREATE OR REPLACE FUNCTION trigger_set_timestamp()
RETURNS TRIGGER AS $$
BEGIN
  NEW.ultima_atualizacao = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Gatilho (trigger) que chama a função sempre que um registro for atualizado
CREATE TRIGGER set_timestamp
BEFORE UPDATE ON computadores
FOR EACH ROW
EXECUTE PROCEDURE trigger_set_timestamp();
