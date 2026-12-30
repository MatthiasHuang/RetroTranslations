#!/bin/bash
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then
    echo '請用發行版的官方套件管理員安裝 Python 3.8 以上版本（例如 Ubuntu：sudo apt install python3），再重新執行。'
    exit 1
fi
exec python3 -X utf8 -B "$(dirname "$0")/tools/patch.py" "$@"
