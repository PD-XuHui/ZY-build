# -*- coding: utf-8 -*-
"""创建/升级零外数据中台 SQLite，并写入两个账号。"""
from __future__ import annotations

from _common import connect, init_schema, seed_accounts, DB_PATH, table_counts


def main():
    conn = connect()
    init_schema(conn)
    seed_accounts(conn)
    print(f"DB: {DB_PATH}")
    for name, n in table_counts(conn).items():
        print(f"  {name}: {n}")
    conn.close()


if __name__ == "__main__":
    main()
