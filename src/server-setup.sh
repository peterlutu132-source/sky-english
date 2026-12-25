#!/bin/bash
# 在服务器上只需运行一次：每 5 分钟取一次新版网页。只复制 site/ 里的静态文件，不执行仓库里的任何程序。
set -e
command -v git >/dev/null && command -v rsync >/dev/null || { apt-get update -q; apt-get install -y git rsync; }
D=/opt/sky-english
[ -d $D/.git ] || git clone -q --depth 1 https://github.com/peterlutu132-source/sky-english $D
cat > /usr/local/bin/sky-english-update <<'S'
#!/bin/bash
set -e
exec 9>/run/sky-english.lock; flock -n 9 || exit 0
cd /opt/sky-english
git fetch -q --depth 1 origin main
git reset -q --hard FETCH_HEAD
[ -s site/index.html ] || exit 1
rsync -r --checksum --delete --no-links --chmod=D755,F644 site/ /var/www/english/
S
chmod 755 /usr/local/bin/sky-english-update
echo '*/5 * * * * root /usr/local/bin/sky-english-update >/dev/null 2>&1' > /etc/cron.d/sky-english
/usr/local/bin/sky-english-update
echo OK-AUTO
