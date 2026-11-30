#!/usr/bin/env bash
set -eu
psql -v ON_ERROR_STOP=1 -U postgres -d postgres <<'SQL'
\getenv role_password PASSWORD
CREATE ROLE odoo LOGIN PASSWORD :'role_password';
CREATE DATABASE nova_mobilya OWNER odoo TEMPLATE template0;
SQL
