# Migration till GPT Byggaren 1.7.1

Källa: main 9cd07521200d98fc32119a4dcf85358c87b07195, senaste publicerad release v2.2.2. Versionskandidat 2.3.0.

1. Inventering: befintlig modulär EA-arkitektur med tre skills och separat EA Engine.
2. Projektmodell: sex aktiva mål, bevarad canonical core och skills; inaktuella GPT Byggaren-referenser till obefintliga utvecklingsfiler avlägsnade. Gemensamma kontraktsscheman från 1.7.1.
3. Motor: kanoniskt självtest godkänt; CI versionslåst till 1.7.1 med release-SHA256.
4. Distributioner: Claude Plugin och genererad startskill; namnet ea-stodjare utan gpt-prefix.
5. Hygien: historisk utvecklingsplan och projektspecifika regressioner bevaras. Föråldrad custom GPT är fortsatt inaktiv.
6. Verifiering: funktionell host-acceptans kvarstår.

De fem generella kontraktsschemana hämtades från GPT Byggaren v1.7.1; skill-schemat kompletterades lokalt med motorns explicita `resource_policy` och krav på resurslistor, eftersom originalschemat inte godkänner den egenskap som motorn själv använder. Inga domänschema ändrades.

Kanonisk lint: 0 fel och 0 varningar. Leveranskontrakt och distributionsvalidering: godkända. Isolerad importgrind: 95 importer samt EA Engines självtest godkända.

EA:s fullständiga lokala releasegrind med `--full-pytest`: 17/17 godkända steg inklusive E2E, dokumentgenerering, uppackat projekt och 135 pytest-tester. En icke-blockerande deprecation-varning från anyio/pytest. GitHub CI och funktionella tester i faktiska ChatGPT-, Claude- och OpenCode-värdar återstår.
