<!-- Завдання 1. Аналіз HTTP-заголовків та статус-кодів -->

artyr@Arhivar:~$ curl -I http://github.com

Статус-код: 301 Moved Permanently
Location: https://github.com/
Протокол: HTTP/1.1
Content-Length: 0

<!-- Завдання 2. Робота з методами HTTP -->

Для виконання цієї частини я запустив python api.py, а в іншому терміналі виконав:

# POST: створення ресурсу (дані в тілі запиту)

$ curl -i -X POST http://localhost:5000/items \
 -H "Content-Type: application/json" \
 -d '{"title":"Купити молоко"}'

Відповідь:
HTTP/1.1 201 CREATED
Server: Werkzeug/3.1.3 Python/3.13.3
Date: Wed, 02 Dec 2026 11:55:05 GMT
Content-Type: application/json
Content-Length: 33
Connection: close

# GET: читання ресурсу

curl -i http://localhost:5000/items

Відповідь:
HTTP/1.1 200 OK
Server: Werkzeug/3.1.3 Python/3.13.3
Date: Wed, 02 Dec 2026 11:55:13 GMT
Content-Type: application/json
Content-Length: 35
Connection: close

[{"id":1,"title":"?????? ??????"}]

Різниця: в GET дані в В URL а в POST у тілі запиту , тому велика різниця в безпеці цих данних . Також важлива різниця в призначені адже ГЕТ для отримання даних і він їх не змінює а ПОСТ призначенний для створення , тому ГЕТ ідемпотентний , а ПОСТ ні адже повторне виконання створить дублікат або видасть помилку. Також ГЕТ може кешуватися а ПОСТ зазвичай ні.

<!-- Завдання 3. Перевірка TLS-сертифіката -->

artyr@Arhivar:~$ openssl s_client -connect wikipedia.org:443 -servername wikipedia.org </dev/null 2>/dev/null \
 | grep -E "issuer|Protocol|Cipher"
issuer=C = US, O = Let's Encrypt, CN = YE2
New, TLSv1.3, Cipher is TLS_AES_128_GCM_SHA256

Issuer: O = Let's Encrypt
Версія TLS: TLSv1.3
Cipher Suite: TLS_AES_128_GCM_SHA256

<!-- Завдання 4. Аналіз безпеки Cookies -->

artyr@Arhivar:~$ curl -sI https://stackoverflow.com | grep -i set-cookie
set-cookie: prov=806c4dab-fe01-454d-95d0-ac8f89f1df14; expires=Thu, 02 Dec 2027 12:03:36 GMT; domain=.stackoverflow.com; path=/; secure; samesite=none; httponly
set-cookie: **cflb=02DiuFA7zZL3enAQJD3AX8ZzvyzLcaG7uxKGiCuSphgQ4; HttpOnly; SameSite=None; Secure; Path=/; Expires=Thu, 03 Dec 2026 11:03:36 GMT
set-cookie: prov=806c4dab-fe01-454d-95d0-ac8f89f1df14; Path=/; HttpOnly; Domain=stackoverflow.com
set-cookie: **cf_bm=AVt5flesQ4z_zSp4Ng4KMod9YwxuRcVBr1WajYhZd0s-1796213016.4317722-1.0.1.1-cB5R4HGdF2fhNE0MVvHWWgxsIRASw7SkL9Yph3mggWzTDQF6hoqP5i_McQtq0D3dCOYFdzklrKX0_CyUXEtJSthtCKkxqEqzjAHXCi4JXu1UboOvwSOPECgVezx3A9jEGgSaSLqyJ2g8Ou58Lco1UEkHoRZTCFyBf1shXq6V7uk; HttpOnly; SameSite=None; Partitioned; Secure; Path=/; Domain=stackoverflow.com; Expires=Wed, 02 Dec 2026 12:33:36 GMT

Cookie ID: prov=806c4dab-fe01-454d-95d0-ac8f89f1df14
Атрибути: HttpOnly, Secure, SameSite=None
Domain: .stackoverflow.com, Path: /
Термін дії: до 02.12.2027

HttpOnly забороняє JavaScript читати cookie . Це захищає від крадіжки сесії через XSS тож навіть якщо зловмисник вставив на сторінку шкідливий скрипт, він не зможе прочитати ідентифікатор сесії й надіслати його собі.

Secure означає, що браузер надсилає cookie лише через HTTPS. Без цього cookie могла б піти відкритим HTTP, і її перехопили б у публічному Wi-Fi .
SameSite обмежує надсилання cookie при міжсайтових запитах і захищає від CSRF.

<!-- Завдання 5. Архітектурне моделювання -->

<!-- Сценарій А: Оновлення графіків цін у браузері користувача в реальному часі. -->

Я обрав WebSocket

Ось причини:

Постійне двостороннє з'єднання, сервер штовхає дані сам, без повторних запитів, потрібна постійна інформація в реальному часі.
Мінімум накладних витрат: немає нових заголовків і handshake на кожне оновлення, як при polling.
Підходить для оновлень щосекунди, а також якщо клієнт має щось надсилати.

Чому не звичайний HTTP-polling: зайве навантаження і затримка, бо кожен запит це новий цикл запит-відповідь.

<!-- Сценарій Б: Взаємодія між внутрішніми мікросервісами (білінг <-> облік).  -->

Я обрав gRPC

Ось причини:

Працює поверх HTTP/2 а це значить мультиплексування запитів в одному з'єднанні, менше затримок.
Дані у бінарному форматі Protocol Buffers: менші за JSON і швидше серіалізуються.
Підтримує стрімінг і генерацію клієнтів для багатьох мов.
