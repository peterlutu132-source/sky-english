#!/bin/bash
# 在服务器上只需运行一次：装“时间关卡”小服务。独立网址、独立低权限账户，不改现有网站的配置；失败会自动还原。
set -e
C=/etc/caddy/Caddyfile; N=gate.139-180-184-99.sslip.io
[ -f $C ] && command -v caddy >/dev/null && systemctl is-active -q caddy || { echo "没找到系统里的 Caddy，什么都没改"; exit 1; }
[ -f /opt/sky-english/tools/gate.py ] || /usr/local/bin/sky-english-update
[ -f /opt/sky-english/tools/gate.py ] || { echo "还没同步到最新文件，过 5 分钟再运行一次"; exit 1; }
if ss -ltn | grep -q '127.0.0.1:8791 ' && [ ! -f /etc/systemd/system/sky-gate.service ]; then echo "8791 端口被占用，什么都没改"; exit 1; fi
install -m 644 -o root /opt/sky-english/tools/gate.py /usr/local/lib/sky-gate.py
cat > /etc/systemd/system/sky-gate.service <<'S'
[Unit]
Description=SKY Power time gate
After=network.target
[Service]
ExecStart=/usr/bin/python3 -I /usr/local/lib/sky-gate.py
DynamicUser=yes
StateDirectory=sky-gate
Restart=always
RestartSec=3
MemoryMax=80M
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
[Install]
WantedBy=multi-user.target
S
systemctl daemon-reload; systemctl enable -q sky-gate; systemctl restart sky-gate; sleep 2
[ "$(curl -s -m 5 http://127.0.0.1:8791/ping)" = OK ] || { echo "服务没启动起来"; exit 1; }
if ! grep -q "^$N" $C; then
  cp -p $C $C.before-gate
  printf '\n%s {\n\treverse_proxy 127.0.0.1:8791\n}\n' "$N" >> $C
  if ! caddy validate --config $C --adapter caddyfile >/dev/null 2>&1 || ! systemctl reload caddy; then cp -p $C.before-gate $C; systemctl reload caddy || true; echo "网址配置没通过，已还原"; exit 1; fi
fi
for i in $(seq 12); do [ "$(curl -s -m 5 https://$N/ping)" = OK ] && { echo OK-GATE; exit 0; }; sleep 5; done
echo "服务装好了，但网址证书还没好，等几分钟再试"
