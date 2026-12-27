# TP — Pipeline CI/CD complet (GitHub Actions, SonarQube et Docker)

## Projet
API Spring Boot 3.2, Java 17, Maven, tests JUnit/MockMvc, couverture JaCoCo et Dockerfile multi-stage. Endpoint GET /hello sur le port 8080.

## 1. Tester sur votre machine
Extraire le ZIP et ouvrir le terminal dans le dossier contenant pom.xml.
```bash
mvn clean verify
mvn spring-boot:run
```
Ouvrir http://localhost:8080/hello (Hello from Spring Boot!). Arrêter avec Ctrl+C.
Le rapport de couverture est dans target/site/jacoco/index.html.
```bash
docker build -t myapp:dev .
docker run --rm -p 8080:8080 myapp:dev
```

## 2. Préparer GitHub et SonarQube
Créer un dépôt GitHub et un projet SonarQube. L'instance Sonar doit être accessible depuis les runners GitHub ; localhost n'est pas accessible depuis un runner hébergé. Pour une instance locale, utiliser un runner self-hosted correctement configuré et adapter runs-on.
Dans Settings > Secrets and variables > Actions, créer les secrets :
- SONAR_TOKEN : token d'analyse.
- SONAR_HOST_URL : URL de l'instance ou https://sonarcloud.io.
- DOCKER_USERNAME : identifiant Docker Hub.
- DOCKER_PASSWORD : token Docker Hub avec permission d'écriture (pas le mot de passe du compte).
Variables (onglet Variables) :
- SONAR_PROJECT_KEY : clé du projet (par défaut my-app).
- SONAR_ORGANIZATION : organisation SonarCloud si nécessaire, sinon vide.
- REGISTRY : hub (par défaut), ou ghcr.
Pour GHCR le workflow utilise GITHUB_TOKEN automatiquement avec packages: write ; aucun secret Docker Hub n'est requis. Pour Docker Hub, créer le repository myapp. Pour SonarCloud, associer le projet à l'organisation. Configurer le Quality Gate dans SonarQube et autoriser les analyses requises par votre édition.

## 3. Déclencher le workflow
```bash
git init
git add .
git commit -m "Initial CI/CD pipeline"
git branch -M main
git remote add origin URL_DU_DEPOT
git push -u origin main
```
Remplacer URL_DU_DEPOT par votre URL GitHub. Dans Actions, consulter le workflow CI/CD Pipeline.

## 4. Jobs et dépendances
1. build : mvn clean verify, rapports tests et couverture même en cas d'échec.
2. sonarqube : recompilation sur le runner séparé, scanner Maven (analyse Java avec classes et dépendances), sonarqube attend le Quality Gate. Le scanner Maven remplace les deux scans redondants du sujet ; sonar-project.properties est fourni pour le scanner CLI alternatif.
3. docker-build : construction après succès des deux jobs, test HTTP du conteneur, export Docker en artefact.
4. push : charge l'image testée, se connecte au registre choisi et pousse les tags SHA et latest uniquement sur main (push ou manuel).
Aucun push sur develop ni sur pull_request. Les PR de forks et Dependabot exécutent le build seulement, car les secrets ne sont pas disponibles.
La publication est une livraison continue au registre, pas un déploiement sur un serveur.

## 5. Vérifier succès et échec
Dans Actions, tester un échec unitaire sur develop en changeant l'assertion du test greeting, puis rétablir le test. Les jobs suivants doivent être bloqués. Pour vérifier l'échec du Quality Gate, appliquer temporairement au projet de TP un critère réellement non satisfait, puis restaurer le critère. Une simple variable inutilisée ne garantit pas l'échec du Quality Gate.
Consulter le rapport SonarQube et les artefacts de tests.
Après un succès sur main, vérifier les tags SHA et latest dans le registre. Exécuter l'image publiée (remplacer OWNER par votre namespace) :
```bash
docker pull OWNER/myapp:latest
docker run --rm -p 8080:8080 OWNER/myapp:latest
```
Pour GHCR, utiliser ghcr.io/owner/nom-du-depot:latest. S'authentifier si le package est privé.
Utiliser un SHA pour un déploiement reproductible.

## 6. Vérifications hors pipeline
Le dossier local contient uniquement des vérifications complémentaires (Java standard et analyse statique YAML).
```bash
mkdir -p local/classes
javac -d local/classes src/main/java/com/example/demo/Greeting.java local/LocalCheck.java
java -cp local/classes LocalCheck
python -m pip install pyyaml
python local/check_workflow.py
```
Les scénarios du script Python sont une simulation des dépendances, pas des exécutions GitHub Actions. Maven, Spring Boot, SonarQube, Docker et les services GitHub ne sont pas exécutés dans l'environnement de création du ZIP. Aucune image n'a été publiée.
