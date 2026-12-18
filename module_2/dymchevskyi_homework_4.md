<!-- Завдання 1. Таблиця маршрутизації -->

Команда ip route:

default via 192.168.2.1 dev eth2 proto kernel metric 35
172.17.0.0/16 dev docker0 proto kernel scope link src 172.17.0.1 linkdown
192.168.2.0/24 dev eth2 proto kernel scope link metric 291
192.168.2.1 dev eth2 proto kernel scope link metric 35

Default route: default via 192.168.2.1 dev eth2 proto kernel metric 35

Default Gateway: 192.168.2.1

Мережевий інтерфейс: eth2

Що означає default via ...: це маршрут за замовчуванням. Він працює, коли для адреси призначення немає більш точного маршруту. Наприклад, адреса з інтернету не входить у мою локальну мережу 192.168.2.0/24, тому система не знає, куди її слати напряму, і віддає пакет шлюзу 192.168.2.1 (це роутер). via — це адреса наступного вузла, dev — інтерфейс, через який пакет піде. Далі роутер сам вирішує, куди його пересилати. Весь трафік поза локальною мережею іде через eth2. Трафік у 192.168.2.0/24 іде напряму, без шлюзу.

<!-- Завдання 2. Ланцюги firewall -->

Команда sudo iptables -L -n:

# Table `filter' contains incompatible base-chains, use 'nft' tool to list them.

Chain INPUT (policy ACCEPT)
target prot opt source destination

Chain FORWARD (policy ACCEPT)
target prot opt source destination
DOCKER-USER 0 -- 0.0.0.0/0 0.0.0.0/0
DOCKER-FORWARD 0 -- 0.0.0.0/0 0.0.0.0/0

Chain OUTPUT (policy ACCEPT)
target prot opt source destination

Chain DOCKER (1 references)
target prot opt source destination
DROP 0 -- 0.0.0.0/0 0.0.0.0/0

Chain DOCKER-BRIDGE (1 references)
target prot opt source destination
DOCKER 0 -- 0.0.0.0/0 0.0.0.0/0

Chain DOCKER-CT (1 references)
target prot opt source destination
ACCEPT 0 -- 0.0.0.0/0 0.0.0.0/0 ctstate RELATED,ESTABLISHED

Chain DOCKER-FORWARD (1 references)
target prot opt source destination
DOCKER-CT 0 -- 0.0.0.0/0 0.0.0.0/0
DOCKER-INTERNAL 0 -- 0.0.0.0/0 0.0.0.0/0
DOCKER-BRIDGE 0 -- 0.0.0.0/0 0.0.0.0/0
ACCEPT 0 -- 0.0.0.0/0 0.0.0.0/0

Chain DOCKER-INTERNAL (1 references)
target prot opt source destination

Chain DOCKER-USER (1 references)
target prot opt source destination

Три основні ланцюги в таблиці filter: INPUT, FORWARD, OUTPUT. Решта (DOCKER, DOCKER-USER, DOCKER-FORWARD тощо) — це ланцюги, які створив сам Docker.

Default policy для INPUT: ACCEPT. Тобто якщо пакет не підпав під жодне правило, його пропускають.

Різниця між INPUT і FORWARD: в INPUT потрапляють пакети, які призначені самому цьому хосту а у FORWARD потрапляють транзитні пакети, які хост не собі приймає, а пересилає далі, як роутер. Для Docker це трафік між хостом і контейнерами, тому саме у FORWARD Docker додає свої ланцюги.

Зверху iptables ще написав, що частину базових ланцюгів видно тільки через nft. Це нормально для нових систем, де iptables працює поверх nftables.

<!-- Завдання 3. Мережева ізоляція в Docker -->

Запускаю контейнер і дивлюсь docker inspect:

$ docker run -d --name test-net nginx
ba88cd006215fba209758ccb7b8e87ac1e388f97426f64157518cfd9eee2fce3

Секція NetworkSettings з docker inspect test-net:

"NetworkSettings": {
"SandboxID": "f7389dcc90c9eeefb858fbfba4f2b456c928b5eea58b3c8a6ce9f0b1f53a9764",
"SandboxKey": "/var/run/docker/netns/f7389dcc90c9",
"Ports": {
"80/tcp": null
},
"Networks": {
"bridge": {
"IPAMConfig": null,
"Links": null,
"Aliases": null,
"DriverOpts": null,
"GwPriority": 0,
"NetworkID": "b6cb0b9f4a840fc29990455f8b8ef664c466dc193df539230ea34e7d396d5c4d",
"EndpointID": "be4a74011c7946d97aa45abbbc75258a0db5797329f321c27589f1c57cc98068",
"Gateway": "172.17.0.1",
"IPAddress": "172.17.0.2",
"MacAddress": "b2:64:27:08:91:c1",
"IPPrefixLen": 16,
"IPv6Gateway": "",
"GlobalIPv6Address": "",
"GlobalIPv6PrefixLen": 0,
"DNSNames": null
}
}
}

IPAddress контейнера: 172.17.0.2 (шлюз 172.17.0.1, це адреса мосту docker0)

Docker network: bridge

Чому цей IP недоступний з інтернету: 172.17.0.2 — приватна адреса (діапазон 172.16.0.0/12), такі адреси в інтернеті не маршрутизуються. До того ж контейнер сидить у своєму network namespace за віртуальним мостом docker0, і ззовні про цю підмережу ніхто не знає. Також я не вказував -p, тому порт нікуди не прокинутий і правила NAT для вхідного трафіку немає. Контейнер може виходити в інтернет (через MASQUERADE), а от зайти до нього ззовні не можна.

% Завдання 4. Port Mapping та NAT
$ docker run -d -p 8080:80 --name web-server nginx
2e791bda709fa65d4e58a0e2e042cb1f82a69e74dce80c6d8e0a9feaefd23fa7

Перевірка через curl:

$ curl -I localhost:8080
HTTP/1.1 200 OK
Server: nginx/1.31.11
Date: Fri, 18 Dec 2026 12:24:20 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Wed, 02 Dec 2026 17:52:24 GMT
Connection: keep-alive
ETag: "6b105ad8-380"
Accept-Ranges: bytes
$ curl -s localhost:8080 | head -n 8

<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<style>
html { color-scheme: light dark; }
body { width: 35em; margin: 0 auto;
font-family: Tahoma, Verdana, Arial, sans-serif; }

Результат curl: HTTP/1.1 200 OK, nginx відповідає на порту 8080.

NAT-правила, sudo iptables -t nat -L -n:

# Table `nat' contains incompatible base-chains, use 'nft' tool to list them.

Chain PREROUTING (policy ACCEPT)
target prot opt source destination
DOCKER 0 -- 0.0.0.0/0 0.0.0.0/0 ADDRTYPE match dst-type LOCAL

Chain INPUT (policy ACCEPT)
target prot opt source destination

Chain OUTPUT (policy ACCEPT)
target prot opt source destination
DOCKER 0 -- 0.0.0.0/0 !127.0.0.0/8 ADDRTYPE match dst-type LOCAL

Chain POSTROUTING (policy ACCEPT)
target prot opt source destination
MASQUERADE 0 -- 172.17.0.0/16 0.0.0.0/0

Chain DOCKER (2 references)
target prot opt source destination
RETURN 0 -- 0.0.0.0/0 127.0.0.0/8
DNAT 6 -- 0.0.0.0/0 0.0.0.0/0 tcp dpt:8080 to:172.17.0.3:80

Результат iptables, потрібний рядок (знайшов через sudo iptables -t nat -L DOCKER -n | grep 8080):

DNAT 6 -- 0.0.0.0/0 0.0.0.0/0 tcp dpt:8080 to:172.17.0.3:80

Логіка: контейнер має приватну адресу 172.17.0.3, тому ззовні до нього не достукатись. Коли я запустив його з -p 8080:80, Docker додав правило DNAT. Далі все відбувається так:

Клієнт шле запит на адресу хоста, порт 8080.
Пакет заходить у ланцюг PREROUTING, правило там відправляє його в ланцюг DOCKER це якщо адреса призначення локальна, тобто це адреса самого хоста.
У ланцюгу DOCKER спрацьовує DNAT: адреса призначення міняється з хост:8080 на 172.17.0.3:80.
Тепер це вже транзитний пакет, він іде через міст docker0 у контейнер, де його приймає nginx на порту 80.
Відповідь повертається назад, і завдяки відстеженню з'єднань адреса знову підміняється на хост:8080. Клієнт бачить відповідь від хоста і не знає про контейнер.

Правило MASQUERADE в POSTROUTING працює в інший бік: воно підміняє адресу контейнера на адресу хоста, коли контейнер сам ходить в інтернет.

<!-- Завдання 5. Kubernetes: Pod vs Service -->

Контейнери в одному Pod мають спільний мережевий namespace, тобто в них одна IP-адреса, один набір портів і один loopback. Тому для них localhost спільний, і один контейнер може звернутись до іншого як localhost:порт. Через це два контейнери в одному Pod не можуть слухати один порт.

<!--  -->

IP-адреса Pod не постійна: Pod можуть перезапускатись, масштабуватись, переїжджати на інший вузол, і адреса щоразу нова. Крім того, реплік може бути кілька. Service дає одну стабільну адресу і DNS-ім'я, знаходить потрібні Pod за мітками і розподіляє між ними навантаження. Клієнту не треба знати, які саме Pod зараз живі.

<!--  -->

kube-proxy працює на кожному вузлі. Він стежить за API-сервером, і коли змінюються Service або список Pod за ними, оновлює правила на вузлі (iptables або IPVS). Ці правила перехоплюють трафік на ClusterIP і через DNAT перенаправляють його на IP одного з Pod. ClusterIP — віртуальна адреса, її немає ні на одному інтерфейсі, тому без правил kube-proxy вона б не працювала. Це той самий DNAT, що ми бачили в завданні 4, тільки Kubernetes налаштовує його автоматично.
