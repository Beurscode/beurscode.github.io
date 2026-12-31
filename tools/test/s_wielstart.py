# Het wiel begint nooit vlak bij het nieuwe getal (minstens een kwart draai). START=level LEVEL=4 VORIG=52 DOEL=55 SCENARIO=s_wielstart.py
for c in db['code']:
    if c['level'] == N - 1: c['getal'] = int(os.environ['VORIG'])
    if c['level'] == N: c['getal'] = int(os.environ['DOEL'])
exec(open('s_speel.py').read())
if p.get_by_role('button', name='Naar het getal').count(): p.get_by_role('button', name='Naar het getal').click(); p.wait_for_timeout(900)
s_ = int(p.locator('svg.wiel').get_attribute('aria-valuenow')); d_ = abs(s_ - int(os.environ['DOEL'])); d_ = min(d_, 100 - d_)
print('WIEL begint op', s_, '| doel', os.environ['DOEL'], '| afstand', d_); assert d_ >= 25
