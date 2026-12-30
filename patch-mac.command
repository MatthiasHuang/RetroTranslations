#!/bin/bash
if python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' >/dev/null 2>&1; then
    python3 -X utf8 -B "$(dirname "$0")/tools/patch.py" "$@"
    status=$?
else
    echo '請從 https://www.python.org/downloads/macos/ 安裝 Python 3.8 以上版本，再重新開啟本檔。'
    status=1
fi
if [[ -t 0 ]]; then
    read -r -p '按 Enter 關閉視窗。'
fi
exit "$status"
