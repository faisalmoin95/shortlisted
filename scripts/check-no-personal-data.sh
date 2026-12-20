#!/usr/bin/env bash
# Run before every commit or pull request. Fails if anything that looks like real personal data
# (emails, phone numbers, ID-like numbers) slipped into the repo. Example placeholders are allowed.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
emails=$(grep -rEoh '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}' --exclude-dir=.git --exclude-dir=dist . | grep -vE '@example\.com$|@company\.com$' | sort -u)
[ -n "$emails" ] && { echo "Email addresses found:"; echo "$emails"; fail=1; }
phones=$(grep -rEn '\+?[0-9]{3}[ -]?[0-9]{2}[ -]?[0-9]{3}[ -]?[0-9]{4}' --exclude-dir=.git --exclude-dir=dist . | grep -v '555' )
[ -n "$phones" ] && { echo "Phone-like numbers found:"; echo "$phones"; fail=1; }
if [ -f scripts/private-terms.txt ]; then
  while IFS= read -r t; do [ -z "$t" ] && continue; grep -rIil --exclude-dir=.git --exclude=private-terms.txt -- "$t" . && { echo "Private term found: $t"; fail=1; }; done < scripts/private-terms.txt
fi
[ $fail = 0 ] && echo "No personal data found." ; exit $fail
