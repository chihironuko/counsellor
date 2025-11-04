#shellに関してのコメントは述べない
#!/usr/bin/env bash
set -x
set -eo pipefail

#psqlがインストール済みか否か
#postgresのコマンドラインクライアント。あらかじめ入れておく。
if ! [ -x "$(command -v psql)" ]; then
    echo >&2 "Error: psql is not installed."
    exit 1
fi

# 環境変数のデフォルト設定
DB_USER=${POSTGRES_USER:=postgres}
DB_PASSWORD="${POSTGRES_PASSWORD:=password}"
DB_NAME="${POSTGRES_DB:=moma}"
DB_PORT="${POSTGRES_PORT:=5432}"

# Dockerですでにコンテナを起動している場合もあるため、二重起動しないためにSKIP_DOCKER
if [[ -z "${SKIP_DOCKER}" ]]; then
    docker run \
        -e POSTGRES_USER="${DB_USER}" \
        -e POSTGRES_PASSWORD="${DB_PASSWORD}" \
        -e POSTGRES_DB="${DB_NAME}" \
        -p "${DB_PORT}":5432 \
        -d postgres \
        postgres -N 1000
fi

export PGPASSWORD="${DB_PASSWORD}"

# psqlを用いてDBに接続。
# オプションはhostname,user,port,database,command
until psql -h "localhost" -U "${DB_USER}" -p "${DB_PORT}" -d "postgres" -c '\q' 2>/dev/null; do
    >&2 echo "Postgres is still unavailable - sleeping"
    sleep 1
done

>&2 echo "Postgres is up and running on port ${DB_PORT}!"

# データベース作成（存在しない場合のみ）
psql -h "localhost" -U "${DB_USER}" -p "${DB_PORT}" -d "postgres" -tc \
    "SELECT 1 FROM pg_database WHERE datname = '${DB_NAME}'" | grep -q 1 || \
    psql -h "localhost" -U "${DB_USER}" -p "${DB_PORT}" -d "postgres" -c "CREATE DATABASE ${DB_NAME};"

>&2 echo "Database ${DB_NAME} is ready to use!"

# 初期化SQLファイルがある場合は自動実行
if [ -f "./migrations/init.sql" ]; then
    >&2 echo "Running initial SQL script ./migrations/init.sql..."
    psql -h "localhost" -U "${DB_USER}" -p "${DB_PORT}" -d "${DB_NAME}" -f ./migrations/init.sql
fi

>&2 echo "Postgres setup complete!"
