#!/bin/bash
# every nekozame script in the image must at least parse (a typo stops the build
# here instead of reaching people). prints the ones that don't.
bad=0
for f in /usr/bin/nekozame* /usr/bin/ujust-nekozame* /usr/libexec/nekozame* /usr/lib/nekozame-setup/*.py; do
    [ -f "$f" ] || continue
    case "$(head -c 64 "$f" | head -1)" in
        *python*) python3 -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$f" 2>&1 || { echo "$f"; bad=1; } ;;
        *bash*|*/sh*) bash -n "$f" 2>&1 || { echo "$f"; bad=1; } ;;
        *) case "$f" in *.py) python3 -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$f" 2>&1 || { echo "$f"; bad=1; } ;; esac ;;
    esac
done
exit $bad
