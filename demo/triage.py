import json
cases=json.load(open('demo/cases.json'))
for c in cases:
    print(c['id'],c['type'],'screen: Watchman pending','human: analyst recommends, officer decides','audit: logged')
