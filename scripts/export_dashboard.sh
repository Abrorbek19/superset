#!/bin/bash
# Superset dashboard'ni eksport qilib, GitHub'ga yuboradi
set -e
cd "$(dirname "$0")/.."   # loyiha papkasiga o'tish

URL=http://localhost:8088
ID=14                     # "Online do'kon sotuvi" dashboard raqami

# 1. Superset'ga kirish (token olish)
TOKEN=$(curl -s -X POST $URL/api/v1/security/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin","provider":"db"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# 2. Eski zip'larni o'chirib, yangilarini yuklab olish
rm -f dashboards/*.zip
curl -s -o dashboards/sotuv_dashboard_yaml.zip \
  -H "Authorization: Bearer $TOKEN" "$URL/api/v1/dashboard/export/?q=!($ID)"
curl -s -o dashboards/sotuv_dashboard_example.zip \
  -H "Authorization: Bearer $TOKEN" "$URL/api/v1/dashboard/$ID/export_as_example/"

# 3. GitHub'ga yuborish
git add dashboards
git commit -m "Dashboard yangilandi: $(date '+%Y-%m-%d %H:%M')" || echo "O'zgarish yo'q"
git push
echo "Tayyor: dashboard GitHub'ga yuborildi"