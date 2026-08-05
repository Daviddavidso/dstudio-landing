#!/usr/bin/env bash
# Заливка витрины на хостинг reg.ru по FTP.
#
# Логин и пароль лежат ОТДЕЛЬНО, в ~/.dstudio-ftp (chmod 600) — в репозиторий
# они попасть не должны, репозиторий публичный. Формат файла:
#   FTP_HOST=31.31.196.177
#   FTP_USER=uXXXXXXX
#   FTP_PASS=...
#
# Запуск:  bash deploy.sh            — залить на все домены из DOMAINS
#          bash deploy.sh домен.ru   — залить только на один
set -euo pipefail

CREDS="$HOME/.dstudio-ftp"
[ -f "$CREDS" ] || { echo "нет файла с доступами: $CREDS"; exit 1; }
set -a; . "$CREDS"; set +a

DOMAINS=${1:-"sameparthner.ru sameparthner.online"}

# Что именно уезжает на хост. Всё остальное (README, tools, исходники
# иллюстраций) на боевом не нужно.
FILES=(index.html privacy.html css/style.css js/main.js img/favicon.svg img/hero.svg)
LOGOS=(img/logos/*.png)

cd "$(dirname "$0")"

for domain in $DOMAINS; do
  echo "== $domain"
  for f in "${FILES[@]}" "${LOGOS[@]}"; do
    curl -sS --max-time 120 --ftp-create-dirs -T "$f" \
         "ftp://$FTP_HOST/www/$domain/$f" --user "$FTP_USER:$FTP_PASS"
    echo "   $f"
  done
done

echo
echo "готово. проверьте:"
for domain in $DOMAINS; do echo "  https://$domain/"; done
