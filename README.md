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
GitHub Actions -työnkulku `.github/workflows/availability.yml` yrittää päivitystä 10 minuutin
välein (GitHub jättää osan ajoista väliin) skriptillä `tools/fetch_availability.py`, joka hakee varaukset iCal-kalentereista.

- Kalenterien iCal-osoitteet ovat repon salaisuudessa `ICAL_URLS` (Settings → Secrets and variables → Actions).
  Useampi osoite erotellaan rivinvaihdolla.
- Tiedostoon tallentuu vain varattujen öiden päivämäärät, ei vieraiden nimiä eikä tapahtumien otsikoita.
- Päivityksen voi ajaa heti: Actions → Päivitä saatavuus ja revontuliennuste → Run workflow.

## Revontuliennuste (Talvi-sivu)

Talvi-sivun ennuste ja etusivun linkki lukevat tiedoston `assets/aurora.json`. Sama työnkulku kuin
saatavuudella (`.github/workflows/availability.yml`) päivittää sen noin kolmen tunnin välein (GitHubin ruuhkassa harvemmin) skriptillä `tools/fetch_aurora.py`.

- Aktiivisuus: NOAA SWPC:n Kp-ennuste. Pilvisyys: Ilmatieteen laitoksen avoin data (CC BY 4.0, lähde mainitaan sivulla).
- Arvion rajat (Kp, pilvisyys, pimeys) ovat vakioina skriptin alussa.
- Etusivun linkki näkyy vain, kun tulevan yön mahdollisuus on hyvä.
- Ennuste piiloutuu, kun öitä ei ole tarpeeksi pimeinä (noin huhtikuun lopusta elokuun puoliväliin) tai kun tiedot ovat yli 24 tuntia vanhoja.

## Kävijäseuranta (Umami)

Sivusto käyttää [Umami Cloudin](https://cloud.umami.is) ilmaisversiota. Umami ei käytä evästeitä eikä tallenna henkilötietoja, joten evästebanneria ei tarvita.

- Aseta Umamin Website ID muuttujaan `UMAMI_WEBSITE_ID` tiedostossa `tools/build.py` ja aja `python3 tools/build.py`. Tyhjänä seurantaskriptiä ei lisätä sivuille.
- Skripti laskee käynnit vain osoitteesta `SITE_URL` (esikatselut ja paikalliset testit eivät näy tilastoissa).
- Painikkeiden painallukset näkyvät Umamissa kohdassa Events:
  - `Airbnb` ja `Booking.com`: siirtyminen varauskanavaan
  - `Varaa-sivulle`: sivuston omat Varaa-painikkeet
  - `Sähköposti`: sähköpostiosoitteen näyttäminen
  - Ominaisuus `kohta` kertoo, missä painike oli (esim. `varaa-sivu`, `arviot`, `yläpalkki`, `alapalkki`).
