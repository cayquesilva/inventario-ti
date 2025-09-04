<?php
// Configurações do Banco de Dados PostgreSQL
define('DB_HOST', getenv('DB_HOST') ?: 'db');
define('DB_PORT', getenv('DB_PORT') ?: '5432');
define('DB_NAME', getenv('DB_DATABASE') ?: 'inventario_db');
define('DB_USER', getenv('DB_USERNAME') ?: 'inventario_usuario');
define('DB_PASSWORD', getenv('DB_PASSWORD') ?: 'C350600a');

// --- DEBUG ---
/*echo "<pre style='background:#eee;padding:10px'>";
echo "DEBUG DB CONFIG:\n";
echo "Host: " . DB_HOST . "\n";
echo "Port: " . DB_PORT . "\n";
echo "Database: " . DB_NAME . "\n";
echo "User: " . DB_USER . "\n";
echo "Password: " . substr(DB_PASSWORD, 0, 3) . "***\n";
foreach (['DB_USERNAME_FILE', 'DB_PASSWORD_FILE'] as $s) {
    $path = getenv($s);
    echo "$s path: " . ($path ?: '<não definido>') . "\n";
    if ($path && file_exists($path)) {
        echo "$s conteúdo (truncado 10 chars): " . substr(file_get_contents($path), 0, 10) . "***\n";
    }
}
echo "</pre>";*/