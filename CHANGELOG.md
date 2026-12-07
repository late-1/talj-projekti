# Muutosloki

## 1.12.0 - 2026-12-07

### Ominaisuudet

- Ylläpitäjä (admin): luodaan komennolla `uv run python src/admin.py admin`.
  Yläpalkissa on `add`- ja `view`-linkkien sijaan `users`, jolla listataan
  kaikki käyttäjät viitemäärineen ja poistetaan tavallisia käyttäjiä
  kaikkine viitteineen (vahvistuksella). Ylläpitäjällä ei ole viitteitä

### Muutokset

- Tietokannan `users`-tauluun tulee uusi sarake `is_admin`. Klusterilla
  taulut päivitetään datan säilyttäen ja ylläpitäjä luodaan käsin (ks.
  arkkitehtuurikuvauksen luku 11)

### Laadunvarmistus

- Yksikkötestien kattavuus on 100 %: uudet testit nimille, viittaustyylien
  harvinaisille tapauksille, tietokannan virheille ja käyttäjän poistolle
  kokonaan tai ei lainkaan. Komentorivilohkot on jätetty pois mittauksesta

## 1.11.0 - 2026-12-06

### Ominaisuudet

- Profiilisivu: salasanan vaihto, oman käyttäjätunnuksen poisto kaikkine
  viitteineen, tageineen ja muistiinpanoineen (salasanalla ja
  vahvistuksella) sekä teeman valinta

### Muutokset

- Yläpalkin `theme`-valikon tilalla on `profile`, ja teema valitaan
  profiilisivun alimmasta osiosta
- Tietokannan rakenne ei muutu, joten klusterilla ei tarvita toimenpiteitä

## 1.10.0 - 2026-12-06

### Ominaisuudet

- Viitteen tietojen täyttö DOI:lla: lisäyssivun ylimpään kenttään annetaan
  DOI tai doi.org- tai ACM-linkki, ja `autofill` hakee doi.org:sta viitteen
  tyypin ja kentät lomakkeelle tarkistettaviksi

### Muutokset

- Tietokannan rakenne ei muutu, joten klusterilla ei tarvita toimenpiteitä

## 1.9.0 - 2026-12-04

### Ominaisuudet

- Viitteen sivun `apa`-painikkeen tilalla on `cite`, joka näyttää viitteen
  tyyleillä APA, Chicago, Harvard, IEEE ja MLA, kukin kopioitavissa
  `copy`-painikkeella. APA-viitteessä etunimistä näytetään nimikirjaimet

## 1.8.0 - 2026-12-04

### Ominaisuudet

- Tagien lisäys kerralla kaikkiin valittuihin viitteisiin: `add tags`
  -painike avaa valittujen viitteiden painikkeiden alle laatikon, johon tagit
  kirjoitetaan kuten lisäyssivulla, ja `save` lisää ne

## 1.7.0 - 2026-12-04

### Ominaisuudet

- Listauksen `all tags` -painike näyttää käyttäjän kaikki tagit hakukentän
  alle aukeavassa laatikossa. Tagin klikkaus listaa viitteet, joissa tagi on,
  ja laatikon kentällä tagit voi suodattaa (`×` tyhjentää kentän)

### Muutokset

- Arkkitehtuurikuvaus on siirretty tiedostoon `docs/arkkitehtuurikuvaus.md`

### Laadunvarmistus

- Storyjen hyväksymisehdot on kirjattu Robot-tiedostojen alkuun
  (`Documentation`), ja backlogista linkitetään niihin
- Uudet Robot-testit: avain toimittajasta, pilkku tagissa, laatikot ilman
  JavaScriptiä ja `copy bibtex` muokkauksen aikana
- Korjattu epävakaa tagitesti, joka joskus kaatui CI:ssä
- Yksikkötestien kattavuus lähetetään CI:ssä Codecoviin, ja README:ssä on
  kattavuusmerkki

## 1.6.1 - 2026-11-30

### Muutokset

- Projekti on julkaistu MIT-lisenssillä (`LICENSE`)

## 1.6.0 - 2026-11-30

### Ominaisuudet

- Väriteemat `dark`, `light`, `purple`, `blue` ja `green`: teema valitaan
  yläpalkin `theme`-valikosta `log out` -painikkeen vasemmalta puolelta.
  Oletuksena on `light`, ja valinta säilyy selaimessa (eväste)
- Teeman vaihto palaa samalle sivulle samaan hakuun

### Muutokset

- Yläpalkin painike `view / search` on nyt `view`
- Tietokannan rakenne ei muutu, joten klusterilla ei tarvita toimenpiteitä

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit teemoille ja theme-valikolle sekä lisää
  muokkausnäkymän testejä

## 1.5.0 - 2026-11-30

### Ominaisuudet

- Tagit viitteille: tageja lisätään lisäys- ja muokkauslomakkeella (`+`,
  yksi kerrallaan) tai viitteen sivun `tags`-laatikossa, ja tagin voi poistaa
  viitteestä (`×`). Tagit näytetään pienillä kirjaimilla, yleisin ensin
- Listauksessa viitteen tagit näkyvät viitteen alareunassa valintaruudun
  vasemmalla puolella; tagin klikkaus näyttää kaikki viitteet, joissa tagi on
- Tagi, joka ei ole enää missään viitteessä, poistuu itsestään
- Muokkausnäkymässä `save` tallentaa ja pysyy näkymässä, ja `cancel`-painikkeen
  oikealle puolelle tulee teksti `saved`

### Muutokset

- Valintaruutu on uudistettu: valitun viitteen laatikon reunus on tumma ja
  paksumpi ja tausta luunvalkoinen (korvaa aiemman valintaruudun
  kontrastimuutoksen)
- Muokkausnäkymässä lomakkeen alla ei näytetä muuta
- Tietokantaan tulevat taulut `tags` ja `reference_tags`; klusterilla
  tietokanta päivitetään julkaisun jälkeen komennolla
  `db_helper.py --if-missing` datan säilyttäen

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit tageille ja muokkausnäkymän
  tallennukselle

## 1.4.0 - 2026-11-30

### Ominaisuudet

- Viitteeseen voi kirjoittaa omia muistiinpanoja (`notes`) lisäys- ja
  muokkauslomakkeella tai suoraan viitteen sivun muistiinpanolaatikossa
  (`save` ja `undo`); muistiinpanot eivät tulostu BibTeXiin eivätkä vaikuta
  hakuun tai saman viitteen tunnistukseen

### Muutokset

- Viitteen sivulla kenttälaatikko on ylimpänä, ja sen alla painikkeet
  `bibtex`, `apa` ja `notes` avaavat kukin oman laatikkonsa; auki on enintään
  yksi laatikko, ja oletuksena kaikki ovat kiinni; `copy bibtex` kopioi
  BibTeXin myös BibTeX-laatikon ollessa kiinni
- Tietokantaan tulee sarake `notes`; klusterilla tietokanta päivitetään
  julkaisun jälkeen komennolla `db_helper.py --if-missing` datan säilyttäen

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit muistiinpanoille ja viitteen sivun
  laatikoille

## 1.3.0 - 2026-11-30

### Ominaisuudet

- Viitteen voi lisätä kaikilla BibTeXin vakiotyypeillä: article-, book- ja
  inproceedings-tyyppien vieressä olevasta `more`-valikosta löytyvät
  `booklet`, `conference`, `inbook`, `incollection`, `manual`,
  `mastersthesis`, `misc`, `phdthesis`, `proceedings`, `techreport` ja
  `unpublished` omine kenttineen
- Uudet kentät: editor, chapter, school, institution, organization,
  howpublished, month, series, url ja note
- Viiteavain muodostetaan ilman kirjoittajaa toimittajasta tai otsikon
  ensimmäisestä sanasta, ja vuoden puuttuessa ilman vuotta
- Uudet tyypit näkyvät listauksessa, BibTeXissä ja lähdeluettelomuodossa, ja
  tarkennetun haun tyyppisuodattimessa on sama `more`-valikko

### Muutokset

- Tietokannan rakenne päivittyy olemassa olevaan tietokantaan datan
  säilyttäen (`db_helper.py --if-missing`); klusterilla komento ajetaan
  julkaisun jälkeen

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit uusille tyypeille ja tietokannan
  rakenteen päivitykselle

## 1.2.0 - 2026-11-23

### Ominaisuudet

- Vahvistusikkuna, kun lisättävä viite on sama kuin jo olemassa oleva viite
  (sama tyyppi ja samat kentät avaimesta riippumatta)
- Sama vahvistus viitettä muokattaessa, jos muutettu viite on sama kuin jokin
  toinen viite

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit saman viitteen tunnistukselle ja
  vahvistusikkunalle

## 1.1.0 - 2026-11-23

### Ominaisuudet

- .bib-tiedoston luominen valituista viitteistä (`create .bib`)

### Muutokset

- BibTeX-sivun kopiointipainikkeen teksti on `copy bibtex`, eikä painikkeen
  koko muutu kopioinnin jälkeen
- Harmaa teksti ja lomakkeiden viivat ovat tummempia
- Viitelistan viitetyyppi ja julkaisupaikka näytetään mustalla

### Laadunvarmistus

- Yksikkö- ja Robot Framework -testit .bib-tiedoston luomiselle
- GitHub Releasen kuvaus luodaan CHANGELOG.md:n perusteella

## 1.0.0 - 2026-11-23

Ensimmäinen GitHub Release -julkaisu.

### Ominaisuudet

- Käyttäjätunnusten luominen sekä sisään- ja uloskirjautuminen
- Viitteiden lisääminen, muokkaaminen, haku, listaus ja poistaminen
- Tuki artikkeli-, kirja- ja konferenssiviitteille
- Yksittäisen viitteen BibTeX-vienti (kopiointi)
- Yksinkertainen ja tarkennettu haku
- Docker-kuva ja OKD-kubernetesmanifestit

### Laadunvarmistus

- Yksikkötestit ajetaan pytestillä
- Robot Framework -selaintestit ajetaan CI:ssa
- Pylintin laaduntarkistus on CI:n osa
