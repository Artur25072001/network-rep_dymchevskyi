<!-- Завдання 1. Аналіз відкритих портів -->

artyr@Arhivar:~$ ss -tuln

1. 127.0.0.54:53 : 1.udp 2.53 3. UNCONN
2. 0.0.0.0:80 : 1.tcp 2.80 3.LISTEN
3. 127.0.0.54:53 : 1.tcp 2.53 3.LISTEN

<!-- Завдання 2. Аналіз процесів, що слухають порти -->

artyr@Arhivar:~$ sudo ss -tulpn

Процес: systemd-resolve (systemd-resolved)
PID: 197
Порт: 53
Процес: nginx
PID: 266
Порт: 80
Процес: systemd
PID: 1
Порт: 22

<!-- Завдання 3. Перевірка TCP-з’єднання  -->

artyr@Arhivar:~$ nc -vz google.com 80
Connection to google.com (74.125.197.102) 80 port [tcp/http] succeeded!

<!-- чи встановлюється TCP-з’єднання? -->

Так

<!-- який порт використовується? -->

80

<!-- Завдання 4. Порівняння TCP vs UDP -->

artyr@Arhivar:~$ nc -u -vz 8.8.8.8 53
Connection to 8.8.8.8 53 port [udp/domain] succeeded!

artyr@Arhivar:~$ nc -vz 8.8.8.8 53
Connection to 8.8.8.8 53 port [tcp/domain] succeeded!

<!-- записати та порівняти результат -->

перша команда використовувала udp, а друга - tcp

<!-- зафіксувати різницю в поведінц -->

tcp набагато швидше підключалось ніж udp

<!-- Завдання 5. DNS резолвінг -->

artyr@Arhivar:~$ nslookup www.edu.goit.global
Server: 10.255.255.254
Address: 10.255.255.254#53

Non-authoritative answer:
www.edu.goit.global canonical name = cname.vercel-dns.com.
Name: cname.vercel-dns.com
Address: 66.33.60.66
Name: cname.vercel-dns.com
Address: 76.76.21.142

Домен:www.edu.goit.global
IP: 66.33.60.66 , 76.76.21.142
DNS сервер: 10.255.255.254
