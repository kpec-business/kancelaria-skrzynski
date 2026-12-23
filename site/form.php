<?php
declare(strict_types=1);

$allowedHosts = ['kancelariaskrzynski.pl', 'www.kancelariaskrzynski.pl', 'localhost', '127.0.0.1'];
$topics = [
    'Zadania zlecone JST', 'Finanse samorządu', 'Kredyty frankowe', 'Kredyty w euro, funtach, dolarach',
    'Kredyty z WIBOR-em', 'POLSTR zamiast WIBOR', 'Sankcja kredytu darmowego', 'Służebność przesyłu',
    'Gospodarka nieruchomościami', 'Umowy o roboty budowlane', 'Prawo spółek', 'Analiza finansowa podmiotów',
    'Sprawy sądowe', 'Błędy w sztuce medycznej', 'Inna sprawa',
];

$wantsJson = isset($_SERVER['HTTP_ACCEPT']) && stripos($_SERVER['HTTP_ACCEPT'], 'application/json') !== false;

function respond(bool $ok, string $message, int $code, bool $json): void
{
    http_response_code($code);
    if ($json) {
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode(['ok' => $ok, 'error' => $ok ? '' : $message], JSON_UNESCAPED_UNICODE);
        exit;
    }
    if ($ok) {
        header('Location: /dziekujemy/', true, 303);
        exit;
    }
    header('Content-Type: text/html; charset=utf-8');
    echo '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Błąd formularza</title></head><body style="font-family:sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem"><h1>Nie wysłano wiadomości</h1><p>'
        . htmlspecialchars($message, ENT_QUOTES, 'UTF-8')
        . '</p><p><a href="/kontakt/">Wróć do formularza</a></p></body></html>';
    exit;
}

function clean(string $v, int $max): string
{
    $v = str_replace(["\r", "\n", "\0"], ' ', $v);
    $v = trim(preg_replace('/\s+/u', ' ', $v) ?? '');
    return mb_substr($v, 0, $max);
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    respond(false, 'Nieprawidłowe żądanie.', 405, $wantsJson);
}

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '') {
    $host = parse_url($origin, PHP_URL_HOST) ?: '';
    if (!in_array($host, $allowedHosts, true)) {
        respond(false, 'Nieprawidłowe żądanie.', 403, $wantsJson);
    }
}

if (!empty($_POST['website'])) {
    respond(true, '', 200, $wantsJson);
}

$ts = (int) ($_POST['ts'] ?? 0);
if ($ts > 0 && (time() - intdiv($ts, 1000)) < 3) {
    respond(false, 'Formularz wysłano zbyt szybko. Spróbuj ponownie.', 429, $wantsJson);
}

$ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
$rateFile = sys_get_temp_dir() . DIRECTORY_SEPARATOR . 'ks_rate_' . md5($ip) . '.json';
$now = time();
$hits = [];
if (is_file($rateFile)) {
    $decoded = json_decode((string) file_get_contents($rateFile), true);
    if (is_array($decoded)) {
        $hits = array_values(array_filter($decoded, static fn($t) => is_int($t) && $t > $now - 3600));
    }
}
if (count($hits) >= 5) {
    respond(false, 'Przekroczono limit wiadomości. Spróbuj ponownie później lub napisz na adres e-mail kancelarii.', 429, $wantsJson);
}

$name = clean((string) ($_POST['name'] ?? ''), 100);
$email = clean((string) ($_POST['email'] ?? ''), 150);
$phoneRaw = clean((string) ($_POST['phone'] ?? ''), 30);
$topic = clean((string) ($_POST['topic'] ?? ''), 80);
$message = trim(str_replace("\0", '', (string) ($_POST['message'] ?? '')));
$message = mb_substr($message, 0, 4000);
$consent = ($_POST['consent'] ?? '') === '1';

$errors = [];
if (mb_strlen($name) < 2) {
    $errors[] = 'Podaj imię i nazwisko.';
}
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    $errors[] = 'Podaj poprawny adres e-mail.';
}
$phone = '';
if ($phoneRaw !== '') {
    $digits = preg_replace('/[^\d+]/', '', $phoneRaw) ?? '';
    $plain = ltrim($digits, '+');
    if (strlen($plain) < 9 || strlen($plain) > 15) {
        $errors[] = 'Podaj poprawny numer telefonu.';
    } else {
        if (strlen($plain) === 9) {
            $plain = '48' . $plain;
        }
        $phone = '+' . $plain;
    }
}
if (!in_array($topic, $topics, true)) {
    $topic = 'Inna sprawa';
}
if (mb_strlen($message) < 10) {
    $errors[] = 'Opisz sprawę w co najmniej 10 znakach.';
}
if (!$consent) {
    $errors[] = 'Zaznacz zgodę na przetwarzanie danych.';
}
if ($errors) {
    respond(false, implode(' ', $errors), 422, $wantsJson);
}

$cfg = [];
$cfgFile = dirname(__DIR__, 2) . '/form-config.php';
if (is_file($cfgFile)) {
    $loaded = require $cfgFile;
    if (is_array($loaded)) {
        $cfg = $loaded;
    }
}
$to = $cfg['to'] ?? 'sekretariat@kancelariaskrzynski.pl';
$from = $cfg['from'] ?? 'formularz@kancelariaskrzynski.pl';

$hits[] = $now;
@file_put_contents($rateFile, json_encode($hits), LOCK_EX);

$record = [
    'time' => date('c'),
    'ip' => $ip,
    'name' => $name,
    'email' => $email,
    'phone' => $phone,
    'topic' => $topic,
    'message' => $message,
];
$logFile = dirname(__DIR__, 2) . '/form-submissions.log';
$logged = @file_put_contents($logFile, json_encode($record, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX) !== false;
if ($logged) {
    @chmod($logFile, 0600);
}

$subject = '=?UTF-8?B?' . base64_encode('Zapytanie ze strony: ' . $topic) . '?=';
$bodyText = "Imię i nazwisko: $name\nE-mail: $email\nTelefon: " . ($phone !== '' ? $phone : 'brak') . "\nTemat: $topic\n\n$message\n";
$headers = [
    'From: ' . $from,
    'Reply-To: ' . $email,
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
];
$mailed = @mail($to, $subject, $bodyText, implode("\r\n", $headers));

if ($mailed || $logged) {
    respond(true, '', 200, $wantsJson);
}
respond(false, 'Nie udało się wysłać wiadomości. Napisz bezpośrednio na adres sekretariat@kancelariaskrzynski.pl.', 500, $wantsJson);
