# Ylläs Kajo – markkinointisivusto

Kaksikielinen (fi/en) staattinen sivusto GitHub Pagesiin. Tyyli noudattaa Ylläs Kajon mökkikirjaa.

- Suomenkieliset sivut: juuri (`index.html`, `mokki.html`, `kesa.html`, `talvi.html`, `varaa.html`)
- Englanninkieliset sivut: `en/`
- Tekstit, palautteet ja linkit: `tools/build.py`
- Tyylit: `assets/site.css`, kuvat: `assets/img/`

## Muokkaus

1. Muokkaa sisältöä tiedostossa `tools/build.py`.
2. Aja `python3 tools/build.py` – sivut päivittyvät.
3. Commitoi ja pushaa.

Luonnostila: aseta `DRAFT = True` tiedostossa `tools/build.py`, niin sivuille tulee `noindex` ja LUONNOS-merkki.

## Saatavuuskalenteri (Varaa-sivu)

Varaa-sivun kalenteri lukee varatut yöt tiedostosta `assets/availability.json`.
GitHub Actions -työnkulku `.github/workflows/availability.yml` päivittää sen kerran tunnissa
skriptillä `tools/fetch_availability.py`, joka hakee varaukset iCal-kalentereista.

- Kalenterien iCal-osoitteet ovat repon salaisuudessa `ICAL_URLS` (Settings → Secrets and variables → Actions).
  Useampi osoite erotellaan rivinvaihdolla.
- Tiedostoon tallentuu vain varattujen öiden päivämäärät, ei vieraiden nimiä eikä tapahtumien otsikoita.
- Päivityksen voi ajaa heti: Actions → Päivitä saatavuus → Run workflow.

## Kävijäseuranta (Umami)

Sivusto käyttää [Umami Cloudin](https://cloud.umami.is) ilmaisversiota. Umami ei käytä evästeitä eikä tallenna henkilötietoja, joten evästebanneria ei tarvita.

- Aseta Umamin Website ID muuttujaan `UMAMI_WEBSITE_ID` tiedostossa `tools/build.py` ja aja `python3 tools/build.py`. Tyhjänä seurantaskriptiä ei lisätä sivuille.
- Skripti laskee käynnit vain osoitteesta `SITE_URL` (esikatselut ja paikalliset testit eivät näy tilastoissa).
- Painikkeiden painallukset näkyvät Umamissa kohdassa Events:
  - `Airbnb` ja `Booking.com`: siirtyminen varauskanavaan
  - `Varaa-sivulle`: sivuston omat Varaa-painikkeet
  - `Sähköposti`: sähköpostiosoitteen näyttäminen
  - Ominaisuus `kohta` kertoo, missä painike oli (esim. `varaa-sivu`, `arviot`, `yläpalkki`, `alapalkki`).
