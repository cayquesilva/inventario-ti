<?php
require_once 'includes/db.php';
$computadores = getComputadoresData();
$hostname_conflicts = function_exists('getHostnameConflicts') ? getHostnameConflicts() : [];

// --- PREPARAÇÃO COMPLETA DOS DADOS PARA O DASHBOARD ---
$locais_unicos = [];
$setores_unicos = [];
$tipos_ram_unicos = [];
$tipos_disco_unicos = [];
$gpu_counts = [];
$ram_type_counts = [];
$so_counts = [];
$total_maquinas = count($computadores);
$total_ram = 0;
$setores_distintos = [];

// Arrays para contagem dos KPIs
$disk_type_counts = ['SSD' => 0, 'HDD' => 0, 'NVMe' => 0];
$memory_type_counts = ['DDR3' => 0, 'DDR4' => 0, 'DDR5' => 0];

foreach ($computadores as $comp) {
    // Para KPIs
    $total_ram += (float)($comp['memoria_total_gb'] ?? 0);
    if (!empty($comp['usuario_setor'])) {
        $setores_distintos[$comp['usuario_setor']] = true;
    }

    // Para Filtros
    if (!empty($comp['usuario_local']) && !in_array($comp['usuario_local'], $locais_unicos)) {
        $locais_unicos[] = $comp['usuario_local'];
    }
    if (!empty($comp['usuario_setor']) && !in_array($comp['usuario_setor'], $setores_unicos)) {
        $setores_unicos[] = $comp['usuario_setor'];
    }

    // Para Gráfico de SO (sempre decodificar, mas com valor padrão)
    $so = !empty($comp['sistema_operacional']) ? $comp['sistema_operacional'] : 'Não informado';
    $so_counts[$so] = ($so_counts[$so] ?? 0) + 1;

    // --- PROCESSAMENTO CORRIGIDO PARA JSON ---
    // O segundo parâmetro 'false' em json_decode força a saída como OBJETOS

    // Processamento de RAM
    $ram_info = json_decode($comp['ram_info'] ?? '[]', false);
    if (is_array($ram_info)) {
        foreach ($ram_info as $ram_module) {
            // Verifica se a propriedade 'tipo' existe no objeto
            if (isset($ram_module->tipo)) {
                $tipo_ram = $ram_module->tipo;
                if (!empty($tipo_ram)) {
                    // Adiciona aos filtros
                    if (!in_array($tipo_ram, $tipos_ram_unicos)) {
                        $tipos_ram_unicos[] = $tipo_ram;
                    }
                    // Adiciona aos gráficos
                    $ram_type_counts[$tipo_ram] = ($ram_type_counts[$tipo_ram] ?? 0) + 1;
                    // Adiciona aos KPIs (usando @ para suprimir avisos se a chave não existir)
                    if (isset($memory_type_counts[$tipo_ram])) {
                        $memory_type_counts[$tipo_ram]++;
                    }
                }
            }
        }
    }

    // Processamento de Discos
    $discos_info = json_decode($comp['discos_info'] ?? '[]', false);
    if (is_array($discos_info)) {
        $maquina_tem_ssd = false;
        $maquina_tem_hdd = false;
        $maquina_tem_nvme = false;

        foreach ($discos_info as $disco) {
            if (isset($disco->tipo)) {
                $tipo_disco = $disco->tipo;
                if (!empty($tipo_disco)) {
                    if (!in_array($tipo_disco, $tipos_disco_unicos)) {
                        $tipos_disco_unicos[] = $tipo_disco;
                    }
                    if (stripos($tipo_disco, 'NVMe') !== false) $maquina_tem_nvme = true;
                    if (stripos($tipo_disco, 'SSD') !== false) $maquina_tem_ssd = true;
                    if (stripos($tipo_disco, 'HDD') !== false) $maquina_tem_hdd = true;
                }
            }
        }
        // Contagem por máquina para os KPIs
        if ($maquina_tem_nvme) $disk_type_counts['NVMe']++;
        if ($maquina_tem_ssd) $disk_type_counts['SSD']++;
        if ($maquina_tem_hdd) $disk_type_counts['HDD']++;
    }

    // Processamento de GPU
    $gpu_info = json_decode($comp['gpu_info'] ?? '[]', false);
    if (is_array($gpu_info)) {
        foreach ($gpu_info as $gpu) {
            if (isset($gpu->modelo)) {
                $modelo_gpu = !empty($gpu->modelo) ? $gpu->modelo : 'GPU Não Identificada';
                $gpu_counts[$modelo_gpu] = ($gpu_counts[$modelo_gpu] ?? 0) + 1;
            }
        }
    }
}

// Finaliza a preparação dos dados
$media_ram = $total_maquinas > 0 ? round($total_ram / $total_maquinas, 2) : 0;
$total_setores = count($setores_distintos);
sort($setores_unicos);
sort($tipos_ram_unicos);
sort($tipos_disco_unicos);

// Garante que os dados para os gráficos sejam sempre arrays válidos
$gpu_chart_data = json_encode(['labels' => array_keys($gpu_counts), 'series' => array_values($gpu_counts)]);
$ram_type_chart_data = json_encode(['labels' => array_keys($ram_type_counts), 'series' => array_values($ram_type_counts)]);
$so_chart_data = json_encode(['labels' => array_keys($so_counts), 'series' => array_values($so_counts)]);
$data_json = json_encode($computadores);
?>
<!DOCTYPE html>
<html lang="pt-BR" data-theme="light">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard de Inventário de TI</title>

    <link href="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.3/css/all.min.css">
    <link rel="stylesheet" type="text/css" href="https://cdn.datatables.net/1.11.5/css/dataTables.bootstrap4.min.css">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
    <link rel="stylesheet" href="assets/css/style.css">
</head>

<body>
    <div class="d-flex">
        <div class="content-fluid flex-grow-1">
            <nav class="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
                <a class="navbar-brand" href="index.php"><i class="fas fa-desktop"></i> Inventário TI</a>
                <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation"><span class="navbar-toggler-icon"></span></button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav mr-auto">
                        <li class="nav-item active"><a class="nav-link" href="index.php">Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link" href="coletor.php">Baixar Coletor</a></li>
                    </ul>
                    <div class="theme-switcher-wrapper d-flex align-items-center">
                        <span class="text-white mr-2"><i class="fas fa-moon"></i></span>
                        <div class="custom-control custom-switch">
                            <input type="checkbox" class="custom-control-input" id="themeSwitch">
                            <label class="custom-control-label" for="themeSwitch"></label>
                        </div>
                        <span class="text-white ml-1"><i class="fas fa-sun"></i></span>
                    </div>
                </div>
            </nav>

            <main class="container-fluid mt-4">

                <?php if (!empty($hostname_conflicts)): ?>
                    <div class="alert alert-danger" role="alert">
                    </div>
                <?php endif; ?>

                <div class="row">
                    <div class="col-lg-3 col-md-6">
                        <div class="card card-kpi mb-4">
                            <div class="card-body d-flex align-items-center">
                                <div class="kpi-icon bg-primary text-white mr-3"><i class="fas fa-laptop"></i></div>
                                <div>
                                    <div class="kpi-value"><?php echo $total_maquinas; ?></div>
                                    <div class="kpi-label">Máquinas Inventariadas</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="col-lg-3 col-md-6">
                        <div class="card card-kpi mb-4">
                            <div class="card-body d-flex align-items-center">
                                <div class="kpi-icon bg-success text-white mr-3"><i class="fas fa-hdd"></i></div>
                                <div>
                                    <div class="kpi-value"><?php echo ($disk_type_counts['SSD'] ?? 0) + ($disk_type_counts['NVMe'] ?? 0); ?> / <?php echo ($disk_type_counts['SSD'] ?? 0) + ($disk_type_counts['HDD'] ?? 0) + ($disk_type_counts['NVMe'] ?? 0); ?></div>
                                    <div class="kpi-label">SSD/NVMe / Total de discos</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="col-lg-3 col-md-6">
                        <div class="card card-kpi mb-4">
                            <div class="card-body d-flex align-items-center">
                                <div class="kpi-icon bg-info text-white mr-3"><i class="fas fa-memory"></i></div>
                                <div>
                                    <div class="kpi-value"><?php echo $memory_type_counts['DDR4'] ?? 0; ?></div>
                                    <div class="kpi-label">MEMÓRIAS RAM DDR4</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="col-lg-3 col-md-6">
                        <div class="card card-kpi mb-4">
                            <div class="card-body d-flex align-items-center">
                                <div class="kpi-icon bg-warning text-white mr-3"><i class="fas fa-memory"></i></div>
                                <div>
                                    <div class="kpi-value"><?php echo $memory_type_counts['DDR3'] ?? 0; ?></div>
                                    <div class="kpi-label">MEMÓRIAS RAM DDR3</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="card mb-4">
                    <div class="card-header"><i class="fas fa-table mr-1"></i>Inventário de Equipamentos</div>
                    <div class="card-body">
                        <div class="row mb-3">
                            <div class="col-md-4">
                                <label for="setorFilter">Filtrar por Setor:</label>
                                <select id="setorFilter" class="form-control form-control-sm">
                                    <option value="">Todos os Setores</option><?php foreach ($setores_unicos as $setor) echo "<option value=\"" . htmlspecialchars($setor) . "\">" . htmlspecialchars($setor) . "</option>"; ?>
                                </select>
                            </div>
                            <div class="col-md-4">
                                <label for="ramFilter">Filtrar por RAM:</label>
                                <select id="ramFilter" class="form-control form-control-sm">
                                    <option value="">Todos os Tipos</option><?php foreach ($tipos_ram_unicos as $tipo) echo "<option value=\"" . htmlspecialchars($tipo) . "\">" . htmlspecialchars($tipo) . "</option>"; ?>
                                </select>
                            </div>
                            <div class="col-md-4">
                                <label for="diskFilter">Filtrar por Disco:</label>
                                <select id="diskFilter" class="form-control form-control-sm">
                                    <option value="">Todos os Tipos</option><?php foreach ($tipos_disco_unicos as $tipo) echo "<option value=\"" . htmlspecialchars($tipo) . "\">" . htmlspecialchars($tipo) . "</option>"; ?>
                                </select>
                            </div>
                        </div>
                        <hr>
                        <div class="table-responsive">
                            <table class="table table-bordered table-striped" id="inventoryTable" width="100%" cellspacing="0">
                                <thead>
                                    <tr>
                                        <th>Setor</th>
                                        <th>Usuário</th>
                                        <th>CPU</th>
                                        <th>Memórias RAM</th>
                                        <th>Discos Rígidos</th>
                                        <th>Placas de Vídeo</th>
                                    </tr>
                                </thead>
                                <tbody></tbody>
                            </table>
                        </div>
                    </div>
                </div>
                <div class="row">
                    <div class="col-xl-4">
                        <div class="card mb-4">
                            <div class="card-header"><i class="fas fa-desktop mr-1"></i>Sistemas Operacionais</div>
                            <div class="card-body">
                                <div id="so-chart"></div>
                            </div>
                        </div>
                    </div>
                    <div class="col-xl-4">
                        <div class="card mb-4">
                            <div class="card-header"><i class="fas fa-microchip mr-1"></i>Tipos de RAM</div>
                            <div class="card-body">
                                <div id="ram-type-chart"></div>
                            </div>
                        </div>
                    </div>
                    <div class="col-xl-4">
                        <div class="card mb-4">
                            <div class="card-header"><i class="fas fa-video mr-1"></i>Placas de Vídeo (Top 5)</div>
                            <div class="card-body">
                                <div id="gpu-chart"></div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="card mb-4">
                    <div class="card-header"><i class="fas fa-map-marked-alt mr-1"></i>Localização dos Equipamentos</div>
                    <div class="card-body">
                        <div id="mapa" style="height: 400px;"></div>
                    </div>
                </div>
            </main>
        </div>
    </div>

    <script src="https://code.jquery.com/jquery-3.5.1.js"></script>
    <script src="https://stackpath.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/apexcharts"></script>
    <script type="text/javascript" charset="utf8" src="https://cdn.datatables.net/1.11.5/js/jquery.dataTables.min.js"></script>
    <script type="text/javascript" charset="utf8" src="https://cdn.datatables.net/1.11.5/js/dataTables.bootstrap4.min.js"></script>
    <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>

    <script>
        const computadoresData = <?php echo $data_json; ?>;
        const gpuChartData = <?php echo $gpu_chart_data; ?>;
        const ramTypeChartData = <?php echo $ram_type_chart_data; ?>;
        const soChartData = <?php echo $so_chart_data; ?>;
    </script>
    <script src="assets/js/main.js"></script>
</body>

</html>