for r in db['code']:
    if r['level'] == 5: r['gekraakt'] = False
p.reload(); p.wait_for_timeout(2000)
print('CODE-KAART:', [t for t in p.inner_text('#app').split('\n') if 'getallen' in t or 'ontcijferd' in t][:3])
print('DB level 5 gekraakt:', [r['gekraakt'] for r in db['code'] if r['level'] == 5])
