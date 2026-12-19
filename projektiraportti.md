# Projektin kulku ja opit

*Luonnos ryhmän projektiraportiksi. Teksti perustuu sprinttien 1–3
retrospektiiveihin sekä projektin koodiin ja dokumentaatioon. Erityisesti
oppimista ja turhalta tuntuneita asioita koskevat kohdat kannattaa vielä
varmistaa koko ryhmän kanssa ennen palautusta.*

## Projektin eteneminen ja sprinttien haasteet

Projektissa toteutettiin Flask- ja SQLite-pohjainen verkkosovellus
lähdeviitteiden hallintaan ja BibTeX-vientiin. Työ laajeni kirjautumisesta ja
viitteiden perustoiminnoista muun muassa tarkennettuun hakuun, useisiin
viitetyyppeihin ja lähdeviitetyyleihin, tageihin, muistiinpanoihin, DOI:lla
täyttämiseen sekä käyttäjäprofiiliin ja ylläpitoon. Toteutusta täydennettiin
yksikkö- ja selaintesteillä, jatkuvalla integraatiolla ja julkaisuputkella.

**Sprintti 1:** Toteutus eteni suunnitellusti. Yhteistyö oli tasaista,
Discord toimi viestinnässä ja teknisiä pulmia ratkaistiin yhdessä ilman
merkittäviä viivästyksiä. Keskeinen ongelma liittyi työn määrittelyyn:
käyttäjätarinat olivat osin liian yleisiä ja niiden hyväksymiskriteerit
epätarkkoja. Tämän vuoksi tehtävän laajuudesta ja valmiuden arvioinnista ei
aina ollut yhteistä käsitystä ennen toteutusta. Seuraavaan sprinttiin
sovittiin hyväksymiskriteerien määrittely, tarinoiden yhteinen katselmointi
sekä tehtävien jakaminen pienempiin kokonaisuuksiin.

**Sprintti 2:** Yhteistyö, viestintä ja tekninen tekeminen sujuivat edelleen
hyvin, mutta ensimmäisen sprintin prosessiparannukset toteutuivat vain
osittain. Osa käyttäjätarinoista jäi ilman riittävän tarkkoja
hyväksymiskriteerejä, ja Definition of Done -määrittelyissä oli puutteita.
Myös hyväksymiskriteerien ja Robot Framework -testien yhteys jäi paikoin
epäselväksi. Opimme, ettei parannuksen kirjaaminen backlogiin yksin riitä:
toimenpiteelle tarvitaan vastuu ja sen etenemistä on seurattava sprintin
aikana. Seuraavaksi päätettiin tarkistaa kriteerien kattavuus, täydentää
Definition of Done -käytäntöä ja seurata sovittuja tehtäviä aktiivisesti.

**Sprintti 3:** Edellisen retrospektiivin toimintatavat näkyivät selvänä
parannuksena. Kaikilla käyttäjätarinoilla oli riittävät hyväksymiskriteerit,
niiden yhteydet Robot Framework -testeihin oli dokumentoitu, Definition of
Done täyttyi ja tehtäville oli merkitty tekijät. Toteutus, yksikkö- ja
selaintestaus sekä jatkuva integraatio etenivät hyvin. Uudeksi tekniseksi
kehityskohteeksi nousi testikattavuusraportin rajaus: raporttiin sisältyi
tiedostoja, joita ei ollut tarkoitus mitata. Retrospektiivissä sovittiin
rajauksen korjaamisesta, raporttien tulosteiden tarkistamisesta ja yhteisestä
päätöstarkistuksesta. Nykyisessä konfiguraatiossa käynnistystiedosto ja
testihakemisto on rajattu kattavuusmittauksen ulkopuolelle.

## Mikä onnistui ja mitä parantaisimme

Projektin vahvuuksia olivat yhteistyö, tasainen osallistuminen ja matalan
kynnyksen viestintä. Tiimi pystyi ratkaisemaan teknisiä ongelmia yhdessä, ja
hyväksi koettuja toimintatapoja jatkettiin sprintistä toiseen. Erityisen
onnistunut muutos oli retrospektiivien havaintojen vieminen konkreettisiksi
tehtäviksi: sprintissä 3 hyväksymiskriteerit, testien jäljitettävyys ja
tehtävien vastuuhenkilöt olivat aiempaa järjestelmällisempiä.

Myös laadunvarmistus kehittyi osaksi tavallista työskentelyä. Yksikkötestit
tarkistavat esimerkiksi validointia, viitteiden käsittelyä ja muotoilua;
Robot Framework -testit kattavat käyttäjän selainpolkuja. GitHub Actions ajaa
testit ja Pylintin, ja kattavuusraportti lähetetään Codecov-palveluun.
Projektissa opittiin siten yhdistämään eri testitasot sekä tarkistamaan
muutokset automaattisesti ennen julkaisua.

Seuraavalla kerralla aloittaisimme sprintin yhteisellä
valmiuskriteerien tarkistuksella: jokaisella tarinalla olisi selkeä tavoite,
testattavat hyväksymiskriteerit, sopiva koko ja nimetty vastuuhenkilö.
Kriteerien yhteys automatisoituihin testeihin varmistettaisiin jo
suunnittelussa. Retron parannustoimille sovittaisiin vastuuhenkilö,
tarkistuspiste sprintin aikana ja tuloksen arviointi seuraavassa
retrospektiivissä. Lisäksi teknisten raporttien ja uusien työkalujen
asetukset tarkistettaisiin niiden todellista tulostetta vasten, eikä
pelkästään oletettaisi oletusasetusten olevan sopivat.

## Mitä opimme ja mitä olisi ollut hyödyllistä oppia lisää

Projektin perusteella opimme pilkkomaan sovelluksen toiminnallisuutta
reititykseen, tietokantaan, validointiin ja esitysmuotoiluun sekä
laajentamaan olemassa olevaa tietomallia. Koodi ja dokumentaatio osoittavat
myös kokemusta ulkoisen DOI-palvelun hyödyntämisestä, BibTeX- ja
lähdeluettelomuotoilusta sekä testien ja CI-putken ylläpidosta. Työskentelyn
näkökulmasta tärkein oppi oli, että hyvin määritellyt tehtävät ja näkyvä
vastuu helpottavat sekä toteutusta että valmiuden arviointia.

Jatkoa ajatellen hyödyllistä olisi syventää osaamista
hyväksymiskriteerien laatimisesta ennen toteutusta, testien
ylläpidettävyydestä ja CI-raporttien tulkinnasta. Projektin ominaisuuksien
perusteella lisäoppia voisi saada myös ulkoisten rajapintojen virhetilanteiden
käsittelystä ja tietokantamuutosten turvallisesta julkaisemisesta. Nämä ovat
kehitysehdotuksia projektin sisällön perusteella; retrospektiiveissä ei
kirjattu erikseen, mitä kukin ryhmän jäsen olisi halunnut oppia.

Käytettävissä olevissa retrospektiiveissä ei nimetty mitään tekemistä
turhaksi. Niistä kuitenkin näkyy, että parannuskohteiden kirjaamisesta oli
rajallisesti hyötyä silloin, kun toteutumista ei seurattu. Siksi jatkossa
kannattaa välttää toimenpiteitä, joilla ei ole omistajaa, määräaikaa tai
selkeää tapaa todeta niiden valmistuminen. Raportoinnin ja testauksen
tarkoituksena ei ole lisätä muodollisuuksia, vaan auttaa havaitsemaan
puutteet ajoissa ja osoittamaan, että toteutus vastaa sovittuja vaatimuksia.

## Yhteenveto

Projektin työskentely kehittyi sprinttien aikana: alun epätarkat
käyttäjätarinat ja hyväksymiskriteerit saatiin korjattua, kun parannuksille
annettiin konkreettiset tehtävät ja niiden toteutumista seurattiin. Vahva
yhteistyö ja testauskäytännöt tukivat laajan sovelluksen kehittämistä.
Jatkossa kannattaa säilyttää toimivat viestintä- ja testauskäytännöt,
varmistaa tehtävien valmius ennen sprinttiä sekä tarkistaa myös teknisten
raporttien sisältö ennen hyväksyntää ja julkaisua.

Opimme hyödyntämään CI-putkia ja automaattisia tarkistuksia entistä
syvällisemmin osana päivittäistä kehitystä, sekä saimme arvokasta käytännön
kokemusta sovelluksen viemisestä tuotantomaiseen ympäristöön (OKD).

Vaikka käyttäjätarinoiden tarkentaminen parani sprinttien edetessä, niiden
määrittelyyn ja työmäärän arviointiin olisi kaivannut vielä enemmän rutiinia ja
selkeää rakennetta.

Itselleni uutta oli Scrum ja tiimissä tapahtuva ohjelmistokehitys noin
muutenkin. Kaikki sujui yllättävän hyvin, ottaen huomioon, ettei muillakaan ollut
aikaisempaa kokemusta tälläisestä. Seuraavaa kertaa ajatellen pitäisi varmaan
kiinnittää vielä enemmän huomiota pisteytysperusteisiin ja ohjeisiin. Ise pidin
osaa pisteytysperusteista hieman turhina tai omituisina, esim. 3. sprintin
hyväksymisehtojen kirjaaminen Robot-tiedostoihin backlogin sijaan.

Lauri Tuominen 
Jyrki Sundman 
Tomi Heinonen 
Angel Jiménez Oilimo