<?php

// =================== CÓDIGO DE DEPURAÇÃO ===================
// Adicione este bloco no início do seu arquivo.
// Ele vai criar um arquivo de log chamado 'debug_log.txt' na mesma pasta.
$raw_input = file_get_contents('php://input');
$headers = getallheaders(); // Pega todos os cabeçalhos da requisição
$log_data = [
    'timestamp' => date('Y-m-d H:i:s'),
    'remote_addr' => $_SERVER['REMOTE_ADDR'],
    'request_method' => $_SERVER['REQUEST_METHOD'],
    'content_type_header' => $headers['Content-Type'] ?? 'N/A',
    'content_length_header' => $headers['Content-Length'] ?? 'N/A',
    'raw_input_body' => $raw_input,
    '_POST_superglobal' => $_POST,
];
// Escreve os dados no log. FILE_APPEND garante que as tentativas não se sobreescrevam.
file_put_contents('debug_log.txt', print_r($log_data, true) . "\n---\n", FILE_APPEND);
// ================= FIM DO CÓDIGO DE DEPURAÇÃO ================

// Linhas de depuração (pode remover após resolver o problema)
ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);

header("Content-Type: application/json; charset=UTF-8");
header("Access-Control-Allow-Methods: POST");

require_once '../includes/db.php';

$dadosJson = file_get_contents("php://input");
$dados = json_decode($dadosJson);

if (empty($dados->hostname) || empty($dados->cpu_modelo)) {
    http_response_code(400);
    echo json_encode(["mensagem" => "Erro: Dados essenciais como hostname ou CPU não foram enviados."]);
    exit();
}

$lat = null;
$lon = null;
if (!empty($dados->usuario_endereco)) {
    $enderecoFormatado = urlencode($dados->usuario_endereco);
    $url = "https://nominatim.openstreetmap.org/search?format=json&q={$enderecoFormatado}";
    $options = ['http' => ['header' => "User-Agent: InventarioTI/1.0\r\n"]];
    $context = stream_context_create($options);
    $response = @file_get_contents($url, false, $context);
    if ($response) {
        $geoData = json_decode($response);
        if (!empty($geoData)) {
            $lat = $geoData[0]->lat;
            $lon = $geoData[0]->lon;
        }
    }
}

// --- SQL CORRIGIDO E COMPLETO ---
$sql = "INSERT INTO computadores (
            hostname, usuario_nome, usuario_local, usuario_setor, usuario_endereco, coordenadas, 
            sistema_operacional, cpu_modelo, cpu_nucleos_fisicos, memoria_total_gb, 
            placa_mae_modelo, placa_mae_serial, data_coleta, discos_info, gpu_info, ram_info
        ) VALUES (
            :hostname, :usuario_nome, :usuario_local, :usuario_setor, :usuario_endereco, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326),
            :sistema_operacional, :cpu_modelo, :cpu_nucleos_fisicos, :memoria_total_gb,
            :placa_mae_modelo, :placa_mae_serial, :data_coleta, :discos_info, :gpu_info, :ram_info
        )
        ON CONFLICT (placa_mae_serial) DO UPDATE SET
            hostname = EXCLUDED.hostname,
            usuario_nome = EXCLUDED.usuario_nome,
            usuario_local = EXCLUDED.usuario_local,
            usuario_setor = EXCLUDED.usuario_setor,
            usuario_endereco = EXCLUDED.usuario_endereco,
            coordenadas = EXCLUDED.coordenadas,
            sistema_operacional = EXCLUDED.sistema_operacional,
            cpu_modelo = EXCLUDED.cpu_modelo,
            cpu_nucleos_fisicos = EXCLUDED.cpu_nucleos_fisicos,
            memoria_total_gb = EXCLUDED.memoria_total_gb,
            placa_mae_modelo = EXCLUDED.placa_mae_modelo,
            placa_mae_serial = EXCLUDED.placa_mae_serial,
            data_coleta = EXCLUDED.data_coleta,
            discos_info = EXCLUDED.discos_info,
            gpu_info = EXCLUDED.gpu_info,
            ram_info = EXCLUDED.ram_info,
            ultima_atualizacao = NOW()";

try {
    $pdo = getDbConnection();
    $stmt = $pdo->prepare($sql);

    // --- BIND DOS PARÂMETROS CORRIGIDO E COMPLETO ---
    $stmt->bindValue(':hostname', $dados->hostname);
    $stmt->bindValue(':usuario_nome', $dados->usuario_nome ?? null);
    $stmt->bindValue(':usuario_local', $dados->usuario_local ?? null);
    $stmt->bindValue(':usuario_setor', $dados->usuario_setor ?? null);
    $stmt->bindValue(':usuario_endereco', $dados->usuario_endereco ?? null);
    $stmt->bindValue(':lon', $lon);
    $stmt->bindValue(':lat', $lat);
    $stmt->bindValue(':sistema_operacional', $dados->sistema_operacional ?? null);
    $stmt->bindValue(':cpu_modelo', $dados->cpu_modelo ?? null);
    $stmt->bindValue(':cpu_nucleos_fisicos', $dados->cpu_nucleos_fisicos ?? null, PDO::PARAM_INT);
    $stmt->bindValue(':memoria_total_gb', $dados->memoria_total_gb ?? null);
    $stmt->bindValue(':placa_mae_modelo', $dados->placa_mae_modelo ?? null);
    $stmt->bindValue(':placa_mae_serial', $dados->placa_mae_serial ?? null);
    $stmt->bindValue(':data_coleta', $dados->data_coleta ?? null);
    $stmt->bindValue(':discos_info', json_encode($dados->discos ?? []));
    $stmt->bindValue(':gpu_info', json_encode($dados->gpu_info ?? []));
    $stmt->bindValue(':ram_info', json_encode($dados->ram_info ?? []));

    if ($stmt->execute()) {
        http_response_code(201);
        echo json_encode(["mensagem" => "Dados do computador salvos com sucesso."]);
    } else {
        http_response_code(500);
        echo json_encode(["mensagem" => "Não foi possível salvar os dados."]);
    }
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["mensagem" => "Erro no servidor: " . $e->getMessage()]);
}
