# Arkkitehtuurikuvaus

Tämä dokumentti kuvaa, miten sovellus toimii, miten se on toteutettu ja miksi.
Käynnistys- ja testausohjeet ovat repositorion juuren `README.md`:ssä.

## 1. Yleiskuva

Kyseessä on Flask-sovellus, jolla käyttäjä tallentaa lähdeviitteitä lomakkeella,
selaa ja hakee omia viitteitään ja saa ne BibTeX-muodossa LaTeX-dokumenttia varten.
Jokaisella käyttäjällä on oma tunnus, ja käyttäjä näkee vain omat viitteensä.

## 2. Tekniikka

| Osa | Valinta | Peruste |
| --- | --- | --- |
| Web-kehys | Flask 3 | Kurssin speksi, boilerplate |
| Tietokanta | SQLite | Kurssin speksi, ei vaadi palvelinta |
| Tietokantakerros | Flask-SQLAlchemy, SQL käsin `text()`-kyselyinä | Boilerplaten tapa, ei ORM-malleja |
| Riippuvuudet | uv (`pyproject.toml`, `uv.lock`) | Boilerplate; uv asentaa myös oikean Python-version |
| Yksikkötestit | pytest + Flaskin testiasiakas | Boilerplate |
| Selaintestit | Robot Framework + Browser-kirjasto (Playwright) | Boilerplate, kurssin käytäntö |
| Koodin tyyli | pylint | Asetukset `pyproject.toml`:ssä |
| CI | GitHub Actions | Testit ja pylint ajetaan jokaisella pushilla |
| Julkaisu | Docker-kuva (GitHub Container Registry) ja OKD-klusteri (Kustomize) | Kurssin käytäntö, boilerplate |
| Salasanat | `werkzeug.security` (hajautus) | Tulee Flaskin mukana |

Python-versio: vähintään 3.12 (`pyproject.toml`).

## 3. Hakemistorakenne

```
run.sh                       sovelluksen käynnistys yhdellä komennolla
test.sh                      testien ajo yhdellä komennolla
pyproject.toml, uv.lock      riippuvuudet ja pylintin asetukset
.githooks/pre-commit         ennen committia ajettavat tarkistukset
.github/workflows/ci.yaml    GitHub Actions: testit ja pylint
.github/workflows/docker.yaml  GitHub Actions: Docker-kuvan julkaisu
.github/workflows/release.yaml  GitHub Actions: versiojulkaisu tagista
CHANGELOG.md                 muutosloki versioittain (julkaisujen kuvaukset)
LICENSE                      MIT-lisenssi
Dockerfile, .dockerignore    sovelluksen Docker-kuva
kustomization.yaml           OKD-julkaisun asetukset (projekti, kuva, osoite)
manifests/                   OKD-resurssit (ks. luku 11)
src/
  index.py                   käynnistää palvelimen
  admin.py                   komento ylläpitäjän luomiseen ja sen salasanan vaihtoon
  app.py                     reitit ja istunnon käsittely
  config.py                  Flask-sovellus, asetukset, tietokantayhteys
  db_helper.py               taulujen luonti, tyhjennys, nollaus ja päivitys
  schema.sql                 tietokannan taulut
  util.py                    syötteiden validointi, viiteavaimen muodostus,
                             hakusanojen pilkkominen, hakuehtojen siivous
                             ja tarkistus, valittujen viitteiden tunnisteet,
                             UserInputError
  reference_types.py         viitetyypit ja niiden kentät (yksi totuuden lähde)
  bibtex.py                  viitteen muotoilu BibTeX-muotoon
  doi_lookup.py              viitteen tietojen haku DOI:lla (doi.org)
  citation/                  viitteen muotoilu lähdeluettelon muotoon:
                             common.py ja names.py (yhteiset osat ja nimet),
                             apa.py, chicago.py, harvard.py, ieee.py ja mla.py
  entities/
    user.py                  User-luokka
    reference.py             Reference-luokka
  repositories/
    user_repository.py       käyttäjiin liittyvät tietokantakyselyt
    reference_repository.py  viitteisiin liittyvät tietokantakyselyt
    tag_repository.py        tageihin liittyvät tietokantakyselyt
  templates/                 Jinja-sivupohjat
    layout.html              yhteinen runko, yläpalkki, ilmoitukset
    login.html, register.html
    add_reference.html       viitteen lisäyslomake
    reference_fields.html    viitteen kentät (lisäys- ja muokkauslomakkeen yhteinen osa)
    type_choice.html         tyypin valinta ja more-valikko (lomakkeet ja advanced-haku)
    references.html          viitelistaus, haku, valittujen viitteiden poisto ja .bib-tiedosto
    users.html               ylläpitäjän käyttäjälista ja käyttäjien poisto
    profile.html             profiilisivu: käyttäjätunnus, salasanan vaihto,
                             tilin poisto ja teemat
    show_reference.html      bibtex-sivu (painikkeet, BibTeX, lähdeviite, kentät)
                             ja muokkauslomake
    duplicate_dialog.html    vahvistusikkuna saman viitteen lisäämiselle tai tallentamiselle
    tags.html                tagin linkki ja tagiehdotukset (makrot)
  static/main.css            tyylit
  static/reference_form.js   lomakkeen kenttien vaihto viitetyypin mukaan,
                             Enter lisäyssivun DOI- tai linkkikentässä
  static/type_choice.js      more-valikon sulkeminen ja valitun tyypin nimi
  static/copy.js             copy-painike (leikepöytä)
  static/reference_boxes.js  bibtex-, cite-, notes- ja tags-painikkeet bibtex-sivulla
  static/tag_editor.js       tagien lisäys +-painikkeella (lomakkeet ja tags-laatikko)
  static/tag_overflow.js     listauksen tagirivi: mahtuvat tagit ja ...
  static/dialog.js           saman viitteen vahvistusikkunan avaus
  static/all_tags.js         listauksen all tags -laatikon paikka, tagien suodatus
                             ja sulkeminen
  static/add_tags.js         add tags -laatikon avaus, paikka ja sulkeminen
  static/select.js           listan valintaruudut: select all / unselect,
                             add tags-, create .bib- ja delete-painikkeen tila, varmistus
  tests/                     pytest-testit
  tests/doi_fixtures/        doi.org:n vastaukset testeille (CSL JSON)
  story_tests/               Robot Framework -testit
  instance/                  SQLite-tiedostot (ei versionhallinnassa)
```

Kerrokset: `app.py` (HTTP, istunto, sivupohjat) → `util.py` (validointi) ja
`repositories/` (SQL) → `config.db`. Reitit eivät sisällä SQL:ää, eivätkä
repositoriot tiedä HTTP:stä mitään. Virheellinen käyttäjän syöte ilmaistaan
poikkeuksella `UserInputError`, jonka viesti näytetään käyttäjälle.

## 4. Asetukset

Asetukset luetaan ympäristömuuttujista; `config.py` lataa lisäksi projektin juuren
`.env`-tiedoston (ympäristömuuttuja voittaa `.env`:n arvon).

| Muuttuja | Merkitys | Oletus |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy-osoite, esim. `sqlite:///database.db` | pakollinen |
| `SECRET_KEY` | Flaskin istuntojen allekirjoitusavain | pakollinen |
| `TEST_ENV` | `true` = testitila: `/reset_db`-reitti käytössä, DOI-haku lukee vastaukset tiedostoista `src/tests/doi_fixtures/` eikä doi.org:sta | ei asetettu |
| `DEBUG` | `true` = Flaskin debug-tila päällä | ei asetettu (debug pois) |
| `HOST` | kuunneltava osoite | `127.0.0.1` |
| `PORT` | portti | `5001` |

* `run.sh` luo `.env`-tiedoston satunnaisella `SECRET_KEY`:llä, jos sitä ei ole.
* Suhteellinen SQLite-polku sijoittuu hakemistoon `src/instance/` (Flask-SQLAlchemyn
  käytäntö), eli kehitystietokanta on `src/instance/database.db`.
* Palvelin kuuntelee oletuksena vain omaa konetta. Boilerplatessa osoite on
  `0.0.0.0`, mutta Flaskin debuggeria ei pidä avata lähiverkkoon. Klusterilla
  kontti kuuntelee kaikkia osoitteita (`HOST=0.0.0.0` tiedostossa
  `manifests/configmap.yaml`), jotta OKD:n Service tavoittaa sen.
* Flaskin debug-tila on päällä vain, kun `DEBUG=true` (`src/index.py`).
  `run.sh` asettaa sen, joten paikallisessa kehityksessä debuggeri on käytössä.
  Klusterilla ja testeissä muuttujaa ei aseteta, joten virhetilanteessa
  käyttäjälle ei näytetä tracebackia eikä lähdekoodia.
* Klusterilla asetukset tulevat ympäristömuuttujina: `DATABASE_URL`,
  `TEST_ENV` ja `HOST` tiedostosta `manifests/configmap.yaml` ja `SECRET_KEY`
  tiedostosta `secret.env`, joka ei ole versionhallinnassa (ks. luku 11).

## 5. Tietokanta

`src/schema.sql` (lyhennettynä):

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  is_admin INTEGER NOT NULL DEFAULT 0  -- 1 = ylläpitäjä (src/admin.py)
);

CREATE TABLE bib_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users,
  entry_type TEXT NOT NULL,          -- article | book | ... (ks. luku 8)
  cite_key TEXT NOT NULL,
  author TEXT, editor TEXT, title TEXT, journal TEXT, booktitle TEXT,
  chapter TEXT, school TEXT, institution TEXT, organization TEXT,
  howpublished TEXT, publisher TEXT, year TEXT, month TEXT, volume TEXT,
  number TEXT, series TEXT, pages TEXT, address TEXT, edition TEXT,
  isbn TEXT, doi TEXT, url TEXT, note TEXT,
  notes TEXT,                        -- omat muistiinpanot, ei BibTeX-kenttä
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (user_id, cite_key)
);

CREATE TABLE tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users,
  name TEXT NOT NULL,                -- aina pienillä kirjaimilla
  UNIQUE (user_id, name)
);

CREATE TABLE reference_tags (
  reference_id INTEGER NOT NULL REFERENCES bib_references ON DELETE CASCADE,
  tag_id INTEGER NOT NULL REFERENCES tags ON DELETE CASCADE,
  PRIMARY KEY (reference_id, tag_id)
);
```

* Taulun nimi on `bib_references`, koska `references` on SQL:n varattu sana.
* Jokaisella BibTeX-kentällä on oma sarakkeensa (ei erillistä avain–arvo-taulua).
  Kenttiä on vähän, ja näin kenttäkohtainen haku on suoraviivainen.
  Kentät, jotka eivät kuulu viitteen tyyppiin tai ovat tyhjiä, ovat `NULL`.
  Yksikään kenttä ei ole tietokannassa pakollinen, koska pakolliset kentät
  vaihtelevat tyypeittäin (esim. `misc`-viitteellä ei ole yhtään); ne
  tarkistetaan validoinnissa.
* Kaikki kentät ovat tekstiä, myös `year`, `volume` ja `number`, koska BibTeX
  käsittelee niitä tekstinä (esim. `number = {3-4}`).
* `UNIQUE (user_id, cite_key)` takaa, että avain on uniikki käyttäjäkohtaisesti.
* SQLite tarkistaa viiteavaimet (foreign key) vain pyydettäessä, joten
  `config.py` asettaa jokaiselle yhteydelle `PRAGMA foreign_keys = ON`.
* Lauseet ovat muotoa `CREATE ... IF NOT EXISTS`, jotta skeeman voi ajaa
  olemassa olevaan tietokantaan.
* Tagit ovat käyttäjäkohtaisia (`UNIQUE (user_id, name)`), ja viitteen ja
  tagin yhdistää `reference_tags`. Kun viite poistetaan, sen rivit
  `reference_tags`-taulusta poistuvat mukana (`ON DELETE CASCADE`). Tagi on
  olemassa vain niin kauan kuin se on jossakin viitteessä (ks. luku 8, Tagit).

`db_helper.py`:

| Funktio / komento | Toiminta |
| --- | --- |
| `setup_db()` / `uv run python src/db_helper.py` | Pudottaa taulut ja luo ne uudelleen (tyhjä tietokanta). |
| `setup_db_if_missing()` / `... db_helper.py --if-missing` | Luo puuttuvat taulut ja päivittää vanhentuneet taulut (`migrate_tables()`) säilyttäen olemassa olevan datan. `run.sh` käyttää tätä, joten data säilyy käynnistysten välillä ja rakenteen muutokset tulevat vanhaan tietokantaan itsestään. |
| `reset_db()` | Poistaa rivit kaikista tauluista. Robot-testit kutsuvat tätä reitin `/reset_db` kautta. |

Taulut pudotetaan ja tyhjennetään käänteisessä luontijärjestyksessä, jotta
viiteavaimet eivät estä sitä.

**Rakenteen päivitys (`migrate_tables`).** Funktio vertaa tietokannan
jokaisen taulun sarakkeita (nimi, tyyppi, `NOT NULL`, oletusarvo,
pääavain) `schema.sql`:ään. Vertailukohta saadaan luomalla skeema tyhjään
muistitietokantaan, joten SQLite itse kertoo, millaiset sarakkeet ovat.
Jos taulu poikkeaa, se rakennetaan uudelleen, koska SQLite ei osaa muuttaa
saraketta `ALTER TABLE`-lauseella:

1. Uusi taulu luodaan nimellä `<taulu>_new` skeeman mukaan.
2. Rivit kopioidaan sinne samoilla `id`:illä niistä sarakkeista, jotka ovat
   molemmissa. Uudet sarakkeet jäävät tyhjiksi, ja skeemasta poistuneet
   sarakkeet jätetään pois.
3. Vasta onnistuneen kopioinnin jälkeen vanha taulu poistetaan, uusi
   nimetään vanhan nimiseksi ja sen indeksit luodaan.

Taulun pudottaminen poistaisi myös siihen viittaavat rivit (`ON DELETE
CASCADE`, eli viitteiden tagit), joten uudelleenrakennus tehdään omalla
yhteydellä, jossa viiteavainten tarkistus on pois päältä (`PRAGMA foreign_keys
= OFF`); lopuksi tarkistus palautetaan päälle.
Jos kopiointi epäonnistuu, väliaikainen taulu poistetaan ja vanha jää
ennalleen. Ajantasaiseen tietokantaan funktio ei tee mitään, joten sen voi
ajaa toistuvasti. Näin esimerkiksi uusien viitetyyppien sarakkeet ja
`author`-, `title`- ja `year`-sarakkeiden muuttuminen valinnaisiksi tulivat
olemassa olevaan tietokantaan ilman, että data hävisi. Uudet taulut (esim.
`tags` ja `reference_tags`) syntyvät jo `CREATE TABLE IF NOT EXISTS`
-lauseilla. Kokonaan uusi
tietokanta luodaan edelleen komennolla `uv run python src/db_helper.py`
(data häviää).

Klusterilla `run.sh`:ää ei ajeta, joten tauluja ei luoda käynnistyksessä:
tietokanta alustetaan käsin, ks. luku 11.

## 6. Reitit

| Reitti | Metodi | Kirjautuminen | Toiminta |
| --- | --- | --- | --- |
| `/` | GET | – | Ohjaa: kirjautunut käyttäjä → `/references`, ylläpitäjä → `/users`, muuten → `/login` |
| `/login` | GET | ei | Kirjautumislomake (kirjautunut ohjataan `/`) |
| `/login` | POST | ei | Tarkistaa tunnukset, aloittaa istunnon, ohjaa `/` |
| `/register` | GET | ei | Rekisteröintilomake (kirjautunut ohjataan `/`) |
| `/register` | POST | ei | Luo käyttäjän, kirjaa sisään, ohjaa `/` |
| `/logout` | GET | – | Tyhjentää istunnon, ohjaa `/login` |
| `/theme/<light\|dark\|purple\|blue\|green>` | GET | – | Tallentaa värityksen evästeeseen `theme` ja palaa sivulle `next` (vain sovelluksen omat osoitteet, `util.local_url`); profiilisivun teemat palaavat `/profile` |
| `/profile` | GET | vaaditaan | Profiilisivu: käyttäjätunnus, salasanan vaihto, tilin poisto ja teemat |
| `/profile/password` | POST | vaaditaan + CSRF | Vaihtaa salasanan, kun nykyinen salasana (`current_password`) on oikein ja uusi (`password`, `password_confirmation`) täyttää säännöt. Käyttäjä pysyy kirjautuneena. Ohjaa `/profile` |
| `/profile/delete` | POST | vaaditaan + CSRF | Poistaa käyttäjän, kun salasana (`password`) on oikein, sekä hänen viitteensä, tagit ja muistiinpanot. Tyhjentää istunnon ja ohjaa `/login`; väärällä salasanalla ohjaa `/profile` |
| `/add` | GET | vaaditaan | Viitteen lisäyslomake; `?type=book` valitsee tyypin valmiiksi |
| `/add` | POST | vaaditaan + CSRF | Validoi ja tallentaa viitteen, ohjaa `/add?type=<tyyppi>`. `autofill`-painikkeella (`autofill=yes`) ei tallenna, vaan näyttää lomakkeen täytettynä kentän `doi_query` (DOI tai linkki) tiedoilla |
| `/references` | GET | vaaditaan | Omien viitteiden listaus, uusin ensin. Hakuparametrit: `query`, `author`, `title`, `venue`, `key`, `year_from`, `year_to`, `type` sekä `tag` (klikatun tagin viitteet). Tyhjät ja tuntemattomat parametrit pudotetaan osoitteesta uudelleenohjauksella |
| `/references/<id>` | GET | vaaditaan | Bibtex-sivu; `?back=<osoite>` kertoo, mihin back-painike palaa. Toisen käyttäjän tai olematon viite → 404 |
| `/references/<id>/edit` | GET | vaaditaan | Bibtex-sivu, jossa on painikerivin alla vain muokkauslomake |
| `/references/<id>/edit` | POST | vaaditaan + CSRF | Validoi ja tallentaa muutokset, ohjaa takaisin muokkaussivulle (`/references/<id>/edit`), jossa näkyy `saved` |
| `/references/<id>/delete` | POST | vaaditaan + CSRF | Poistaa viitteen, ohjaa listaukseen (`back`-osoitteeseen) |
| `/references/<id>/notes` | POST | vaaditaan + CSRF | Tallentaa bibtex-sivun muistiinpanolaatikon tekstin, ohjaa takaisin bibtex-sivulle (`#notes-box`) |
| `/references/<id>/tags` | POST | vaaditaan + CSRF | Lisää viitteeseen tagin (`tag`) bibtex-sivun tags-laatikosta, ohjaa takaisin bibtex-sivulle (`#tags-box`) |
| `/references/<id>/tags/remove` | POST | vaaditaan + CSRF | Poistaa viitteestä tagin (`tag`); tagi poistuu kokonaan, jos se ei ole muissa viitteissä. Ohjaa bibtex-sivulle (`#tags-box`) |
| `/references/delete` | POST | vaaditaan + CSRF | Poistaa listalla valitut viitteet (`reference_id`, useita), ohjaa listaukseen (`back`) |
| `/references/tags` | POST | vaaditaan + CSRF | Lisää tagit (`tags`, pilkuilla eroteltuna) kaikkiin listalla valittuihin omiin viitteisiin; viitteiden muut tagit säilyvät. Ei lisää mitään, jos viitteitä ei ole valittu, tageja ei ole, tagi on virheellinen tai jonkin viitteen tagimäärä ylittyisi. Ohjaa listaukseen (`back`) |
| `/references/bib` | POST | vaaditaan + CSRF | Palauttaa listalla valitut viitteet ladattavana tiedostona `references.bib`; jos mitään ei valittu, ohjaa listaukseen (`back`) |
| `/users` | GET | ylläpitäjä | Kaikki käyttäjät aakkosjärjestyksessä viitemäärineen; tavallisilla käyttäjillä `delete`-painike |
| `/users/<id>/delete` | POST | ylläpitäjä + CSRF | Poistaa tavallisen käyttäjän viitteineen, tageineen ja muistiinpanoineen, ohjaa `/users`. Ylläpitäjä → 403, olematon → 404 |
| `/reset_db` | GET | – | Vain testitilassa: tyhjentää tietokannan ja istunnon |
| `/create_test_admin` | GET | – | Vain testitilassa: luo Robot-testien ylläpitäjän `admin` (salasana `admin-password`) |

Epäonnistunut kirjautuminen tai rekisteröinti näyttää saman lomakkeen uudelleen
virheilmoituksen kanssa, ja käyttäjätunnus säilyy kentässä.

## 7. Käyttäjät ja istunto

* **Käyttäjätunnus:** 3–30 merkkiä, sallitut merkit kirjaimet a–z, numerot ja
  `_ - .`; uniikki (tietokannan `UNIQUE`-rajoite, isot ja pienet kirjaimet
  erotellaan). Alun ja lopun välilyönnit poistetaan.
* **Salasana:** 8–100 merkkiä, syötetään rekisteröityessä kahdesti. Tallennetaan
  vain hajautettuna.
* **Salasanan vaihto** (profiilisivu): nykyinen salasana ja uusi kahdesti;
  uudelle samat säännöt kuin rekisteröinnissä. Istunto jatkuu vaihdon jälkeen.
* **Tilin poisto** (profiilisivu): vaatii salasanan, ja selain kysyy vielä
  vahvistuksen (`confirm`). `user_repository.delete_user` poistaa yhdessä
  transaktiossa käyttäjän viitteet (niiden tagit poistuvat `ON DELETE
  CASCADE`:lla), tagit ja käyttäjän. Istunto tyhjennetään, ja käyttäjätunnus
  vapautuu uudelleen käytettäväksi.
* Rajat ovat vakioina `util.py`:ssä, ja lomakkeiden `minlength`/`maxlength` sekä
  ohjetekstit luetaan samoista vakioista. Validointi tehdään aina palvelimella;
  selaimen tarkistukset ovat vain mukavuutta.
* **Istunto:** Flaskin allekirjoitettu eväste, jossa `user_id`, `username`,
  `is_admin` (vain yläpalkkia varten) ja `csrf_token`. Istunto tyhjennetään ennen uuden aloittamista ja uloskirjautuessa.
* **Pääsynhallinta:** `@login_required` ohjaa kirjautumattoman kirjautumissivulle
  (ei 403-virhettä), koska kirjautumattoman on tarkoitus nähdä vain kirjautumissivu.
* `@login_required` tarkistaa myös, että istunnon käyttäjä on yhä tietokannassa;
  jos ei ole (esim. tietokanta on luotu uudelleen tai ylläpitäjä on poistanut
  käyttäjän), istunto tyhjennetään.
* **Roolit:** tavallinen käyttäjä ja ylläpitäjä (`users.is_admin`). Reiteillä
  on kolme koristetta, jotka lukevat roolin aina tietokannasta:
  `@login_required` (molemmat: profiilisivu ja salasanan vaihto),
  `@user_required` (vain tavallinen käyttäjä: viitteet ja oman tunnuksen
  poisto; ylläpitäjä ohjataan `/users`) ja `@admin_required` (vain ylläpitäjä:
  käyttäjälista ja käyttäjän poisto; muut → 403). Uusi viitereitti on siis
  ylläpitäjältä suljettu, kun sille käytetään `@user_required`-koristetta.
* **Ylläpitäjä** luodaan komennolla `uv run python src/admin.py admin`, joka
  kysyy salasanan kahdesti (`getpass`) ja tarkistaa sen samoilla säännöillä
  kuin rekisteröinti. Olemassa olevalle ylläpitäjälle komento asettaa uuden
  salasanan; tavallista käyttäjää se ei muuta ylläpitäjäksi, koska
  ylläpitäjällä ei saa olla viitteitä. Komento luo ensin puuttuvat taulut ja
  päivittää vanhat, joten se toimii myös uudessa asennuksessa. Klusterilla
  komento ajetaan sovelluksen kontissa (luku 11).
* **Käyttäjän poisto** (ylläpitäjä, `/users`): sama `user_repository.delete_user`
  kuin oman tunnuksen poistossa. Selain kysyy vahvistuksen (`confirm`).
  Ylläpitäjiä ei poisteta sovelluksessa, ei myöskään itse tehdyllä pyynnöllä.
* **CSRF:** jokainen istunto saa satunnaisen tunnisteen, joka on piilokenttänä
  kirjautuneen käyttäjän POST-lomakkeissa (lisäys, muokkaus, poisto,
  muistiinpanot, tagit, valittujen viitteiden poisto, .bib-tiedosto, salasanan
  vaihto, tilin poisto ja käyttäjän poisto) ja tarkistetaan funktiolla
  `check_csrf()` (virheellinen tai puuttuva → 403). Kirjautumis- ja
  rekisteröintilomakkeissa tunnistetta ei ole (istuntoa ei vielä ole).
* **Uloskirjautuminen** on tavallinen linkki (`GET /logout`). Haittana on, että
  ulkopuolinen sivu voi kirjata käyttäjän ulos linkillä; tämä on hyväksytty
  yksinkertaisuuden vuoksi.
* Kirjautumisvirheen ilmoitus on sama väärälle tunnukselle ja väärälle salasanalle,
  jotta tunnusten olemassaoloa ei voi päätellä.

## 8. Viitteet

### Tyypit ja kentät

Määritelty tiedostossa `src/reference_types.py`, josta lomake, validointi ja
tietokantakyselyt lukevat ne. Uuden tyypin tai kentän lisääminen: lisää se
sinne (ja uusi kenttä sarakkeeksi `schema.sql`:ään).

| Tyyppi | Pakolliset | Valinnaiset |
| --- | --- | --- |
| `article` | author, title, journal, year | volume, number, pages, doi |
| `book` | author, title, publisher, year | address, edition, isbn |
| `inproceedings` | author, title, booktitle, year | pages, publisher, doi |
| `booklet` | title | author, howpublished, address, month, year, note |
| `conference` | author, title, booktitle, year | editor, pages, series, organization, publisher, doi |
| `inbook` | author, title, chapter, publisher, year | editor, pages, volume, series, address, edition, month, note |
| `incollection` | author, title, booktitle, publisher, year | editor, chapter, pages, volume, series, address, edition, month, note |
| `manual` | title | author, organization, address, edition, month, year, note |
| `mastersthesis` | author, title, school, year | address, month, note |
| `misc` | – | author, title, howpublished, month, year, note, url |
| `phdthesis` | author, title, school, year | address, month, note |
| `proceedings` | title, year | editor, volume, series, address, month, organization, publisher, note |
| `techreport` | author, title, institution, year | number, address, month, note |
| `unpublished` | author, title, note | month, year |

* Kolme ensimmäistä ovat päätyyppejä (`MAIN_TYPES`), jotka näkyvät
  valinnoissa sellaisinaan; muut (`MORE_TYPES`) ovat `more`-valikossa.
* Uudet tyypit noudattavat BibTeXin vakiomäärittelyä kahdella
  yksinkertaistuksella: `inbook` vaatii luvun (BibTeX: luku tai sivut), ja
  BibTeXin `type`-kenttä (esim. raportin laji) jätetään pois. `url` ei ole
  klassisen BibTeXin vakiokenttä, mutta lähes kaikki tyylit tukevat sitä.
* `conference` on `inproceedings`-tyypin vanha nimi; kentät ovat samat
  lisättynä editor-, series- ja organization-kentillä.

### Validointi (`util.validate_reference`, `util.validate_cite_key`)

* Tyypin on oltava jokin tuetuista.
* Pakolliset kentät eivät saa olla tyhjiä.
* Arvoista poistetaan ylimääräiset välilyönnit ja rivinvaihdot.
* `year` on nelinumeroinen luku, jos se on annettu (osalla tyypeistä se on
  valinnainen).
* Enimmäispituus: author, editor, title, journal, booktitle, howpublished, url
  ja note 1000 merkkiä, muut 200.
* Kentät, jotka eivät kuulu valittuun tyyppiin, jätetään tallentamatta, vaikka
  ne lähetettäisiin lomakkeessa.
* Kirjoittajat syötetään BibTeX-muodossa: useampi kirjoittaja erotetaan sanalla
  `and`, nimi joko `Sukunimi, Etunimi` tai `Etunimi Sukunimi`. Muotoa ei
  pakoteta; lomakkeessa on ohjeteksti.
* Aaltosulkeiden `{ }` on täsmättävä (ks. BibTeX-muotoilu).
* Itse annettu avain: enintään 50 merkkiä, sallitut merkit a–z, A–Z, 0–9 ja
  `_ - : . + /` (ei välilyöntejä, pilkkuja tai aaltosulkeita, jotka rikkoisivat
  BibTeXin).

### Viiteavaimen generointi

Kun key-kenttä jätetään tyhjäksi:

1. Otetaan ensimmäinen kirjoittaja (teksti ennen ensimmäistä `and`-sanaa).
   Jos kirjoittajaa ei ole, käytetään ensimmäistä toimittajaa (`editor`).
2. Sukunimi on pilkkua edeltävä osa (`Martin, Robert`) tai pilkuttomassa
   muodossa viimeinen sana (`Robert Martin`).
3. Sukunimi muutetaan pieniksi kirjaimiksi, aksentit poistetaan (`Mäkelä` →
   `makela`) ja muut kuin a–z ja 0–9 pudotetaan (`van der Berg` → `vanderberg`).
   Jos kirjoittajaa eikä toimittajaa ole, käytetään samoin käsiteltyä otsikon
   ensimmäistä sanaa (`User Guide` → `user`). Jos mitään ei jää jäljelle,
   käytetään sanaa `ref`.
4. Perään lisätään vuosi, jos se on annettu: `martin2008`.
5. Jos avain on käyttäjällä jo käytössä, kokeillaan `martin2008a`, `…b`, …, `…z`,
   `…aa`, … kunnes löytyy vapaa.

Itse annettu, jo käytössä oleva avain hylätään virheilmoituksella (ei muuteta
automaattisesti). Samanaikaisten lisäysten varalta uniikkius varmistetaan
viime kädessä tietokannan rajoitteella.

### Lisäyslomake

* Tyyppi valitaan lomakkeen yläreunasta (radiopainikkeet, jotka näyttävät
  tekstilinkeiltä; valittu on alleviivattu kuten yläpalkissa).
* Päätyyppien vieressä on `more`-valikko (`type_choice.html`), josta muut
  tyypit valitaan. Se näyttää samalta kuin muut valinnat, ja sen perässä on
  ohuella viivalla piirretty kulma (`summary::after`), joka kääntyy ylöspäin
  valikon ollessa auki. Valikko on `<details>`-elementti, jonka sisällä ovat
  samannimiset radiopainikkeet, joten se toimii ilman JavaScriptiä ja
  `reference_form.js` reagoi myös sen valintoihin.
* Kun valikosta on valittu tyyppi, sanan `more` tilalla näkyy tyypin nimi
  alleviivattuna. Palvelin renderöi nimen valmiiksi (esim. muokattaessa),
  ja `type_choice.js` vaihtaa sen valinnan mukaan, sulkee valikon valinnan
  jälkeen sekä Escillä ja valikon ulkopuolelle klikattaessa.
* Kaikki kentät ovat sivulla; `reference_form.js` näyttää valitun tyypin kentät,
  piilottaa muut ja merkitsee ne `disabled`-tilaan (jolloin selain ei lähetä
  eikä vaadi niitä) sekä päivittää `required`-määreet ja "(optional)"-merkinnät.
  Palvelin renderöi saman alkutilan, joten sivu on oikein jo ennen skriptin
  ajoa, ja tyyppiä vaihdettaessa muihin kenttiin kirjoitettu teksti säilyy.
* Onnistuneen lisäyksen jälkeen näytetään ilmoitus `Reference added with the key
  <avain>` ja tyhjä lomake samalla tyypillä (helpottaa usean viitteen lisäämistä).
* Virhetilanteessa lomake näytetään uudelleen virheilmoituksen ja syötettyjen
  arvojen kanssa.
* Jos käyttäjällä on jo samanlainen viite, se kysytään ennen tallennusta (ks.
  Saman viitteen tunnistus).

### Täyttö DOI:lla (`doi_lookup`)

* Lisäyssivun ylimpänä, otsikon alla, on kenttä `DOI or link` (`doi_query`)
  ja sen vieressä `autofill`. Kenttä on vain hakua varten, eikä sitä
  tallenneta. Viitteen oma DOI-kenttä on muiden kenttien joukossa niillä
  tyypeillä, joilla se on (`article`, `inproceedings`, `conference`), ja
  `autofill` täyttää siihen pelkän DOI:n myös linkistä haettaessa.
* `autofill` on viitelomakkeen lähetyspainike (`name="autofill"`,
  `formnovalidate`), joten se toimii ilman JavaScriptiä ja lähettää myös
  avaimen, tagit, muistiinpanot ja haetun DOI:n tai linkin, jotka säilyvät.
  Lomakkeen alussa on piilotettu tyhjä lähetyspainike: selain lähettää
  Enterin lomakkeen ensimmäiselle lähetyspainikkeelle, ja ilman sitä Enter
  missä tahansa kentässä tekisi täytön eikä lisäystä. Hakukentässä
  `reference_form.js` ohjaa Enterin `autofill`-painikkeelle.
* `doi_lookup.parse_doi` poimii tunnisteen (`10.<numerot>/<loput>`) pelkästä DOI:sta,
  muodosta `doi:…` sekä doi.org- ja ACM-linkeistä (myös `%2F`, kysely- ja
  ankkuriosa sekä lopun välimerkki).
* `doi_lookup.fetch` hakee tiedot osoitteesta `https://doi.org/<doi>` otsakkeella
  `Accept: application/vnd.citationstyles.csl+json` (`requests`, aikakatkaisu
  10 s). doi.org välittää pyynnön DOI:n rekisterille (Crossref, DataCite ym.),
  ja kaikki vastaavat samassa CSL JSON -muodossa, joten yksi muunnos riittää.
* `doi_lookup.to_reference` valitsee tyypin: `journal-article` → `article`,
  `proceedings-article` → `inproceedings`, `book`/`monograph` → `book`,
  `book-chapter` → `incollection`, `report` → `techreport`, `dissertation` →
  `phdthesis`, `proceedings` → `proceedings`, muut → `misc`. Tekijät ja
  toimittajat kirjoitetaan BibTeXin muotoon `von Suku, Jr, Etu` ja
  organisaatiot aaltosulkeisiin; otsikosta poistetaan HTML-tagit ja siihen
  liitetään alaotsikko. Vuosi otetaan julkaisupäivästä. Vain valitun tyypin
  kentät täytetään, joten DOI-kenttä täyttyy vain sen tyypeillä ja tyhjenee
  muilla; `misc` saa DOI-osoitteen `url`-kenttään.
* Täyttö korvaa tyypin ja viitteen kentät (myös DOI-kentän); avain, tagit,
  muistiinpanot ja haettu DOI tai linkki säilyvät. Mitään ei tallenneta: käyttäjä tarkistaa tiedot ja painaa
  `add reference`.
* Virheet näytetään ilmoituksena, ja lomake jää ennalleen: tyhjä kenttä, "Not
  a DOI", tuntematon DOI (404), rekisteri ilman CSL JSON -tietoja sekä
  epäonnistunut haku (yhteysvirhe, aikakatkaisu tai muu tila).
* Testitilassa (`TEST_ENV=true`) vastaukset luetaan tiedostoista
  `src/tests/doi_fixtures/<doi, / → _>.json`, joten testit eivät tarvitse
  verkkoa. Tiedosto `10.0000_unreachable.json` jäljittelee epäonnistunutta
  hakua.

### Muistiinpanot

* Lisäys- ja muokkauslomakkeen viimeisenä kenttänä on iso tekstikenttä
  `notes` (`<textarea>`, ohjeteksti "Only for you, not included in BibTeX.").
  Se on kaikilla tyypeillä ja aina valinnainen.
* Muistiinpanoja voi kirjoittaa ja muokata myös suoraan bibtex-sivun
  muistiinpanolaatikossa (ks. Bibtex-sivu). Laatikon alla ovat `save`, joka
  tallentaa tekstin (`POST /references/<id>/notes`, `update_notes` muuttaa
  vain muistiinpanot), ja `undo`, joka palauttaa tallennetun tekstin tai
  tyhjentää laatikon, jos mitään ei ole tallennettu. `undo` on lomakkeen
  `reset`-painike, joten se toimii ilman JavaScriptiä eikä tallenna mitään.
  Tallentamaton muutos häviää, kun sivulta poistutaan.
* Tallennuksen jälkeen palataan bibtex-sivulle osoitteeseen, jonka lopussa on
  `#notes-box`; `reference_boxes.js` avaa sen perusteella muistiinpanolaatikon
  uudelleen, ja sivulla näkyy `Notes saved`. Liian pitkä teksti hylätään
  virheilmoituksella, ja tallennettu teksti säilyy.
* Muistiinpanot tallennetaan sarakkeeseen `notes`, mutta ne eivät ole
  BibTeX-kenttä: ne eivät ole `reference_types.FIELDS`-luettelossa eivätkä
  `Reference.fields`-sanakirjassa vaan omassa attribuutissaan
  `Reference.notes`. Siksi ne eivät tulostu BibTeXiin, `.bib`-tiedostoon eikä
  lähdeluettelomuotoon, haku ei katso niitä, eikä saman viitteen tunnistus
  vertaa niitä. BibTeXin oma `note`-kenttä on eri asia.
* `util.validate_notes` säilyttää rivinvaihdot (muunnetaan muotoon `\n`) ja
  välilyönnit tekstin sisällä, poistaa tyhjän alusta ja lopusta ja rajaa
  pituuden 5000 merkkiin. Tyhjä teksti tallennetaan `NULL`ina.
* Rakenteen päivitys (luku 5) lisää sarakkeen olemassa olevaan tietokantaan.

### Tagit

* Viitteeseen voi liittää tageja. Tagi näytetään aina pienenä laatikkona,
  joka on vain hieman tekstiä suurempi (`.tag`: ohut viiva, pieni sisennys).
  Tagin klikkaus avaa listauksen, jossa ovat kaikki viitteet, joissa tagi on
  (`/references?tag=<tagi>`).
* Tagit ovat aina järjestyksessä sen mukaan, kuinka monessa käyttäjän
  viitteessä ne ovat, yleisin ensin; yhtä yleiset nimen mukaan
  (`tag_repository.get_tags`, `get_tags_of_references`).
* Tagit lisätään lisäys- ja muokkauslomakkeella. Lomakkeessa on
  pilkuilla eroteltu kenttä `tags`; `tag_editor.js` korvaa sen tagilaatikoilla,
  joissa kussakin on poistopainike `×`, ja niiden perässä on tagin näköinen
  `+`. `+` avaa kentän yhdelle uudelle tagille; Enter lisää sen, sulkee
  kentän ja tuo `+`:n takaisin, kuten bibtex-sivun tags-laatikossa. Pilkku ei
  erota tageja, vaan se hylätään kuten palvelimella. Kenttä on tagin
  näköisessä laatikossa, jonka `×` sulkee kentän lisäämättä mitään ja tuo `+`:n
  takaisin; samoin Esc ja Enter tyhjässä kentässä. Kenttä ei sulkeudu fokuksen poistuessa, koska
  sulkeminen siirtäisi alla olevaa sisältöä, ja klikkaus esim.
  `add reference` -painikkeeseen voisi osua ohi. Skripti pitää piilotetun `tags`-kentän ajan tasalla,
  ja lomake lähettää sen. Ilman JavaScriptiä tagit kirjoitetaan suoraan
  kenttään pilkuilla eroteltuina. Kentät ehdottavat käyttäjän olemassa olevia
  tageja (`<datalist id="tag-suggestions">`).
* Bibtex-sivun tags-laatikossa (ks. Bibtex-sivu) ovat viitteen kaikki tagit,
  kukin poistopainikkeen kanssa, ja lopussa `+`, joka lisää tagin suoraan
  (`POST /references/<id>/tags`); kentän `×` sulkee sen. Ilman tageja
  laatikossa on vain `+`.
* Listauksessa tagit ovat yhdessä rivissä (ks. Listaus), eikä niitä voi siellä
  lisätä tai poistaa.
* Listauksen `all tags` -painike näyttää käyttäjän kaikki tagit
  (`tag_repository.get_tags`) samassa järjestyksessä ja samanlaisina linkkeinä
  kuin viitteiden tagit, laatikossa, joka on kuin bibtex-sivun tags-laatikko
  ilman `+`:aa. Painike näkyy vain, kun käyttäjällä on tageja.
* Laatikon ylimpänä on kenttä `filter tags`, joka suodattaa tagit
  kirjoitettaessa: tagi näkyy, jos sen nimessä on kirjoitettu teksti
  (kirjainkoolla ei ole väliä), ja järjestys säilyy. Jos mikään ei vastaa,
  laatikossa lukee `no matching tags`. Kentän oikeassa reunassa on `×`, kun
  kentässä on tekstiä; se tyhjentää kentän ja näyttää kaikki tagit. Kenttä
  saa kohdistuksen, kun laatikko avataan. Suodatus tehdään selaimessa
  (`all_tags.js`), joten kenttä on piilossa ilman JavaScriptiä. Kentällä ei ole
  `name`-attribuuttia, joten se ei lähde hakulomakkeen mukana, ja Enter
  kentässä ei lähetä hakua.
* `util.validate_tag`: tagi muutetaan pieniksi kirjaimiksi, välilyönnit
  alusta ja lopusta poistetaan ja sisällä yhdistetään yhdeksi; enintään 30
  merkkiä. Pilkku ei käy (se erottaa tagit lomakkeessa), eikä `+` (se on
  lisäyspainike). `util.validate_tags` lukee lomakkeen tagit, poistaa
  toistot ja sallii enintään 20 tagia viitettä kohden.
* Tagi poistetaan tietokannasta, kun se ei ole enää missään viitteessä:
  `tag_repository.delete_unused_tags` ajetaan aina, kun tagi voi menettää
  viimeisen viitteensä (viitteen poisto, valittujen viitteiden poisto,
  muokkauslomakkeen tallennus ja tagin poisto tags-laatikosta). Tagia ei voi
  poistaa erikseen kaikista viitteistä.
* Tagit eivät ole BibTeX-kenttä: ne eivät tulostu BibTeXiin eikä
  `.bib`-tiedostoon, perushaku ei etsi niistä, eikä saman viitteen tunnistus
  vertaa niitä. Hakua voi kuitenkin rajata tagin viitteisiin: tagin
  listauksessa hakulomakkeessa on piilokenttä `tag`.

### Saman viitteen tunnistus

* Viite on sama, jos sen tyyppi ja kaikki kentät ovat täsmälleen samat kuin
  jollakin käyttäjän omalla viitteellä. Avainta ei verrata, koska kahdella
  viitteellä ei voi olla samaa avainta. Tyhjät kentät (`NULL`) lasketaan
  samoiksi (`reference_repository.find_duplicate`, SQL:n `IS`-vertailu).
* Tarkistus tehdään validoinnin jälkeen sekä lisäyksessä että muokkauksessa;
  muokattavaa viitettä itseään ei lasketa (`exclude_id`).
* Jos sama viite löytyy, mitään ei tallenneta. Lomake näytetään uudelleen
  annetuilla arvoilla, ja sen päälle aukeaa ikkuna (`duplicate_dialog.html`,
  HTML:n `<dialog>`): `The same reference already exists (<avain>). Add it
  anyway?` (muokatessa `Save it anyway?`) ja painikkeet `add`/`save` ja
  `cancel`.
* `add`/`save` lähettää viitelomakkeen uudelleen kentällä
  `confirm_duplicate=yes`, jolloin tarkistus ohitetaan ja viite tallennetaan
  tavalliseen tapaan (uusi avain saa tarvittaessa kirjaimen, esim.
  `martin2008a`). `cancel` ja Esc sulkevat ikkunan, ja lomake jää täytetyksi.
* `dialog.js` avaa ikkunan modaalisena (`showModal`), joten taustalla olevaa
  sivua ei voi käyttää ennen valintaa. Ilman JavaScriptiä ikkuna näkyy silti,
  koska se renderöidään auki.
* Tietokannan rakenne ei muutu, joten klusterilla ei tarvita toimenpiteitä.

### Listaus (`/references`)

* Käyttäjän omat viitteet uusin ensin, kukin ohutreunaisessa laatikossa, joka on
  kokonaan linkki bibtex-sivulle. Yläpuolella viitteiden määrä.
* Laatikossa näytetään vain olennaisin: otsikko, kirjoittajat ja vuosi,
  julkaisupaikka (`Reference.venue`: ensimmäinen täytetty kentistä journal,
  booktitle, school, institution, organization, howpublished ja publisher) sekä
  oikeassa reunassa himmeämmällä tyyppi ja avain. Muut kentät (volume, pages,
  doi, …) näkyvät vain bibtex-sivulla.
* Hakukentän alla vasemmassa reunassa on `all tags` (ks. Tagit): samanlainen
  painike ohuella kulmalla kuin bibtex-sivun `tags`. Sen teksti on samalla
  rivillä kuin `advanced`-painikkeen teksti (`align-self: baseline`), ja
  vasen reuna on hakukentän ohjetekstin kohdalla. Painike on `<details>`, joten
  se toimii ilman JavaScriptiä; laatikko aukeaa `advanced`-painikkeen
  alapuolelle muun sisällön päälle (`position: absolute`) siirtämättä sitä.
  `all_tags.js` päättää laatikon 1rem ennen `select all` -painikkeen vasenta
  reunaa, joten se ei ole valittujen viitteiden painikkeiden eikä `add tags`
  -laatikon päällä, vaikka molemmat olisivat auki. Paikka
  lasketaan sivun latautuessa, ennen avaamista ja ikkunan koon muuttuessa. Jos
  tilaa jäisi alle 12rem (kapea näyttö), laatikko on koko lomakkeen levyinen
  ja painikkeiden päällä. Silloin, jos laatikon alareuna osuisi sen alla olevan
  painikkeen kohdalle niin, että painikkeen reuna näkyisi laatikon alta,
  skripti kasvattaa laatikon painikkeen alareunaan asti (`min-height`).
  Laatikko sulkeutuu painikkeesta ja Escillä, mutta ei ulkopuolelle
  klikattaessa.
* Viitteen tagit ovat yhdessä rivissä oikeassa reunassa valintaruudun
  vasemmalla puolella, samalla rivillä kuin laatikon alin teksti
  (julkaisupaikka, kapealla näytöllä tyyppi), yleisin ensin. Tagit eivät
  kasvata laatikon korkeutta. Tagit ovat linkkejä, joten ne ovat
  valintaruudun tavoin laatikon päälle asemoituja `.reference-item`-elementin
  lapsia. `tag_overflow.js` asettaa rivin alimman tekstirivin kohdalle ja
  antaa sen alkaa siitä, mihin teksti päättyy, eli tagit jakavat rivin
  tekstin kanssa. Rivissä näytetään niin monta tagia kuin kokonaan mahtuu
  (myös ikkunan koon muuttuessa). Rivin ja valintaruudun väliin on varattu
  tila tekstille `...` (ei reunusta, ei toimintoa), joka näytetään, kun kaikki
  tagit eivät mahdu. Ilman JavaScriptiä rivi on valintaruudun korkeudella
  laatikon oikealla puoliskolla. Listauksessa ei ole `+`-painiketta, ja
  tagittomassa viitteessä riviä ei ole.
* Tagin listauksessa määrän perässä lukee `with the tag` ja tagi, esim.
  `2 of 5 references with the tag testing`.
* Tyhjässä listassa on linkki lisäyssivulle.

### Haku (perusversio)

* Listauksen yläreunassa on yksi hakukenttä ja `search`-painike. Lomake on
  GET-lomake, joten haku on osoitteessa (`/references?query=martin+2008`): sen voi
  tallentaa kirjanmerkiksi, ja bibtex-sivun `back` palaa samaan hakutulokseen.
* Haku jaetaan välilyönneistä sanoiksi. Viite löytyy, kun **jokainen** sana
  esiintyy jossakin sen kentässä (JA-ehto). Sanat voivat olla eri kentissä ja
  missä tahansa järjestyksessä, ja sanan osa riittää (`appren` löytää sanan
  *Apprenticeship*).
* Haku kohdistuu kaikkeen viitteen sisältöön: tyyppi, avain ja kaikki
  BibTeX-kentät (myös ne, joita listauksessa ei näytetä, kuten doi ja pages).
* Kirjainkoolla ei ole väliä, myöskään ääkkösissä. SQLite vertaa
  kirjainkoosta riippumatta vain kirjaimet a–z, joten `config.py` rekisteröi
  jokaiselle tietokantayhteydelle SQL-funktion `casefold()`, jota haku käyttää.
  Aksentteja ei poisteta: `makela` ei löydä nimeä *Mäkelä*.
* Toteutus (`reference_repository.get_references(user_id, query)`): kentät
  yhdistetään SQL:ssä rivinvaihdoilla yhdeksi tekstiksi, ja jokaiselle sanalle
  on ehto `instr(teksti, :sana) > 0`. Sanat ovat parametreja, eikä `instr`
  tunne jokerimerkkejä, joten `%`, `_` ja lainausmerkit ovat tavallisia
  merkkejä. Rivinvaihto kenttien välissä estää osumat kahden kentän rajan yli.
* Rajat: haku enintään 200 merkkiä ja 20 eri sanaa (`util.search_words`).
* Hakutuloksen yläpuolella lukee esim. `1 of 3 references` ja linkki `show all`,
  joka poistaa haun. Jos mitään ei löydy, näytetään `No references found`.
  Hakulomaketta ei näytetä käyttäjälle, jolla ei ole yhtään viitettä.

### Haku (advanced)

* Hakukentän oikealla puolella ovat allekkain samanlevyiset painikkeet
  `search`, `advanced` ja `delete` (ks. Valittujen viitteiden poisto).
  `advanced` avaa ja sulkee lisäkentät. Se on HTML:n
  `<details>`/`<summary>`-elementti painikkeen näköiseksi tyyliteltynä, joten se
  toimii ilman JavaScriptiä. Auki ollessaan painike on täytetty (musta).
* Lisäkentät eivät ole `<details>`-elementin sisällä vaan sen jälkeen omana
  elementtinään (`#advanced-fields`), jotta ne voivat aueta koko leveydelle
  `advanced`- ja `delete`-painikkeen väliin. CSS näyttää ne, kun `details` on
  auki (`.search-form:has(.advanced[open])`).
* Kentät ja niiden osoiteparametrit:

  | Kenttä | Parametri | Kohdistuu | Ehto |
  | --- | --- | --- | --- |
  | author | `author` | author | jokainen sana löytyy |
  | title | `title` | title | jokainen sana löytyy |
  | published in | `venue` | journal, booktitle, school, institution, organization, howpublished ja publisher | jokainen sana löytyy jostakin näistä |
  | key | `key` | viiteavain | jokainen sana löytyy |
  | from year | `year_from` | year | vuosi ≥ arvo |
  | to year | `year_to` | year | vuosi ≤ arvo |
  | type | `type` | viitteen tyyppi | täsmälleen sama (`any` = ei rajausta); muut kuin päätyypit `more`-valikossa kuten lisäyslomakkeessa |

* Kaikki ehdot yhdistetään JA-ehdoin keskenään ja perushakukentän kanssa.
  Tekstikentissä pätevät samat säännöt kuin perushaussa (sanan osa riittää,
  kirjainkoolla ei väliä), mutta haku kohdistuu vain kyseiseen kenttään:
  perushaku `dijkstra` löytää myös viitteen, jonka osoitteessa sana on,
  `author=dijkstra` vain kirjoittajan.
* Vuodet ovat tietokannassa nelinumeroista tekstiä, joten niitä voi verrata
  suoraan tekstinä. Molemmat päät kuuluvat väliin.
* Advanced-kentät ovat samassa GET-lomakkeessa kuin perushaku, joten koko haku
  on osoitteessa ja `back` palauttaa sen. Selain lähettää myös tyhjät kentät;
  palvelin ohjaa siistittyyn osoitteeseen (`/references?author=martin`), josta
  tyhjät ja tuntemattomat parametrit on pudotettu ja välilyönnit siivottu
  (`util.clean_search_params`).
* Advanced-osio renderöidään auki aina, kun jokin sen parametreista on
  osoitteessa, ja kentät säilyttävät arvonsa.
* Virheellinen vuosi (ei nelinumeroinen) tai tuntematon tyyppi: näytetään
  virheilmoitus ja kyseinen ehto jätetään huomiotta, muut ehdot pätevät
  (`util.search_filters`). Selain estää virheellisen vuoden jo lomakkeessa
  (`pattern`).
* `show all` poistaa sekä perushaun että advanced-ehdot.
* Repositorio: `get_references(user_id, query, filters)`; ehdot rakennetaan
  kiinteistä SQL-lausekkeista (`FILTER_TEXTS`) ja arvot ovat aina parametreja.
* Kumpikaan haku ei muuta tietokannan rakennetta, joten klusterin tietokantaa
  ei tarvitse luoda uudelleen (ks. luku 11).

### Bibtex-sivu (`/references/<id>`)

* Sivu on yksi 46 rem:n levyinen keskitetty palsta, jossa ovat ylhäältä alas
  painikerivi, muokkauslomake (vain muokatessa), kenttälaatikko ja sen alla
  painikkeet `bibtex`, `cite`, `notes` ja `tags`. Painikerivillä `back` on
  vasemmassa reunassa ja `copy bibtex`, `edit` ja `delete` oikeassa reunassa.
  Painikkeet pysyvät laatikoiden reunojen sisäpuolella myös kapealla näytöllä
  (flexbox, rivitys tarvittaessa).
* Kenttälaatikossa (`#details`, `<dl>`) ovat tyyppi, avain ja jokainen täytetty
  kenttä samassa järjestyksessä kuin lomakkeessa. Kenttien nimet ovat lomakkeen
  nimiä ilman sulkeissa olevaa selitystä (`reference_types.SHORT_LABELS`), esim.
  `book title`. Kapealla näytöllä nimi on arvon yläpuolella.
* Kenttälaatikon alla vasemmalta oikealle `bibtex`, `cite`, `notes` ja `tags`
  (`.box-toggle`). Ne näyttävät samalta kuin tyypin `more`-valikko: teksti ja
  ohuella viivalla piirretty kulma, joka kääntyy ylöspäin laatikon ollessa auki;
  avoimen laatikon painike on alleviivattu. Kukin avaa painikkeiden alle oman
  laatikkonsa: BibTeX (`#bibtex`, `<pre>`), viite lähdeluettelon muodossa
  viidellä tyylillä (`#citation`, `citation.to_citations`, ks. alla), muistiinpanot
  (`#notes-box`) tai tagit (`#tags-box`, ks. Tagit). Laatikot ovat
  samannäköisiä (luokka `reference-box`).
* Muistiinpanolaatikko on lomake, jonka tekstikentässä (`#notes-text`,
  tyhjänä harmaa `No notes.`) muistiinpanoja voi muokata suoraan. Sen alla
  ovat reunattomat tekstipainikkeet `save` ja `undo` (ks. Muistiinpanot).
  `save` on `bibtex`-painikkeen ja `undo` `cite`-painikkeen kohdalla: painikkeet,
  laatikot ja `save`/`undo` ovat samassa CSS-ruudukossa (`.reference-panels`,
  neljä sisällön levyistä saraketta), ja painikerivi ja lomake osallistuvat
  siihen `display: contents` -määreellä.
* `cite`-laatikossa tyylit ovat allekkain aakkosjärjestyksessä (APA, Chicago,
  Harvard, IEEE, MLA) `<dl>`-listana (`.citations`), ja tyylit erottaa ohut
  poikkiviiva, joka ulottuu laatikon reunasta reunaan. Tyylin nimi (`<dt>`)
  on pieni ja harmaa, ja sen yläpuolella on leveä väli (viiva ja 1,25rem
  molemmin puolin) ja alapuolella kapea (0,3rem), joten nimi kuuluu selvästi
  alla olevaan viitteeseen (`<dd id="citation-apa">` jne.). Nimen rivillä
  oikeassa reunassa on tekstipainike `copy`, joka kopioi viitteen tekstinä
  (ilman kursivointia) leikepöydälle ja näyttää hetken `copied` (`copy.js`,
  sama skripti kuin `copy bibtex`: jokainen `data-copy-target`-painike
  kopioi nimeämänsä elementin tekstin). Ilman JavaScriptiä `copy`-painikkeet
  on piilotettu.
* Laatikoista on auki enintään yksi; oletuksena kaikki ovat kiinni
  (`hidden`). `reference_boxes.js` avaa painetun painikkeen laatikon ja sulkee
  muut, ja avoimen laatikon painike sulkee sen (`aria-expanded`). Ilman
  JavaScriptiä painikkeet piilotetaan ja laatikot näytetään
  (`<noscript>`-tyyli), jotta mitään ei jää näkymättä. Osoitteen lopun
  `#<laatikko>` avaa kyseisen laatikon sivun latautuessa.
* `copy bibtex` kopioi BibTeXin leikepöydälle myös silloin, kun BibTeX-laatikko
  on kiinni (`copy.js`): ensisijaisesti
  `navigator.clipboard`, ja jos se ei ole käytettävissä (esim. sivu avattu
  muulla kuin localhost-osoitteella ilman HTTPS:ää), varamenetelmänä
  piilotettu tekstikenttä ja `document.execCommand("copy")`. Painikkeen teksti
  vaihtuu hetkeksi muotoon `copied`.
* `back`: listauksen linkit vievät mukanaan nykyisen osoitteensa
  (`?back=/references?...`), joten paluu säilyttää haun.
  `get_back_url()` hyväksyy vain listaussivun osoitteet, jottei parametrilla voi
  ohjata muualle (open redirect).
* Viite haetaan aina ehdolla `user_id = kirjautunut käyttäjä`. Toisen käyttäjän
  viite antaa saman 404-vastauksen kuin olematon, eikä paljasta viitteen
  olemassaoloa.
* Yläpalkissa `view` on alleviivattu myös bibtex-sivulla.

### Muokkaus (`/references/<id>/edit`)

* `edit` avaa saman bibtex-sivun osoitteessa `/references/<id>/edit`:
  painikerivin alla on vain muokkauslomake nykyisillä arvoilla,
  muistiinpanoilla ja tageilla, ja `edit`-painike on täytetty mustaksi.
  Kenttälaatikkoa ja sen alla olevia painikkeita ja laatikoita ei
  muokatessa näytetä. BibTeX on sivulla piilotettuna, jotta `copy bibtex`
  toimii (se kopioi tallennetun version).
* Lomake käyttää samoja kenttiä kuin lisäyslomake (`reference_fields.html`,
  `reference_form.js`) ja samaa validointia. Kentät ovat kahdessa sarakkeessa,
  pitkät kentät (kirjoittaja, otsikko, julkaisu, avain) koko leveydellä.
  Myös tyypin voi vaihtaa; tällöin vanhan tyypin kentät tyhjennetään
  (`update_reference` asettaa jokaisen kenttäsarakkeen, puuttuvat `NULL`iksi).
* Lomakkeen alla `save` ja `cancel`. `save` tallentaa ja palaa samaan
  muokkausnäkymään, jossa `cancel`-painikkeen oikealla puolella lukee `saved`.
  Tieto välitetään flash-viestinä, jonka luokka on `saved`; `layout.html` ei
  näytä sitä muiden ilmoitusten joukossa, joten se näkyy vain lomakkeessa
  ja vain kerran. `cancel` on linkki bibtex-sivulle, eli se sulkee lomakkeen
  tallentamatta mitään.
* Avain: jos kenttä tyhjennetään, avain generoidaan uudelleen kirjoittajasta
  ja vuodesta. Viitteen oma nykyinen avain ei tällöin ole "varattu"
  (`get_cite_keys(..., exclude_id)`), joten `martin2008` ei muutu muotoon
  `martin2008a`. Toisen oman viitteen avain hylätään kuten lisäyksessä.
* Virhetilanteessa lomake pysyy auki annetuilla arvoilla, ja BibTeX sekä
  viitteen tiedot näyttävät edelleen tallennetun version.
* Jos muutettu viite on sama kuin jokin toinen käyttäjän viite, tallennus
  kysytään ensin (ks. Saman viitteen tunnistus).
* `back`-parametri kulkee mukana muokkauksen läpi, joten haku säilyy.

### Poisto (`/references/<id>/delete`)

* `delete` on oma POST-lomakkeensa CSRF-tunnisteella. Selain kysyy
  varmistuksen (`confirm`), koska poistoa ei voi perua.
* Poiston jälkeen ohjataan listaukseen (`back`-osoitteeseen) ja näytetään
  ilmoitus `Reference <avain> deleted`.
* Sekä muokkaus että poisto kohdistuvat aina ehdolla `user_id = kirjautunut
  käyttäjä`; toisen käyttäjän viite antaa 404.
* Muokkaus ja poisto eivät muuta tietokannan rakennetta, joten klusterin
  tietokantaa ei tarvitse luoda uudelleen (ks. luku 11).

### Valittujen viitteiden poisto (`/references/delete`)

* Jokaisen viitelaatikon oikeassa alakulmassa on valintaruutu. Ruudun viiva on
  ohut ja laatikon viivaa tummempi, ja ruutu on pienen marginaalin päässä
  laatikon reunasta. Valittuna ruudussa on kulmasta kulmaan ulottuva rasti,
  joka piirretään ruudun viivalla (CSS-gradientit, `appearance: none`).
* Viitelaatikko on kokonaan linkki, eikä linkin sisällä saa olla lomakekenttiä.
  Siksi valintaruutu on linkin vieressä yhteisessä `.reference-item`-elementissä
  ja asemoitu laatikon päälle. Ruudun klikkaus vain valitsee viitteen.
* Hakupainikkeiden alla on `delete`, joka poistaa kaikki valitut viitteet. Se
  on oma POST-lomakkeensa (`#delete-selected-form`, CSRF-tunniste ja nykyinen
  listan osoite `back`). Valintaruudut ja painike ovat lomakkeen ulkopuolella
  ja liitetään siihen HTML:n `form`-attribuutilla.
* `select.js` pitää painikkeen harmaana ja poissa käytöstä, kun yhtään viitettä
  ei ole valittu, ja kysyy varmistuksen (`Delete 2 references?`). Ilman
  JavaScriptiä painike pysyy poissa käytöstä.
* `delete`-painikkeen vasemmalla puolella on `select all`, joka valitsee kaikki
  listalla näkyvät viitteet (haun tulokset). Kun kaikki on valittu, painikkeen
  teksti on `unselect`, ja se poistaa kaikki valinnat. Painike toimii
  `select.js`:llä eikä lähetä lomaketta (`type="button"`). Se on poissa
  käytöstä, kun haku ei löytänyt yhtään viitettä.
* Palvelin hyväksyy vain positiiviset kokonaislukutunnisteet, kunkin kerran ja
  enintään 500 (`util.selected_ids`), ja poistaa ne yhdellä kyselyllä ehdolla
  `user_id = kirjautunut käyttäjä` (`reference_repository.delete_references`).
  Toisen käyttäjän viitteiden tunnisteet ohitetaan.
* Poiston jälkeen palataan samaan listaan hakuineen ja näytetään
  `2 references deleted`. Jos mitään ei valittu, näytetään `No references
  selected`, ja jos mikään valituista ei ollut käyttäjän, `No references
  deleted`.
* Tietokannan rakenne ei muutu, joten klusterin tietokantaa ei tarvitse luoda
  uudelleen (ks. luku 11).

### Tagit valituille viitteille (`/references/tags`)

* `select all`- ja `create .bib` -painikkeen välissä on `add tags`. Se on harmaa
  ja poissa käytöstä, kun yhtään viitettä ei ole valittu (`select.js`), ja
  painettuna (laatikko auki) täytetty kuten avoin `advanced`.
* Painike avaa laatikon (`add_tags.js`), joka on neljän painikkeen levyinen
  (vasemmanpuoleisimman painikkeen vasemmasta reunasta `delete`-painikkeen
  oikeaan reunaan) ja pienen marginaalin (0,5rem) päässä niiden alapuolella.
  Skripti laskee paikan painikkeista, koska `select all` on tekstien levyisen
  rivin oikeassa reunassa; paikka lasketaan uudelleen ikkunan koon muuttuessa.
  Yksi rivi tageja mahtuu painikkeiden ja ylimmän viitteen väliin, eikä
  laatikko leveällä näytöllä peitä viitteiden määrää vasemmassa reunassa.
  Laatikko on irti sivun virrasta (`position: absolute`), joten useampi rivi
  kasvattaa sitä ylimmän viitteen päälle siirtämättä sisältöä.
* Laatikossa on sama tagieditori kuin lisäyslomakkeessa (`tag_editor.js`:
  tagit laatikkoina `×`:n kanssa, `+`, Enter ja tagiehdotukset) ja oikeassa
  reunassa ylimmällä rivillä tekstipainike `save`. Editori pitää pilkuilla
  erotellun piilokentän `tags` ajan tasalla; kenttä ja `save` kuuluvat
  valittujen viitteiden lomakkeeseen (`form="delete-selected-form"`), ja
  `formaction` ohjaa sen osoitteeseen `/references/tags` kuten `create .bib`.
  Kirjoitettu mutta Enterillä lisäämätön tagi lähtee mukaan. Kun laatikko
  avataan, uuden tagin kenttä on valmiiksi auki ja kohdistettu
  (`add_tags.js` painaa editorin `+`:aa), joten tagin voi kirjoittaa heti.
* Laatikko sulkeutuu painikkeesta, Escillä (ensimmäinen Esc sulkee uuden
  tagin kentän, jos se on auki) ja kun yhtään viitettä ei ole enää valittuna,
  mutta ei ulkopuolelle klikattaessa.
* Palvelin lukee valitut viitteet vain käyttäjän omista ja tarkistaa tagit
  (`util.validate_tags`) sekä sen, ettei minkään viitteen tagimäärä ylitä
  rajaa. Jos jokin tarkistus ei mene läpi, mitään ei lisätä.
  `tag_repository.add_tags_to_references` lisää tagit kaikkiin viitteisiin
  yhdellä commitilla, ja viitteen olemassa olevat tagit säilyvät. Käyttäjä
  palaa samaan listaan ja hakuun, ja ilmoitus kertoo, moneenko viitteeseen
  tagit lisättiin.

### .bib-tiedosto valituista viitteistä (`/references/bib`)

* `add tags`- ja `delete`-painikkeen välissä on `create .bib`. Se on harmaa ja
  poissa käytöstä, kun yhtään viitettä ei ole valittu (`select.js`).
* Painike lähettää saman lomakkeen kuin `delete` (valintaruudut, CSRF-tunniste
  ja `back`), mutta `formaction`-attribuutti ohjaa sen osoitteeseen
  `/references/bib`. Varmistusta ei kysytä, koska mitään ei muuteta.
* Palvelin hakee valitut viitteet yhdellä kyselyllä vain käyttäjän omista
  (`reference_repository.get_references_by_ids`, uusin ensin, samassa
  järjestyksessä kuin listalla) ja palauttaa ne BibTeX-muodossa
  (`bibtex.to_bibtex`) tyhjällä rivillä erotettuina. Vastauksen tyyppi on
  `application/x-bibtex`, ja `Content-Disposition: attachment` saa selaimen
  tallentamaan sen tiedostoon `references.bib`. Sivu ja valinnat pysyvät
  ennallaan.
* Jos yhtään omaa viitettä ei valittu, palataan listaan ilmoituksella
  `No references selected`.
* Tietokannan rakenne ei muutu tässäkään, joten klusterilla ei tarvita toimenpiteitä.

### BibTeX-muotoilu (`bibtex.to_bibtex`)

```
@article{dijkstra1968,
  author  = {Dijkstra, Edsger W.},
  title   = {Go To Statement Considered Harmful},
  journal = {Communications of the ACM},
  year    = {1968},
  pages   = {147--148}
}
```

* Kentät samassa järjestyksessä kuin lomakkeessa, vain täytetyt kentät,
  `=`-merkit tasattuna, arvot aaltosulkeissa.
* Sivuvälin yksittäinen viiva numeroiden välissä muutetaan BibTeXin
  kaksoisviivaksi (`12-34` → `12--34`).
* Merkit `&`, `%` ja `#` escapoidaan (`\&`), ellei käyttäjä ole jo tehnyt sitä.
  Kentät `doi`, `isbn` ja `url` kirjoitetaan sellaisinaan.
* Muuhun sisältöön ei kosketa: ääkköset säilyvät UTF-8:na (toimii nykyisillä
  LaTeX-asennuksilla), ja käyttäjä voi kirjoittaa itse LaTeX-merkintää, esim.
  `{UNIX}` isojen kirjainten suojaamiseksi tai `$O(n)$`.
* Koska arvot kääritään aaltosulkeisiin, pariton `{` tai `}` rikkoisi tietueen.
  Siksi lisäyksen validointi hylkää kentät, joiden aaltosulkeet eivät täsmää.

### Lähdeluettelomuoto (`citation`)

`citation.to_citations` palauttaa viitteen viidellä tyylillä listana
(tunniste, nimi, viite); tyylit ja niiden järjestys ovat listassa
`citation.STYLES`. Kukin tyyli on omassa moduulissaan (`to_apa`, `to_chicago`,
`to_harvard`, `to_ieee`, `to_mla`).

| Tyyli | Esimerkki (artikkeli) |
| --- | --- |
| APA 7 | Martin, R. C., & Fowler, M. (2008). Clean Code. *Journal of Software*, *3*(2), 10–20. https://doi.org/10.1000/182 |
| Chicago 17 (notes and bibliography, lähdeluettelo) | Martin, Robert C., and Martin Fowler. “Clean Code.” *Journal of Software* 3, no. 2 (2008): 10–20. https://doi.org/10.1000/182. |
| Harvard (Cite Them Right) | Martin, R.C. and Fowler, M. (2008) ‘Clean Code’, *Journal of Software*, 3(2), pp. 10–20. Available at: https://doi.org/10.1000/182 |
| IEEE | R. C. Martin and M. Fowler, “Clean Code,” *Journal of Software*, vol. 3, no. 2, pp. 10–20, 2008, doi: 10.1000/182. |
| MLA 9 | Martin, Robert C., and Martin Fowler. “Clean Code.” *Journal of Software*, vol. 3, no. 2, 2008, pp. 10–20. https://doi.org/10.1000/182. |

Yhteiset ratkaisut:

* Nimet luetaan BibTeXin tavoin (`citation/names.py`): `Sukunimi, Etunimi`,
  `Etunimi Sukunimi`, `von Sukunimi, Jr, Etunimi`; pienellä alkavat sanat
  (van, de la) ovat von-osa. Nimet erotetaan `and`-sanan kohdalta, paitsi
  aaltosulkeiden sisällä; kokonaan aaltosulkeissa oleva nimi
  (`{ACME Inc.}`) on organisaatio, jota ei jaeta. Nimikirjaimet muodostetaan
  etunimistä (`Jean-Paul` → `J.-P.`, Harvardissa ilman välilyöntiä `R.C.`).
* Tekijöitä näytetään tyylin rajaan asti: APA 20 (sen yli 19, `. . .` ja
  viimeinen), Chicago 10 (yli: 7 ja `et al.`), Harvard 3, IEEE 6 ja MLA 2
  (yli: ensimmäinen ja `et al.`).
* Ilman kirjoittajia alkuun tulevat toimittajat tyylin merkinnällä (`(Ed.)`,
  `ed.`, `(ed.)`, `Ed.`, `editor`), ja ilman kumpiakaan otsikko. Puuttuva
  vuosi on APA:ssa ja Chicagossa `n.d.`, Harvardissa `(no date)`, ja IEEE ja
  MLA jättävät sen pois.
* Tyypit on ryhmitelty sen mukaan, miten tyylit ne kirjoittavat
  (`common.KINDS`): artikkeli, kirja (book, booklet, manual, misc,
  proceedings), kirjan luku (inbook), kirjan tai konferenssin osa
  (incollection, inproceedings, conference), opinnäyte, raportti ja
  julkaisematon käsikirjoitus. Artikkelien ja osien otsikot ovat
  lainausmerkeissä (APA:ssa ilman), kirjojen kursiivilla.
* Otsikoiden kirjainkokoa ei muuteta, vaikka APA ja Harvard käyttävät
  virkekokoa, koska erisnimiä ei voi tunnistaa luotettavasti.

APA:n muodot tyypeittäin:

| Tyyppi | Muoto |
| --- | --- |
| article | Kirjoittajat (vuosi). Otsikko. *Journal*, *volume*(number), sivut. DOI |
| book | Kirjoittajat (vuosi). *Otsikko* (edition ed.). Address: Publisher. ISBN |
| inproceedings, conference | Kirjoittajat (vuosi). Otsikko. In Toimittajat (Eds.), *Booktitle* (pp. sivut). Publisher. Organization. DOI |
| booklet | Kirjoittajat (vuosi). *Otsikko*. Howpublished. Address. |
| inbook | Kirjoittajat (vuosi). *Otsikko* (Chapter luku, pp. sivut, edition ed.). Address: Publisher. |
| incollection | Kirjoittajat (vuosi). Otsikko (Chapter luku). In Toimittajat (Eds.), *Booktitle* (pp. sivut). Address: Publisher. |
| manual | Kirjoittajat (vuosi). *Otsikko* (edition ed.). Address: Organization. |
| mastersthesis | Kirjoittajat (vuosi). *Otsikko*. [Master's thesis, School]. Address. |
| phdthesis | Kirjoittajat (vuosi). *Otsikko*. [Doctoral dissertation, School]. Address. |
| misc | Kirjoittajat (vuosi). *Otsikko*. Howpublished. |
| proceedings | Toimittajat (Eds.) (vuosi). *Otsikko* (Vol. volume). Series. Address: Publisher. Organization. |
| techreport | Kirjoittajat (vuosi). *Otsikko* (Report No. number). Address: Institution. |
| unpublished | Kirjoittajat (vuosi). *Otsikko*. [Unpublished manuscript]. |

* Jos kirjoittajia ei ole, alkuun tulevat toimittajat merkinnällä `(Ed.)` tai
  `(Eds.)`. Jos ei kumpiakaan, otsikko siirtyy alkuun ja vuosi sen perään:
  `Otsikko. (2020). …`. Puuttuva vuosi näytetään muodossa `(n.d.)`.
* Kaikilla tyypeillä loppuun lisätään note, DOI ja URL, jos ne on annettu.

* Valinnaiset kentät jätetään pois, jos ne ovat tyhjiä.
* Kirjoittajat yhdistetään muotoon `A, & B` tai `A, B, & C`, ja etunimistä
  näytetään nimikirjaimet (`Martin, R. C.`). Kirjan tai konferenssin
  toimittajat ovat muodossa `In R. Roe & P. Poe (Eds.), …`.
* Sivuvälin viiva muutetaan ajatusviivaksi (`12-34` → `12–34`), ja DOI:n eteen
  lisätään `https://doi.org/`, ellei se jo ole osoite.
* Pistettä ei lisätä, jos teksti päättyy jo pisteeseen, kysymys- tai
  huutomerkkiin.
* Funktio palauttaa valmiin HTML:n (`Markup`), jossa kursivointi on
  `<i>`-elementteinä. Jokainen kentän arvo escapoidaan (`markupsafe.escape`),
  joten käyttäjän syöttämä HTML näkyy tekstinä. LaTeX-merkintää ei muunneta.

## 9. Käyttöliittymä

* **Yläpalkki** (vain kirjautuneelle, kaikilla sivuilla): vasemmalla `add` ja
  `view` (ylläpitäjällä vain `users`), keskellä sovelluksen nimi, oikealla
  `profile` ja `log out`.
  Sivu, jolla ollaan, on alleviivattu (luokka `active`). Kapealla näytöllä
  sovelluksen nimi on omalla rivillään ylimpänä ja linkit sen alla.
* **Users-sivu** (`users.html`, ylläpitäjä): käyttäjät riveittäin ohuiden
  viivojen välissä: tunnus, harmaalla viitteiden määrä (ylläpitäjällä `admin`)
  ja rivin oikeassa reunassa `delete`.
* **Profiilisivu** (`profile.html`): ylimpänä käyttäjätunnus hieman muuta
  tekstiä suurempana, ja sen alla on reilu väli. Sen jälkeen osiot `change
  password`, `delete account` ja `theme`, joita erottaa ohut viiva. Teemat
  ovat rivissä tekstilinkkeinä kuten viitetyypit, ja valittu on alleviivattu.
* **Väritys (theme: dark / light / purple / blue / green):** valitaan
  profiilisivulta, ja valinta tallennetaan evästeeseen `theme` (vuoden
  ajaksi), ja palvelin asettaa sen `<html data-theme="...">`-attribuuttiin, joten
  sivu piirtyy heti oikeilla väreillä. Oletus on `light`. Kaikki värit ovat
  `main.css`:n muuttujia (`--text`, `--background`, `--muted`, `--line`, …), ja
  tumma väritys (`:root[data-theme="dark"]`) vaihtaa vain niiden arvot:
  valkoisen tilalla on hieman ruskeansävyinen tummanharmaa (`#2a2724`) ja
  mustan ja tummanharmaan tilalla luunvalkoinen (`#ede8df`). Valitun viitteen
  tausta (`--selected-background`) on vaaleassa värityksessä luunvalkoinen ja
  tummassa hieman muuta taustaa vaaleampi. `purple`: tausta tumma
  sinertävänharmaa (`#1f1f28`), teksti violetti (`#b2a2cc`), laatikoiden
  reunat harmaansiniset (`#54546d`), himmeämmät tekstit hieman tummempaa violettia (`#8a7ca9`) ja
  valitun viitteen tausta aavistuksen muuta taustaa vaaleampi (`#272733`);
  yläpalkin tekstit ovat luunvalkoiset (`#ede8df`). `blue` on sama kuin
  `purple`, mutta violetin tilalla on harmaansininen samalla vaaleudella ja
  samoilla sävyeroilla (tausta `#1f2328`, teksti `#b0c1d4`, himmeät tekstit
  `#7c91a9`, reunat `#54606d`, valitun viitteen tausta `#272d33`). `green`
  on samanlainen, mutta sävy on vihreä aavistuksen turkoosiin päin (tausta
  `#1f2825`, teksti `#b0d4c7`, himmeät tekstit `#7ca998`, reunat `#546d64`,
  valitun viitteen tausta `#27332f`). Lomakekentät ja vierityspalkit
  seuraavat väritystä (`color-scheme`).
* **Kirjautumis- ja rekisteröintisivu:** ei yläpalkkia, vain sovelluksen nimi
  lomakkeen yläpuolella. Kirjautumissivulla `register`-painike vie
  rekisteröintisivulle, jolta pääsee takaisin painikkeella `back to log in`.
* Käyttöliittymän tekstit ovat englanniksi ja pienellä kirjoitettuja.
* Virheilmoitukset ovat punaisia; onnistumisilmoitukset
  (`.flash.notice`) ovat tavallisen tekstin värisiä.
* Listaus ja bibtex-sivu käyttävät samaa 46 rem:n keskitettyä palstaa;
  bibtex-sivun painikkeet ovat palstan sisällä BibTeX-laatikon yläpuolella.
* Yläpalkillisilla sivuilla (listaus, lisäys, bibtex-sivu) sisällön yläpuolella
  on noin painikkeen korkeuden verran lisätilaa.
* Advanced-haun kentät ovat kahdessa sarakkeessa samalla lomaketyylillä kuin
  lisäyslomake; tyyppi valitaan samanlaisilla tekstivalinnoilla kuin
  lisäyslomakkeessa.

## 10. Testaus ja CI

### pytest (`src/tests/`)

| Tiedosto | Kattaa |
| --- | --- |
| `validation_test.py` | Käyttäjätunnuksen ja salasanan säännöt |
| `user_repository_test.py` | Käyttäjän luonti, hajautus, uniikkius, kirjautumisen tarkistus, käyttäjän poisto kokonaan tai ei lainkaan (tietokannan virhe kesken poiston) |
| `db_helper_test.py` | Taulujen luonti, nollaus ja tyhjennys; tagitaulujen lisäys vanhaan tietokantaan; vanhan tietokannan päivitys (data, tunnisteet, uudet ja valinnaiset sarakkeet, indeksi ja rajoitteet säilyvät, viitteiden tagit säilyvät, vain kerran, epäonnistunut kopiointi jättää vanhan taulun) |
| `login_test.py` | Reitit Flaskin testiasiakkaalla: ohjaukset, rekisteröinti, kirjautuminen, uloskirjautuminen, yläpalkki, `/reset_db` |
| `reference_validation_test.py` | Tyyppimäärittelyt, viitteen ja avaimen validointi, aaltosulkeiden täsmäys, sukunimen poiminta, avaimen generointi |
| `reference_repository_test.py` | Viitteen tallennus ja luku, avaimen uniikkius ja generointi, käyttäjäkohtaisuus, erikoismerkit, viiteavainrajoite, muu tietokannan virhe muokkauksessa ei ole avainristiriita |
| `bibtex_test.py` | BibTeX-muotoilu kaikille tyypeille, erikoismerkit, sivuvälit |
| `citation_test.py` | APA-muoto kaikille tyypeille pakollisilla ja kaikilla kentillä, kirjoittajien yhdistäminen nimikirjaimin, pisteet, sivuvälit, escapointi |
| `citation_styles_test.py` | Nimien jäsennys (järjestykset, von, Jr, organisaatio, sanat aaltosulkeissa, LaTeX, `and` aaltosulkeissa) ja nimikirjaimet (ylimääräinen yhdysmerkki, sulkematon aaltosulje); jokainen tyyli artikkelille, kirjalle, konferenssijulkaisulle ja toimittajille; MLA:n yli kaksi toimittajaa, Harvardin numero ilman volumea, IEEE ilman otsikkoa; tekijämäärän rajat, toimittajat ilman kirjoittajia, puuttuva vuosi, kysymysmerkkiin päättyvä otsikko, otsikko alussa ilman tekijöitä, escapointi; jokainen tyyppi jokaisella tyylillä kaikilla ja vain pakollisilla kentillä ilman tyhjiä osia; tyylien järjestys |
| `references_test.py` | Listaus (sisältö, järjestys, vain omat viitteet, escapointi), bibtex-sivu (sisältö, painikkeiden järjestys, laatikoiden järjestys, lähdeviite- ja kenttälaatikko sekä niiden escapointi, cite-laatikon tyylit nimineen ja `copy`-painikkeineen, 404 toisen käyttäjän viitteelle), back-osoitteen rajaus |
| `notes_test.py` | Muistiinpanojen validointi (rivinvaihdot, tyhjä, pituusraja), lomakkeen kenttä, tallennus kaikilla tyypeillä, arvon säilyminen virheessä, muokkaus ja poisto, ei vaikuta saman viitteen tunnistukseen eikä hakuun, ei BibTeXissä, lähdeviitteessä eikä .bib-tiedostossa, bibtex-sivun painikkeet ja laatikot (järjestys, oletuksena kiinni, toiminta ilman JavaScriptiä), muistiinpanojen tallennus laatikosta (save ja undo, vain muistiinpanot muuttuvat, tyhjennys, paluu hakuun, pituusraja, CSRF, kirjautuminen, toisen käyttäjän viite) |
| `edit_reference_test.py` | Bibtex-sivun edit- ja delete-painikkeet, muokkauslomake (nykyiset arvot, sijainti, ei muuta lomakkeen alla, back-osoitteen säilyminen), tallennus (lomake pysyy auki, `saved` kerran `cancel`-painikkeen oikealla puolella, ei epäonnistuneessa tallennuksessa; kentät, tyypin vaihto, avaimen vaihto ja uudelleengenerointi, virhetilanteet), poisto, kirjautumis- ja CSRF-vaatimus, toisen käyttäjän viitteet |
| `doi_test.py` | DOI:n poiminta eri muodoista ja virheelliset syötteet, tyyppien muunnos, kentät tyypeittäin, nimet (von, Jr, organisaatiot), otsikko ja alaotsikko, vuosi, doi.org-pyyntö ja sen virheet (404, muu tila, ei JSONia, yhteysvirhe, aikakatkaisu), testitiedostot; DOI-kenttä vain tyypeillä, joilla se on; lisäyssivun DOI- tai linkkikenttä ja `autofill` (paikka, pituusraja, ensimmäinen lähetyspainike lisää, DOI-kenttä muiden joukossa, muokkauslomake ennallaan), täyttö (tyyppi, kentät, linkistä pelkkä DOI DOI-kenttään, more-tyyppi, avain, tagit, muistiinpanot ja linkki säilyvät, vanhat kentät ja DOI tyhjenevät, virheet jättävät lomakkeen ennalleen, ei tallenna, CSRF, kirjautuminen), hakukenttää ei tallenneta |
| `add_reference_test.py` | Lisäysreitti: lomake, kaikki kolme tyyppiä, virhetilanteet, arvojen säilyminen ja escapointi, kirjautumis- ja CSRF-vaatimus |
| `search_test.py` | Hakusanojen pilkkominen, haku jokaisesta kentästä, kirjainkoko ja ääkköset, usea sana, erikoismerkit, vain omat viitteet, listaussivun hakulomake ja tulokset, paluu hakuun |
| `advanced_search_test.py` | Hakuparametrien siivous ja validointi, jokainen suodatin erikseen ja yhdessä, ero perushakuun, erikoismerkit, vain omat viitteet, listaussivun advanced-osio (auki/kiinni, arvojen säilyminen), osoitteen siistiminen, virheelliset arvot, paluu hakuun |
| `bib_file_test.py` | .bib-tiedosto valituista viitteistä: painike listalla, tiedoston sisältö ja järjestys, lataus (`Content-Disposition`), erikoismerkit, ei muutoksia, ei valintoja, vain omat viitteet, CSRF, kirjautuminen, repositorio |
| `duplicate_test.py` | Saman viitteen tunnistus (sama tyyppi ja kentät, avaimesta riippumatta; yksi kenttä, tyyppi tai käyttäjä eri; muokattava viite ohitetaan), vahvistusikkuna lisäyksessä ja muokkauksessa, mitään ei tallenneta ennen vahvistusta, arvojen säilyminen, `confirm_duplicate`, ei ikkunaa tavallisesti |
| `more_types_test.py` | Viite-olion tyhjät ja tuntemattomat kentät, kopiointi ja pickle; Uusien tyyppien kentät ja pakolliset kentät, validointi, avain ilman kirjoittajaa tai vuotta, BibTeX ja lähdeluettelomuoto jokaiselle tyypille, listaus (toimittaja, n.d., julkaisupaikka), haku uusista kentistä ja tyypeistä, more-valikko lisäys- ja muokkauslomakkeessa sekä haussa |
| `tags_test.py` | Tagin validointi (pienet kirjaimet, välilyönnit, pilkku, `+`, pituus, enimmäismäärä, toistot), tagit lisäys- ja muokkauslomakkeella, virheet ja arvojen säilyminen, ehdotukset, järjestys käytön mukaan, käyttämättömien tagien poisto (muokkaus, poisto, valittujen poisto, tagin poisto), käyttäjäkohtaisuus, listauksen tagit ilman `+`:aa, tagin listaus (pienet kirjaimet, erikoismerkit, haku tagin sisällä), ei haussa eikä BibTeXissä, `all tags` (paikka, järjestys, kaikki tagit myös haussa, vain omat, ei tageja ei painiketta, ei `+`:aa, suodatuskenttä, `×` ja `no matching tags`), tags-painike ja -laatikko, tagin lisäys ja poisto laatikosta (paluu hakuun, CSRF, kirjautuminen, toisen käyttäjän viite) ; tagit valituille viitteille (painike ja laatikko, lisäys kaikkiin valittuihin, olemassa olevat säilyvät, paluu hakuun, ei valintoja, ei tageja, virheellinen tagi, tagiraja, toisen käyttäjän viitteet, CSRF, kirjautuminen) |
| `theme_test.py` | Teemat ja niiden järjestys, tuntematon teema on light, paluuosoitteen rajaus sovelluksen omiin sivuihin, oletuksena light, valinnan tallennus evästeeseen (HttpOnly, SameSite, vuosi) ja säilyminen, paluu samaan hakuun, ei ohjausta toiselle sivustolle, tuntematon teema 404, toimii ilman kirjautumista, teemat profiilisivun viimeisenä osiona (teemat, paluu profiiliin, valittu merkitty), ei theme-valikkoa yläpalkissa, jokaisen tumman teeman värit |
| `admin_test.py` | Ylläpitäjän komento (luonti, salasanan vaihto, tavallista käyttäjää ei muuteta, tunnuksen ja salasanan säännöt, käyttö), ohjaus kirjautumisen jälkeen, yläpalkki molemmille rooleille, viitereitit ohjaavat ylläpitäjän `/users`, ylläpitäjän profiilisivu ilman tilin poistoa ja salasanan vaihto, rekisteröinti tekee aina tavallisen käyttäjän; users-sivu (järjestys, viitemäärät, `admin`, `delete` vain tavallisille, vahvistus, vain ylläpitäjälle, kirjautuminen); käyttäjän poisto (viitteet ja tagit, muiden data säilyy, poistettu kirjataan ulos eikä voi kirjautua, ylläpitäjää ei poisteta, 404, CSRF, tavallinen käyttäjä ei voi poistaa) |
| `profile_test.py` | `profile` yläpalkissa ja sen alleviivaus, kirjautumisvaatimus, profiilisivun järjestys (käyttäjätunnus, osiot), lomakkeiden kentät ja varoitus; salasanan vaihto (uusi toimii, vanha ei, istunto jatkuu, virheet: väärä nykyinen, pituus, eri salasanat, CSRF, kirjautuminen, vain oma salasana); tilin poisto (viitteet, tagit ja niiden liitokset poistuvat, istunto tyhjenee, kirjautuminen ei onnistu, tunnus vapautuu, muiden käyttäjien data säilyy, väärä salasana ei poista, CSRF, kirjautuminen) |
| `delete_selected_test.py` | Valittujen viitteiden tunnisteiden siivous, listan delete- ja select all -painike, lomake ja valintaruudut, poisto (yksi, useita, kaikki), ilmoitukset, paluu hakuun, back-osoitteen rajaus, ei valintoja, tuntemattomat tunnisteet, CSRF, kirjautuminen, toisen käyttäjän viitteet, repositorio |

`conftest.py` asettaa `DATABASE_URL`:n väliaikaistiedostoon ennen sovelluksen
importtaamista, joten testit eivät koske kehitystietokantaan. Jokainen testi
alkaa tyhjästä tietokannasta (`setup_db()` automaattisessa fixturessa).
Fixture `actions` tarjoaa apumetodit `register`, `login`, `logout`, `session` ja
`add_reference` (lähettää oletuksena kelvollisen artikkelin CSRF-tunnisteineen).

### Robot Framework (`src/story_tests/`)

Storyjen hyväksymisehdot on kirjattu Robot-tiedostoihin, ei backlogiin: kunkin
tiedoston alussa (`Documentation`) ovat sen storyt numeroineen (esim. `US#42`) ja
niiden hyväksymisehdot. Ehdot, joita ei voi testata selaimella (esim. datan
säilyminen tietokannan päivityksessä), on merkitty yksikkötestien tiedostoilla.
Backlogin storyistä on linkki hyväksymistestien tiedostoihin.

`login.robot` testaa samat käyttäjätarinat oikealla selaimella (Chromium):
ohjaus kirjautumissivulle, rekisteröinti ja sen virhetilanteet, kirjautuminen,
uloskirjautuminen sekä yläpalkin linkit ja alleviivaus. Yhteiset avainsanat ovat
`resource.robot`issa. Tietokanta tyhjennetään ennen jokaista testiä (`/reset_db`).

`add_reference.robot` testaa lisäyslomakkeen: kenttien vaihtuminen tyypin
mukaan, "(optional)"-merkinnät, kaikkien kolmen tyypin lisääminen, oma ja
generoitu avain, käytössä oleva avain, selaimen pakollisuus- ja
vuosilukutarkistukset sekä se, etteivät piilotetut kentät estä lähetystä.

`doi.robot` testaa täytön DOI:lla selaimessa (hyväksymisehdot tiedoston
alussa): DOI- tai linkkikentän ja `autofill`-painikkeen paikka sekä
DOI-kenttä muiden kenttien joukossa, artikkelin täyttö ACM-linkistä,
more-valikon tyyppi, Enter hakukentässä, täytetyn viitteen lisäys Enterillä
muussa kentässä, ei tallennusta, avaimen ja muistiinpanojen säilyminen,
virheilmoitukset, kirja ilman DOI-kenttää sekä kapea näyttö. Vastaukset tulevat testitiedostoista.

`references.robot` testaa listauksen ja bibtex-sivun: tyhjä lista, järjestys,
laatikon reunus, laatikon klikkaus, copy-painike (leikepöydän sisältö luetaan
selaimesta ja verrataan sivun BibTeXiin; selainkontekstille annetaan
leikepöytäoikeudet), painikkeiden sijainti kenttälaatikon yläpuolella sen
reunojen sisällä (myös 360 px leveällä näytöllä), kenttälaatikko ylimpänä ja
BibTeX-, lähdeviite- ja muistiinpanolaatikko painikkeiden alla samanlevyisinä,
laatikoiden sisältö, back-painike, se ettei toisen käyttäjän viitettä näe sekä
`cite`: tyylit nimineen aakkosjärjestyksessä, kursivointi jokaisessa tyylissä,
nimen yläpuolella selvästi suurempi väli kuin alapuolella, nimen koko ja väri,
`copy` nimen oikealla puolella, viitteen kopiointi leikepöydälle ja `copy
bibtex` edelleen BibTeXille.

`search.robot` testaa haun selaimessa: yksi hakukenttä listan yläpuolella,
haku otsikolla, kirjoittajalla ja vuodella, kirjainkoko ja ääkköset,
enter-näppäin, tulokseton haku, `show all` ja paluu hakutulokseen
bibtex-sivulta.

`advanced_search.robot` testaa advanced-haun selaimessa: painikkeen sijainti
hakukentän alla, kenttien avaaminen ja sulkeminen, haku jokaisella kentällä,
ehtojen yhdistäminen, osion pysyminen auki haun jälkeen, virheellinen vuosi,
`show all` ja paluu hakutulokseen bibtex-sivulta.

`edit_reference.robot` testaa muokkauksen ja poiston selaimessa: lomakkeen
avautuminen nykyisillä arvoilla ilman kenttälaatikkoa ja sen alla olevia
painikkeita, painikkeet lomakkeen yläpuolella, save (lomake pysyy auki ja
`saved` näkyy `cancel`-painikkeen oikealla puolella) ja cancel, `copy bibtex` kopioi viimeksi tallennetun BibTeXin, tyypin ja avaimen vaihto, virheellinen arvo,
muutoksen näkyminen BibTeXissä, tiedoissa ja listassa, paluu hakuun
sekä poisto varmistuksineen (hyväksytty ja peruttu).

`delete_selected.robot` testaa valittujen viitteiden poiston selaimessa:
`search`, `advanced` ja `delete` samanlevyisinä allekkain ja niiden välit,
`delete` advanced-kenttien alapuolella, harmaa painike ilman valintoja,
valintaruudun paikka laatikon oikeassa alakulmassa ja sen viiva, rasti
valittuna, se ettei valinta avaa viitettä, poisto varmistuksineen
(hyväksytty ja peruttu) ja paluu hakuun sekä `select all` / `unselect`
(sijainti, kaikkien valinta ja valintojen poisto, tekstin vaihtuminen käsin
valittaessa, vain hakutulokset, poissa käytöstä ilman tuloksia).

`bib_file.robot` testaa .bib-tiedoston selaimessa: `create .bib` -painikkeen
paikka `select all`- ja `delete`-painikkeen välissä, harmaannus valintojen
mukaan, ladatun tiedoston nimi ja sisältö (valitut ja kaikki viitteet) sekä se,
ettei lataus kysy varmistusta, poista mitään tai muuta sivua.
Selainkonteksti hyväksyy lataukset (`acceptDownloads`), ja tiedosto
tallennetaan väliaikaishakemistoon.

`duplicate.robot` testaa saman viitteen vahvistusikkunan selaimessa: teksti ja
painikkeet, modaalisuus, painikkeiden tyyli (ei selaimen kohdistusreunusta),
`add` lisää viitteen uudella avaimella, `cancel` ja Esc sulkevat ikkunan
lomakkeen jäädessä täytetyksi, erilainen viite lisätään kysymättä sekä
muokkauksen `save`- ja `cancel`-valinnat.

`more_types.robot` testaa `more`-valikon selaimessa: sijainti päätyyppien
vieressä samalla rivillä, valikon tyypit, sama ulkoasu kuin muissa
valinnoissa ja ohut kulma, valitun tyypin nimi alleviivattuna sanan `more`
tilalla ja tyypin kentät, paluu päätyyppiin, sulkeminen Escillä ja
ulkopuolelle klikkaamalla, uuden tyypin viitteen lisäys, listaus ja BibTeX,
`misc` ilman kirjoittajaa ja vuotta, avain toimittajasta ilman kirjoittajaa,
muokkauslomake sekä advanced-haun
tyyppisuodatin.

`notes.robot` testaa muistiinpanot ja bibtex-sivun painikkeet selaimessa:
muistiinpanokenttä isona laatikkona lomakkeen lopussa, kenttälaatikko näkyvissä
ja muut laatikot kiinni aluksi, `bibtex`, `cite` ja `notes` rivissä
kenttälaatikon alla, niiden ulkoasu (ei reunusta, ohut kulma, alleviivaus
auki ollessa), vain yksi laatikko auki kerrallaan ja sulkeminen omasta
painikkeesta, rivinvaihtojen säilyminen, `No notes.`, muistiinpanot eivät
BibTeXissä eivätkä lähdeviitteessä, `copy bibtex` BibTeX-laatikon ollessa kiinni,
muistiinpanojen muokkaus lomakkeella sekä kirjoittaminen ja tallennus suoraan
laatikossa (`save`, laatikko auki tallennuksen jälkeen, `undo` palauttaa
tallennetun tai tyhjentää, tallentamaton muutos häviää, `save` `bibtex`-painikkeen
ja `undo` `cite`-painikkeen kohdalla, leveys kapealla näytöllä) sekä kaikki
laatikot näkyvissä ilman JavaScriptiä (selainkonteksti `javaScriptEnabled=False`).

`tags.robot` testaa tagit selaimessa: tagien kirjoitus lisäyslomakkeella
pienillä kirjaimilla yksi kerrallaan `+`:lla (Enter sulkee kentän), `+` ja pilkku eivät käy tagiksi, tagin poisto
lomakkeessa, Esc ja `×` sulkevat kentän (myös tags-laatikossa), tagilaatikon koko, listauksen tagirivi
oikeassa reunassa valintaruudun vieressä alimman tekstirivin kohdalla yleisin
ensin (myös kapealla näytöllä), `...` kun
kaikki tagit eivät mahdu (myös kapealla näytöllä), ei `+`:aa listauksessa,
tagin klikkaus, `tags`-painike `notes`-painikkeen vieressä, tags-laatikon tagit
ja `+`, tagin lisäys ja poisto laatikossa, muokkauslomake, käyttämättömän
tagin katoaminen viitteen poiston jälkeen sekä `all tags`: teksti samalla
rivillä kuin `advanced` ja vasen reuna hakukentän ohjetekstin kohdalla (myös
kapealla näytöllä), laatikko listan päällä sitä siirtämättä ja päättyen ennen
`select all` -painiketta, kapealla näytöllä koko lomakkeen levyisenä niin,
etteivät alla olevat painikkeet näy osittain laatikon alta, `all tags` ja
`add tags` auki yhtä aikaa päällekkäin menemättä, tagien järjestys,
suodatus (kirjainkoosta riippumatta, `×` vain tekstin kanssa, tyhjennys, `no
matching tags`, Enter ei hae), sulkeminen Escillä ja painikkeesta mutta ei
ulkopuolelle klikkaamalla sekä tagin klikkaus.
Lisäksi `add tags`: paikka `select all`- ja `create .bib` -painikkeen välissä ja
harmaannus ilman valintoja, laatikko neljän painikkeen levyisenä niiden alla
ja ylimmän viitteen yläpuolella peittämättä viitteiden määrää, useampi rivi
viitteen päälle sitä siirtämättä, tagien kirjoitus, poisto ja tallennus
valittuihin viitteisiin, kenttä valmiiksi auki avattaessa, sulkeminen Escillä ja
painikkeesta mutta ei ulkopuolelle klikkaamalla sekä kapea näyttö.

`theme.robot` testaa teemat selaimessa: teemat profiilisivun viimeisenä
osiona rivissä ja `light` valittuna aluksi, värien vaihtuminen ja paluu
profiilisivulle, valinnan säilyminen muilla sivuilla ja kirjautumissivulla,
jokaisella teemalla oma tausta, valitun viitteen vaaleampi tausta tummassa
teemassa, luunvalkoiset yläpalkin tekstit purple-, blue- ja green-teemoissa
sekä teemat kapealla näytöllä.

`admin.robot` testaa ylläpitäjän selaimessa (hyväksymisehdot tiedoston
alussa): `users` yläpalkissa `add`- ja `view`-linkkien sijaan, ei tavallisella
käyttäjällä, viitesivut ohjaavat käyttäjälistaan, lista viitemäärineen ja
`admin`-merkintä ilman poistoa, `delete` rivin oikeassa reunassa, poisto
vahvistuksen jälkeen (poistettu ei voi kirjautua, tunnus vapautuu), peruttu
vahvistus, ylläpitäjän profiilisivu ilman tilin poistoa sekä kapea näyttö.
Ylläpitäjä luodaan testitilan reitillä `/create_test_admin`.

`profile.robot` testaa profiilisivun selaimessa (hyväksymisehdot tiedoston
alussa): `profile` `log out` -linkin vasemmalla puolella ja alleviivattuna
profiilisivulla, käyttäjätunnus ylimpänä ja reilu väli sen alla, osioiden
järjestys ja viivat, salasanan vaihto (uusi toimii, vanha ei), väärä nykyinen
salasana, eri salasanat, selaimen pakollisuustarkistus, tilin poisto
vahvistuksen jälkeen (tunnus vapautuu, viitteet ja tagit poistuvat),
peruttu vahvistus ja väärä salasana eivät poista sekä sivu ja yläpalkki
kapealla näytöllä.

### Skriptit

* `./test.sh` ajaa molemmat, `./test.sh unit` vain pytestin ja `./test.sh robot`
  vain Robot-testit. Robot-testejä varten skripti asentaa testiselaimen, luo
  tietokannan `robot_test.db`, käynnistää sovelluksen testitilassa taustalle,
  odottaa että se vastaa, ajaa testit ja pysäyttää sovelluksen aina lopuksi
  (myös virhetilanteessa). Jos portti on jo käytössä, skripti keskeytyy
  selkeään virheilmoitukseen.
* `./run.sh` asentaa riippuvuudet, luo tarvittaessa `.env`:n ja tietokannan ja
  käynnistää sovelluksen debug-tilassa (`DEBUG=true`).
* Skriptit ovat bashia, käyttävät vain `uv`:tä ja `curl`ia ja toimivat macOS:llä
  ja Linuxilla. Ne poistavat `VIRTUAL_ENV`-muuttujan, jotta toisen projektin
  aktiivinen virtuaaliympäristö ei sotke uv:tä.

### pylint ja Git-hook

* `uv run pylint src` tarkistaa koodin tyylin. Asetukset ovat `pyproject.toml`:ssä:
  rivin enimmäispituus 100 merkkiä, ja docstring-vaatimukset sekä pytestin
  fixtureihin liittyvät huomautukset on poistettu käytöstä. Lyhyet toistuvat
  koodilohkot (alle 8 riviä) sallitaan.
* `.githooks/pre-commit` ajaa ennen jokaista committia `./test.sh unit` ja
  pylintin; commit hyväksytään vain, jos molemmat menevät läpi. Robot-testejä ei
  ajeta hookissa, koska ne ovat hitaita ja tarvitsevat vapaan portin. Hook
  otetaan käyttöön kerran työkopiossa: `git config core.hooksPath .githooks`.

### GitHub Actions

`.github/workflows/ci.yaml` ajaa jokaisella pushilla (kaikki haarat) ja mainiin
kohdistuvalla pull requestilla: `./test.sh unit`, selaimen asennus,
`./test.sh robot` ja pylint. Epäonnistuessa Robot-raportti tallennetaan
artefaktiksi.

Yksikkötestien kattavuus (pytest-cov, `coverage.xml`) lähetetään Codecoviin.
Kattavuus on 100 %. Mittauksesta on jätetty pois vain `src/index.py`, testit
ja komentoriviltä ajettavat `if __name__ == "__main__":` -lohkot
(`pyproject.toml`).

`.github/workflows/docker.yaml` käynnistyy, kun CI-ajo main-haarassa on
valmis, ja vain jos se onnistui. Se rakentaa Docker-kuvan ja julkaisee sen
osoitteeseen `ghcr.io/late-1/talj-projekti:latest` (ks. luku 11).

`.github/workflows/release.yaml` käynnistyy, kun pushataan tagi `v*` (esim.
`v1.1.0`). Se ajaa yksikkötestit ja pylintin, julkaisee Docker-kuvan
tunnisteilla `<tagi>` ja `latest` ja luo tagille GitHub Releasen. Releasen
kuvaus on `CHANGELOG.md`:n kohta `## <versio> - <päivämäärä>` seuraavaan
`## `-otsikkoon asti, ja perään lisätään linkit (README, arkkitehtuurikuvaus,
muutosloki, pelisäännöt, Docker-kuva). Jos kohtaa ei ole tai se on tyhjä, työ
epäonnistuu. Uuden version kohta lisätään siis CHANGELOGiin ennen tagia.
Koska kuva julkaistaan myös tunnisteella `latest`, jota klusteri seuraa, tagi
tehdään mainin uusimpaan committiin; vanhemman commitin tagi palauttaisi
klusterille vanhan version.

Epäonnistunut ajo merkitsee commitin punaisella rastilla. GitHub ei voi perua jo
pushattua committia; jos virheellisten muutosten pääsy mainiin halutaan estää
kokonaan, repositorion asetuksista on lisättävä main-haaralle branch protection
-sääntö (*Require status checks to pass* → `test`) ja tehtävä muutokset pull
requestien kautta. Tätä ei voi asettaa koodista.

## 11. Julkaisu (OKD)

Sovellus julkaistaan kurssin OKD-klusterille boilerplaten ohjeen
[DEPLOYMENT.md](https://github.com/ohjelmistotuotanto-hy/miniprojekti-boilerplate/blob/main/DEPLOYMENT.md)
mukaisesti.

### Docker-kuva

`Dockerfile` perustuu kuvaan `python:3.12-slim`, asentaa riippuvuudet uv:llä
ilman kehitysriippuvuuksia (`uv sync --no-dev`), kopioi hakemiston `src/` ja
käynnistää sovelluksen komennolla `python src/index.py` porttiin 5001.
`.dockerignore` pitää virtuaaliympäristön, `.env`:n, tietokannat ja
testiraportit poissa kuvasta.

### Klusterin resurssit

`kustomization.yaml` kokoaa resurssit, asettaa OKD-projektin (`namespace`),
Docker-kuvan osoitteen ja sovelluksen julkisen osoitteen sekä luo
salaisuuden `secret` tiedostosta `secret.env`.

| Tiedosto | Resurssi | Tehtävä |
| --- | --- | --- |
| `manifests/configmap.yaml` | ConfigMap `config` | Ympäristömuuttujat: `DATABASE_URL=sqlite:////app/data/database.db`, `TEST_ENV=false`, `HOST=0.0.0.0` |
| `manifests/imagestream.yaml` | ImageStream `app` | Seuraa kuvaa `ghcr.io/late-1/talj-projekti:latest` ja tarkistaa ajoittain (noin vartin välein), onko siitä uusi versio |
| `manifests/deployment.yaml` | Deployment `dep` | Yksi kontti; käynnistyy uudelleen, kun ImageStreamiin tulee uusi kuva. Ympäristö ConfigMapista ja salaisuudesta, pysyvä levy hakemistoon `/app/data`, muistiraja 256 Mi |
| `manifests/service.yaml` | Service `svc` | Klusterin sisäinen osoite, portti 80 → kontin portti 5001 |
| `manifests/route.yaml` | Route `route` | Julkinen HTTPS-osoite (`kustomization.yaml` asettaa osoitteen); HTTP ohjataan HTTPS:ään |
| `manifests/volumeclaim.yaml` | PersistentVolumeClaim `claim` | 1 Gi:n pysyvä levy SQLite-tietokannalle |
| `manifests/kustomizeconfig.yaml` | – | Kertoo Kustomizelle, mistä ImageStreamin kuvan osoite löytyy |

### Päivittyminen

1. Muutos pushataan main-haaraan, ja CI ajaa testit ja pylintin.
2. Jos CI onnistuu, `docker.yaml` julkaisee uuden kuvan.
3. ImageStream huomaa uuden kuvan, ja Deployment käynnistää sovelluksen
   uudelleen. Heti päivittäminen: `oc import-image app:latest`.

Muutokset tiedostoihin `kustomization.yaml`, `manifests/` ja `secret.env`
eivät päivity pushaamalla, vaan ne viedään klusterille komennolla
`oc apply -k .`. Kuvan on oltava GitHubissa julkinen, jotta klusteri voi
hakea sen.

### Tietokanta klusterilla

Tietokanta on pysyvällä levyllä ja säilyy päivitysten ja uudelleenkäynnistysten
yli, mutta tauluja ei luoda eikä päivitetä automaattisesti. Aina kun
`src/schema.sql` on muuttunut ja uusi versio on käynnissä
(`oc rollout status deploy/dep`), taulut päivitetään datan säilyttäen
(luku 5, `migrate_tables`):

```sh
oc exec deploy/dep -- python src/db_helper.py --if-missing
```

Sama komento luo taulut ensimmäisen julkaisun jälkeen. Ilman valitsinta
`--if-missing` komento pudottaa taulut ja luo ne uudelleen, jolloin **kaikki
klusterin data häviää**.

### Ylläpitäjä klusterilla

Ylläpitäjä `admin` luodaan, tai sen salasana vaihdetaan, sovelluksen
kontissa, kun uusi versio on käynnissä:

```sh
oc rollout status deploy/dep
oc exec -it deploy/dep -- python src/admin.py admin
```

* `-it` antaa komennolle päätteen, jotta salasana voidaan kysyä näyttämättä
  sitä (`getpass`).
* Komento käyttää kontin tietokantaa (`DATABASE_URL` ConfigMapista), joten
  ylläpitäjä on pysyvällä levyllä ja säilyy päivitysten yli. Komento päivittää
  ensin taulut datan säilyttäen kuten `db_helper.py --if-missing`.
* Ylläpitäjä kannattaa luoda heti julkaisun jälkeen: jos joku on ehtinyt
  rekisteröidä tunnuksen `admin` tavallisena käyttäjänä, komento ei muuta sitä
  ylläpitäjäksi vaan antaa virheen. Silloin valitaan toinen tunnus.
* Jos tietokanta luodaan uudelleen (ilman `--if-missing`), ylläpitäjä häviää
  muun datan mukana, ja komento ajetaan uudelleen.
* Testitilan reitti `/create_test_admin` ei ole klusterilla käytössä, koska
  `TEST_ENV=false`.

## 12. Päätökset

Keskeiset valinnat koottuna; yksityiskohdat ovat viitatuissa luvuissa.

**Käyttäjät**

* Rekisteröinti on omalla sivullaan eikä kirjautumissivun sisällä, ja
  onnistunut rekisteröinti kirjaa suoraan sisään.
* Kirjautumisen jälkeen avautuu viitelistaus.
* Uloskirjautuminen on tavallinen linkki ilman CSRF-suojausta
  (yksinkertaisuus, ks. luku 7).
* Salasanan vaihto ja tilin poisto ovat profiilisivulla, ja molemmat vaativat
  nykyisen salasanan, jotta avoimeksi jäänyt istunto ei riitä niihin. Tilin
  poisto vaatii lisäksi vahvistuksen, koska sitä ei voi perua.
* Ylläpitäjä on oma roolinsa (`users.is_admin`) ilman viitteitä, jotta
  käyttäjien hallinta ja omat viitteet eivät sekoitu. Ylläpitäjä luodaan
  komentoriviltä eikä rekisteröitymällä, ja salasana kysytään komennossa,
  jotta se ei päädy koodiin, asetuksiin tai komentohistoriaan. Ylläpitäjiä ei
  poisteta sovelluksessa, joten sovelluksesta ei voi kadota viimeinen
  ylläpitäjä.
* Teeman valinta on profiilisivulla yläpalkin valikon sijaan, jotta yläpalkissa
  on vain sivut ja uloskirjautuminen.

**Viitteet**

* Samanlaisen viitteen voi lisätä tai tallentaa, mutta vasta vahvistuksen
  jälkeen. Viite on sama, kun tyyppi ja kaikki kentät ovat samat avaimesta
  riippumatta; tarkistus tehdään palvelimella, jotta se koskee kaikkia
  tallennuksia.
* Täyttö DOI:lla hakee tiedot doi.org:sta CSL JSON -muodossa, koska se toimii
  kaikkien DOI-rekisterien kanssa ilman avaimia; ACM-linkistä riittää poimia
  DOI. Täyttö vain esitäyttää lomakkeen, jotta käyttäjä voi tarkistaa tiedot.
  Haku tehdään palvelimella lomakkeen lähetyksenä, joten se toimii ilman
  JavaScriptiä ja testit voivat käyttää tiedostoja verkon sijaan.

* Tuettuja ovat kaikki BibTeXin 14 vakiotyyppiä; lomakkeen kentät vaihtuvat
  valitun tyypin mukaan. Yleisimmät (`article`, `book`, `inproceedings`) ovat
  näkyvissä, muut `more`-valikossa, jotta valinta pysyy selkeänä. Tyypit ja
  kentät on määritelty yhdessä paikassa (`reference_types.py`), joten uuden
  tyypin lisääminen on pieni muutos.
* Pakolliset kentät noudattavat BibTeXia, joten kirjoittaja, otsikko ja vuosi
  eivät ole kaikille pakollisia. Tietokannassa mikään kenttä ei ole pakollinen.
  Rakenteen muutokset tehdään `migrate_tables()`-päivityksellä, jotta
  olemassa oleva data säilyy.
* Viiteavain on automaattinen mutta muokattavissa: tyhjäksi jätettynä se
  generoidaan muodossa ensimmäisen kirjoittajan sukunimi + vuosi
  (`martin2008`), ja törmäyksessä perään lisätään kirjain (`martin2008a`,
  `martin2008b`, …). Ilman kirjoittajaa käytetään toimittajaa tai otsikon
  ensimmäistä sanaa ja ilman vuotta pelkkää nimeä. Avain on uniikki
  käyttäjäkohtaisesti.
* Kirjoittajat ovat vapaata tekstiä BibTeX-muodossa (`and`-sanalla eroteltuna)
  eivätkä omia tietueitaan; muotoa ei pakoteta.
* Vuosi on nelinumeroinen ja tallennetaan tekstinä, kuten muutkin kentät.
* Jokainen BibTeX-kenttä on oma sarakkeensa taulussa `bib_references` (ei
  avain–arvo-taulua), mikä pitää kyselyt yksinkertaisina.
* Lisäyksen jälkeen palataan tyhjään lisäyslomakkeeseen sama tyyppi valittuna,
  mikä helpottaa usean viitteen lisäämistä peräkkäin.
* BibTeX-muotoilu escapoi vain merkit `&`, `%` ja `#`; muu sisältö jätetään
  ennalleen, jotta käyttäjä voi kirjoittaa itse LaTeX-merkintää.

**Listaus ja haku**

* Listauksen laatikossa näytetään vain olennaisin (otsikko, kirjoittajat,
  vuosi, julkaisupaikka, tyyppi ja avain).
* Listauksessa ei ole sivutusta; kaikki käyttäjän viitteet näytetään kerralla.
* Haku on osoitteessa (GET-lomake), joten sen voi tallentaa kirjanmerkiksi ja
  bibtex-sivulta palataan samaan hakutulokseen.
* Hakusanat yhdistetään JA-ehdolla, sanan osa riittää, kirjainkoolla ei ole
  väliä, eikä aksentteja poisteta.
* Haku tehdään yhdellä SQL-kyselyllä tietokannassa eikä Pythonissa, joten
  kaikkia viitteitä ei tarvitse hakea muistiin.
* Advanced-haku on samassa lomakkeessa kuin perushaku ja toimii ilman
  JavaScriptiä (`<details>`), joten koko haku on osoitteessa.
* Advanced-haussa julkaisupaikan kentät (journal, booktitle, school,
  institution, organization, howpublished ja publisher) on yhdistetty yhdeksi
  "published in" -kentäksi; harvinaisemmille kentille (volume, pages, doi, …)
  ei ole omaa hakukenttää, mutta perushaku kattaa ne.

* Useamman viitteen poisto tehdään listalta valintaruuduilla ja yhdellä
  `delete`-painikkeella, joka on hakupainikkeiden alla. `select all` valitsee
  kerralla kaikki listalla näkyvät viitteet, eli hakua voi käyttää poistettavien
  rajaamiseen. Poisto vaatii varmistuksen, ja se kohdistuu vain käyttäjän
  omiin viitteisiin.

* Valituista viitteistä voi ladata .bib-tiedoston (`create .bib`), jonka voi
  liittää LaTeX-dokumenttiin sellaisenaan. Tiedosto luodaan palvelimella samalla
  BibTeX-muotoilulla kuin bibtex-sivulla, eikä sitä tallenneta.

* Valittuihin viitteisiin voi lisätä tageja kerralla (`add tags`). Tagit
  lisätään vain, jos ne käyvät kaikille valituille viitteille, jotta osa
  viitteistä ei jää ilman tageja virheen vuoksi.

**Bibtex-sivu**

* Muokkaus ja poisto tehdään bibtex-sivulta; poisto vaatii varmistuksen,
  koska sitä ei voi perua.
* Painikkeet ovat laatikoiden yläpuolella palstan sisällä eivätkä niiden
  sivuilla, joten sivu mahtuu kapeallekin näytölle samassa järjestyksessä.
* Ylimpänä on kenttäluettelo, koska se on luettavin. BibTeX, viite
  lähdeluettelon muodossa ja muistiinpanot avataan tarvittaessa omista
  painikkeistaan, ja niistä on auki enintään yksi, jotta sivu pysyy lyhyenä.
  `copy bibtex` toimii avaamatta BibTeXiä.
* `cite` näyttää viitteen kerralla viidellä yleisimmällä tyylillä (APA,
  Chicago, Harvard, IEEE ja MLA) tyylin valinnan sijaan, jotta käyttäjä näkee
  ja voi kopioida tarvitsemansa tyylin yhdellä painalluksella. IEEE on
  tietojenkäsittelytieteen ja tekniikan yleisin tyyli, Harvard on yleinen
  suomalaisissa korkeakouluissa, ja MLA ja Chicago ovat humanististen ja
  yhteiskuntatieteellisten alojen perustyylit. Chicagosta on valittu notes and
  bibliography -lähdeluettelomuoto, koska author-date-muoto on lähes sama kuin
  Harvard. Painikkeen nimi on `cite`, koska sitä ei ole sidottu yhteen tyyliin.
* Muistiinpanot ovat käyttäjän omia eivätkä BibTeX-kenttä, joten ne eivät
  päädy BibTeXiin eivätkä vaikuta hakuun tai saman viitteen tunnistukseen.

**Ympäristö**

* DOI-haku on sovelluksen ainoa yhteys ulkopuoliseen palveluun (doi.org), ja
  se tehdään palvelimelta `requests`-kirjastolla myös klusterilla. Jos haku
  epäonnistuu, käyttäjä saa ilmoituksen, eikä muu sovellus riipu siitä.
* Flaskin debug-tila on oletuksena pois ja otetaan käyttöön erikseen
  muuttujalla `DEBUG=true` (`run.sh` tekee sen paikallisesti). Debug-tila ei saa
  olla päällä julkisessa osoitteessa, koska se näyttää virhetilanteessa
  tracebackin ja lähdekoodia. Debug-tilaa ei sidota `TEST_ENV`-muuttujaan,
  koska `TEST_ENV=true` avaa myös reitin `/reset_db`.
