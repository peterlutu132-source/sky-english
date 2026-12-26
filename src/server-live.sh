#!/bin/bash
# 在服务器上只需运行一次：每半小时抓一次快讯标题。
# 抓取程序是安装时的固定副本，以最低权限的 nobody 账户运行，只能写 live.json 这一个文件；仓库以后改动不会自动替换它。
set -e
W=/var/www/english; U=/usr/local/bin/sky-english-update
[ -d $W ] && [ -f $U ] && [ -f /opt/sky-english/tools/live.py ]
command -v python3 >/dev/null || { apt-get update -q; apt-get install -y python3; }
install -m 644 -o root /opt/sky-english/tools/live.py /usr/local/lib/sky-live.py
grep -q 'exclude=/live.json' $U || sed -i 's#rsync -r --checksum --delete#rsync -r --checksum --delete --exclude=/live.json#' $U
grep -q 'exclude=/live.json' $U
[ -f $W/live.json ] || echo '{"at":0,"src":{},"items":[]}' > $W/live.json
chown nobody $W/live.json; chmod 644 $W/live.json
echo '7,37 * * * * nobody /usr/bin/python3 -I /usr/local/lib/sky-live.py /var/www/english/live.json >/dev/null 2>&1' > /etc/cron.d/sky-live
su -s /bin/bash nobody -c '/usr/bin/python3 -I /usr/local/lib/sky-live.py /var/www/english/live.json'
echo OK-LIVE
