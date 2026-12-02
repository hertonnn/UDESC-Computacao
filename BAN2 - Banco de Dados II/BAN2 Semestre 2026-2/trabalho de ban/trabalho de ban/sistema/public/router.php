<?php
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$file = realpath(__DIR__ . $path);
if (str_starts_with($path, '/assets/') && $file && str_starts_with($file, realpath(__DIR__ . '/assets') . DIRECTORY_SEPARATOR) && is_file($file)) return false;
require __DIR__ . '/index.php';
