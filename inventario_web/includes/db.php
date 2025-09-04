<?php
require_once __DIR__ . '/../config.php';


function getDbConnection()
{
    static $pdo = null;

    if ($pdo === null) {
        $dsn = "pgsql:host=" . DB_HOST . ";port=" . DB_PORT . ";dbname=" . DB_NAME;
        try {
            $pdo = new PDO($dsn, DB_USER, DB_PASSWORD, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_PERSISTENT => true
            ]);
        } catch (PDOException $e) {
            error_log('Erro de conexão com o banco de dados: ' . $e->getMessage());
            die('Erro de conexão com o banco de dados.');
        }
    }

    return $pdo;
}

// Função para buscar todos os dados dos computadores
function getComputadoresData()
{
    $pdo = getDbConnection();
    $stmt = $pdo->query("
        SELECT 
            hostname, 
            usuario_nome, 
            usuario_local, 
            usuario_setor, 
            sistema_operacional, 
            cpu_modelo, 
            memoria_total_gb, 
            discos_info, 
            gpu_info, 
            ram_info,
            ST_Y(coordenadas) AS lat, 
            ST_X(coordenadas) AS lon
        FROM computadores
        ORDER BY ultima_atualizacao DESC
    ");
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}

function getHostnameConflicts()
{
    $pdo = getDbConnection();
    $stmt = $pdo->query("
        SELECT hostname, COUNT(*) AS total
        FROM computadores
        GROUP BY hostname
        HAVING COUNT(*) > 1
        ORDER BY total DESC
    ");
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}
