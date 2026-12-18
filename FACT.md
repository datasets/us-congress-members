# Fact sheet (for the fact check; excluded from DataHub sync)

```sh
python3 - <<'PY'
import csv
s={r['congress']:r for r in csv.DictReader(open('data/congress-summary.csv'))}
print({c:(s[c]['first_met'], s[c]['median_age'], s[c]['women'], s[c]['women_share'], s[c]['members']) for c in ('65','97','117','119')})
print('max median', max(s.values(), key=lambda r: float(r['median_age'] or 0))['congress'])
m=list(csv.DictReader(open('data/members.csv'))); print(len(m), sum(x['gender']=='F' for x in m), sum(not x['birthday'] for x in m))
PY
```

Expected: 97th (1981-01-05) median 49, 23 women of 548 (4.2%); 117th (2021-01-03) median 59.5 (the maximum); 119th (2025-01-03) median 58, 154 women of 540 (28.5%); 65th (1917-04-02) first woman (Jeannette Rankin). 12,771 members, 453 women, 542 without birthday ("about 540").
