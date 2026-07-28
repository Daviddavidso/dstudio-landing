<?php
/**
 * Приём заявок с лендинга D-STUDIO.
 * Кладётся в корень сайта рядом с index.html. Форма шлёт сюда POST через fetch().
 *
 * НАСТРОЙКА ПЕРЕД ЗАПУСКОМ:
 *   1) $TO      — почта, куда падают заявки.
 *   2) $FROM    — адрес отправителя на домене сайта (иначе письма уходят в спам).
 *   3) $TG_*    — опционально: дублирование заявки в Telegram.
 */

$TO      = 'hello@d-studio.ru';          // TODO: заменить на реальную почту клиента
$FROM    = 'noreply@d-studio.ru';        // TODO: адрес на домене сайта
$SUBJECT = 'Заявка с сайта D-STUDIO';

$TG_TOKEN = '';   // например '123456:AAF...' — оставьте пустым, чтобы выключить
$TG_CHAT  = '';   // например '-1001234567890'

// --------------------------------------------------------------------------

header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'error' => 'method_not_allowed'], JSON_UNESCAPED_UNICODE);
    exit;
}

function field(string $key, int $max = 500): string {
    $v = isset($_POST[$key]) ? (string) $_POST[$key] : '';
    $v = trim(strip_tags($v));
    $v = preg_replace('/[\r\n]+/u', ' ', $v);          // защита от инъекции заголовков письма
    return mb_substr($v, 0, $max);
}

$name    = field('name', 120);
$phone   = field('phone', 40);
$comment = field('comment', 1500);
$tariff  = field('tariff', 120);
$consent = isset($_POST['consent']);

$digits = preg_replace('/\D+/', '', $phone);

if ($name === '' || mb_strlen($digits) < 10 || !$consent) {
    http_response_code(422);
    echo json_encode(['ok' => false, 'error' => 'validation'], JSON_UNESCAPED_UNICODE);
    exit;
}

// простая защита от флуда: не чаще одной заявки в 20 секунд с одного IP
$flood = sys_get_temp_dir() . '/dstudio_' . md5($_SERVER['REMOTE_ADDR'] ?? 'cli');
if (file_exists($flood) && (time() - filemtime($flood)) < 20) {
    http_response_code(429);
    echo json_encode(['ok' => false, 'error' => 'too_many_requests'], JSON_UNESCAPED_UNICODE);
    exit;
}
@touch($flood);

$lines = [
    'Имя: ' . $name,
    'Телефон: ' . $phone,
];
if ($tariff !== '')  { $lines[] = 'Раздел: ' . $tariff; }
if ($comment !== '') { $lines[] = 'Комментарий: ' . $comment; }
$lines[] = '';
$lines[] = 'Страница: ' . ($_SERVER['HTTP_REFERER'] ?? '—');
$lines[] = 'IP: ' . ($_SERVER['REMOTE_ADDR'] ?? '—');
$lines[] = 'Время: ' . date('d.m.Y H:i');

$body = implode("\n", $lines);

$headers = implode("\r\n", [
    'From: D-STUDIO <' . $FROM . '>',
    'Reply-To: ' . $FROM,
    'Content-Type: text/plain; charset=UTF-8',
    'MIME-Version: 1.0',
]);

$sent = @mail($TO, '=?UTF-8?B?' . base64_encode($SUBJECT) . '?=', $body, $headers);

// дубль в Telegram (если заполнены токен и чат)
if ($TG_TOKEN !== '' && $TG_CHAT !== '') {
    @file_get_contents('https://api.telegram.org/bot' . $TG_TOKEN . '/sendMessage?' . http_build_query([
        'chat_id' => $TG_CHAT,
        'text'    => "🔔 " . $SUBJECT . "\n\n" . $body,
    ]));
}

// подстраховка: пишем заявку в файл, чтобы ничего не потерялось, если почта отвалилась
@file_put_contents(__DIR__ . '/leads.log', $body . "\n" . str_repeat('-', 40) . "\n", FILE_APPEND);

if (!$sent) {
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'mail_failed'], JSON_UNESCAPED_UNICODE);
    exit;
}

echo json_encode(['ok' => true], JSON_UNESCAPED_UNICODE);
