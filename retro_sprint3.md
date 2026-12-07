# Sprintin 3 retrospektiivi

### Retrospektiivin toteutus

Retrospektiivi pidettiin sprintin 3 päätteeksi käyttäen kierroksiin perustuvaa menetelmää. Tiimissä on neljä jäsentä. Retrospektiivissä käytiin läpi sprintin onnistumisia, kehityskohteita ja toimintatapoja, joista olisi hyvä luopua. Lisäksi arvioitiin toisessa retrospektiivissä sovittujen parannuskohteiden toteutumista.

---

### 1. Edellisen retrospektiivin parannuskohteet

Toisessa retrospektiivissä sovittiin kolmesta parannuskohteesta: hyväksymiskriteerien kattavuuden varmistamisesta, Definition of Done -määrittelyn täydentämisestä sekä parannuskohteiden toteutumisen järjestelmällisestä seurannasta. Lisäksi edellisessä arvioinnissa oli nostettu esiin tekijöiden merkitseminen kaikkiin tehtäviin.

Parannuskohteet toteutuivat sprintissä 3 erinomaisesti. Sprintin arvioinnissa todettiin, että hyväksymiskriteerit oli kirjattu riittävällä tarkkuudella kaikkiin sprintin käyttäjätarinoihin, ja niiden yhteys Robot Framework -testeihin oli dokumentoitu selkeästi. Myös Definition of Done -määrittelyt täyttyivät, ja kaikille sprintin tehtäville oli merkitty tekijät.

Keskeinen havainto oli, että kun parannuskohteet otettiin aktiivisesti osaksi sprintin suunnittelua ja seurantaa, ne muuttuivat konkreettisiksi muutoksiksi tiimin toimintatavoissa.

### 2. Kierros: Mikä sujui sprintissä hyvin?

Tiimin jäsenet nostivat esille seuraavia onnistumisia:

- **Edellisten parannuskohteiden toteutuminen:** Toisessa retrospektiivissä sovitut parannukset saatiin vietyä käytäntöön täysimääräisesti, mikä näkyi myös sprintin erinomaisena kokonaisarviointina.
- **Käyttäjätarinat ja hyväksymiskriteerit:** Käyttäjätarinoiden hyväksymiskriteerit, niiden kytkeminen Robot Framework -testeihin sekä backlogien ylläpito (kuten tekijöiden merkinnät) sujuivat huomattavasti edellistä sprinttiä paremmin.
- **Koodin kehittäminen ja testaus:** Toteutus, yksikkötestit, storytason testaus sekä jatkuva integraatio toimivat saumattomasti ja työ eteni suunnitellusti.
- **Tiimin yhteistyö ja viestintä:** Yhteistyö pysyi sujuvana, tiimin jäsenet osallistuivat työskentelyyn tasapuolisesti ja Discord toimi edelleen erinomaisena viestintäkanavana ongelmanratkaisussa.

> **Yhteenveto:** Sprintti 3 sujui kokonaisuutena erinomaisesti ja oli selkeä edistysaskel toiseen sprinttiin verrattuna. Aiemmin tunnistetut ongelmat käyttäjätarinoiden laadinnassa ja seurannassa saatiin ratkaistua. Hyväksi havaittuja toimintatapoja päätettiin jatkaa sellaisenaan.

### 3. Kierros: Mitä olisi voinut tehdä paremmin?

Keskustelussa nousi esille seuraavia kehityskohteita liittyen testauksen raportointiin ja laadunvarmistukseen:

- Testikattavuusraportin konfiguraatiota ei ollut rajattu riittävän tarkasti, minkä vuoksi raporttiin sisältyivät myös sovelluksen käynnistystiedosto (`src/index.py`) sekä varsinainen testihakemisto (`src/tests/`).
- Uusien työkalujen ja raporttien (kuten testikattavuusraportin) määrittelyt ja rajaukset olisi tullut tarkistaa huolellisemmin ennen niiden käyttöönottoa osana jatkuvaa integraatiota.
- Sprintin lopun tarkistuslistaa olisi voinut hyödyntää systemaattisemmin kaikkien teknisten vaatimusten ja raporttien lopullisessa varmistamisessa ennen katselmointia.

> **Yhteenveto:** Sprintin prosessi ja toteutus olivat lähes virheettömiä, mutta testikattavuusraportin rajaukseen jäi korjattavaa. Jatkossa uusien teknisten vaatimusten ja raporttien oikeellisuus on tarkistettava tarkemmin ennen sprintin päättymistä.

### 4. Kierros: Mitä tekemistä pitäisi lopettaa?

Keskustelussa tunnistettiin seuraavia toimintatapoja, joita tulisi välttää:

- Testikattavuuden mittaaminen tiedostoista ja hakemistoista (`src/index.py` ja `src/tests/`), joita ei ole tarkoituksenmukaista sisällyttää kattavuuslaskentaan.
- Uusien CI-putken osien tai raporttien hyväksyminen valmiiksi ilman niiden tuottaman tulosteen tarkkaa läpikäyntiä.
- Olettaminen, että oletusasetuksilla toimiva työkalu täyttää kurssin arviointikriteerit ilman erillistä tarkistusta.

> **Yhteenveto:** Teknisten raporttien ja konfiguraatioiden jättämistä oletusasetuksille ilman kriittistä tarkastelua tulee välttää. Raporttien sisältö on varmistettava osana tehtävän valmistumista.

### 5. Päätetyt parannuskohteet seuraavaan sprinttiin

Seuraavat kolme konkreettista parannuskohdetta valittiin seuraavaan sprinttiin ja kirjataan sprintin 4 backlogiin omiksi taskeikseen:

- **Testikattavuusraportin rajaaminen:** Päivitetään testikattavuuden mittauskonfiguraatio (esim. `.coveragerc` tai vastaava asetus) siten, että `src/index.py` ja `src/tests/`-hakemisto jätetään testikattavuusraportin ulkopuolelle, ja varmistetaan raportin oikeellisuus CI-putkessa.
- **Teknisten konfiguraatioiden ja raporttien tarkistus ennen valmistumista:** Lisätään Definition of Done -käytäntöön vaihe, jossa uusien ja päivitettyjen CI-raporttien sekä työkalujen tulosteet tarkistetaan manuaalisesti ohjeistuksen vaatimuksia vasten ennen tehtävän merkitsemistä valmiiksi.
- **Sprintin päätöstarkistus (Pre-review check):** Pidetään sprintin 4 lopussa ennen katselmointia yhteinen tarkistuskierros, jossa käydään läpi kaikki sprintin arviointikriteerit (kuten backlog-merkinnät, testikattavuusraportti, release ja dokumentaatio), jotta yksittäiset puutteet havaitaan ajoissa.

Parannuskohteille nimetään vastuuhenkilöt sprintin 4 suunnittelun yhteydessä, ja niiden toteutumista seurataan aktiivisesti sprintin aikana.

### 6. Muita tunnistettuja mahdollisia parannuskohteita

Keskustelussa nousi esille myös seuraavia toimintatapoja, joita voidaan hyödyntää tulevissa sprinteissä:

- Uusien teknisten työkalujen ja raporttien käyttöönoton yhteydessä tarkistetaan aina ohjeistuksen mukaiset rajaukset ja asetukset.
- Pidetään kiinni sprintissä 3 vakiinnutetuista hyvistä käytännöistä: kattavista hyväksymiskriteereistä, selkeistä Robot Framework -testikytkennöistä sekä tehtävien vastuuhenkilöiden merkitsemisestä.
- Jaetaan teknisten konfiguraatioiden (esim. CI- ja kattavuusasetusten) katselmointivastuuta tiimin kesken pull requestien yhteydessä.

---

### 7. Yhteenveto

Kolmas sprintti onnistui kokonaisuutena erinomaisesti. Tiimi onnistui korjaamaan kaikki toisessa sprintissä esiin nousseet puutteet, ja erityisesti käyttäjätarinoiden hyväksymiskriteerien määrittely, testien dokumentointi sekä tehtävien seuranta toimivat moitteettomasti. Tiimin yhteistyö ja viestintä pysyivät korkealla tasolla.

Ainoaksi varsinaiseksi puutteeksi jäi testikattavuusraportin rajaus, johon oli jäänyt mukaan testikattavuuden ulkopuolelle kuuluvia tiedostoja (`src/index.py` ja `src/tests/`).

Seuraavassa sprintissä keskitytään korjaamaan testikattavuusraportin konfiguraatio, tarkistamaan teknisten raporttien tulosteet järjestelmällisesti osana kehitystyötä sekä pitämään yhteinen päätöstarkistus ennen katselmointia. Kaikki kolme parannuskohdetta viedään taskeina sprintin 4 backlogiin.

Seuraavan retrospektiivin alussa arvioidaan näiden parannuskohteiden toteutumista.