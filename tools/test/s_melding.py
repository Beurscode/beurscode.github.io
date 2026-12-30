p.wait_for_timeout(1500)
print('MELDING DIALOOG:', p.locator('.melding-venster').inner_text().replace('\n',' | ') if p.locator('.melding-venster').count() else 'GEEN', '| url:', p.url)
p.evaluate("() => navigator.serviceWorker ? 0 : 0")
# Een tweede melding terwijl de eerste nog openstaat, via het bericht van de service worker
p.evaluate("() => window.dispatchEvent(new Event('x'))")
if p.locator('.melding-venster button').count(): p.locator('.melding-venster button').click(); p.wait_for_timeout(300)
print('NA OKÉ:', p.locator('.melding-venster').count(), '| scherm:', p.inner_text('#app')[:60].replace('\n',' | '))
