# Plateforme Big Data : Analyse des Tendances Médiatiques

Ce projet met en œuvre une **Architecture Big Data distribuée** complète, permettant de collecter, stocker, transformer et analyser automatiquement des articles de presse (Hespress, Al Jazeera) afin d'identifier les tendances de l'actualité. 

Ce projet a été réalisé en respectant rigoureusement les principes de l'**Architecture Médaillon** (Bronze, Silver, Gold).

---

## Architecture du Projet

L'ensemble de l'infrastructure est conteneurisé via Docker pour garantir la portabilité (facile à partager et à exécuter sur n'importe quel ordinateur).

### 1. Ingestion (Web Scraping)
- Scripts Python (`BeautifulSoup`) pour extraire les données en temps réel des sites d'actualité.
- Exécution par lots (Batch Ingestion).

### 2. Stockage Distribué (Data Lake - Hadoop HDFS)
Les données transitent par 3 couches (Architecture Médaillon) hébergées sur **Hadoop HDFS** :
- **Bronze Layer :** Données brutes au format JSON (exactement comme elles ont été scrapées).
- **Silver Layer :** Données nettoyées (suppression du HTML) et enrichies (détection automatique de la langue avec `langdetect`).
- **Gold Layer :** Données agrégées prêtes pour l'analyse métier (Articles par jour, par source, mots-clés, etc.).

### 3. Transformation (ETL Python)
- Un pipeline ETL (`pandas`) s'assure du passage entre les couches Bronze ➔ Silver ➔ Gold.

### 4. Data Warehouse (PostgreSQL)
- Les données "Gold" sont chargées massivement dans une base de données relationnelle **PostgreSQL** optimisée pour l'analyse décisionnelle.

### 5. Qualité des Données (Great Expectations)
- Validation automatique des données brutes avec **Great Expectations**.
- Vérification de la **Complétude** (Titre/Date présents), **Validité** (Format des URL), et **Cohérence** (Longueur du contenu).

### 6. Orchestration (Apache Airflow)
- Automatisation complète du processus de bout en bout grâce à un **DAG Airflow**.
- Le pipeline s'exécute automatiquement toutes les heures sans intervention humaine.

### 7. Visualisation (Metabase)
- Tableaux de bord dynamiques connectés en temps réel au Data Warehouse.
- Visualisation des tendances, répartition par sources, et mots-clés fréquents.

---
## Guide 
## Comment lancer le projet sur une nouvelle machine 

### Prérequis
- **Docker** et **Docker Desktop** doivent être installés et en cours d'exécution.
- Python 3.10+ (si vous souhaitez exécuter les scripts manuellement, bien que tout soit géré par Airflow).

### Étape 1 : Démarrer l'infrastructure Docker
Ouvrez un terminal dans le dossier `docker` du projet et exécutez :
```bash
cd docker
docker-compose up -d
```
*Laissez tourner environ 2 minutes pour que tous les services (HDFS, Airflow, Postgres, Metabase) s'initialisent correctement.*

### Étape 2 : Activer le Pipeline (Airflow)
1. Ouvrez votre navigateur sur **http://localhost:8080**
2. Identifiants : `admin` / `admin1234`
3. Activez le pipeline `big_data_news_pipeline` en cliquant sur le bouton **"Toggle"** à gauche pour le rendre bleu.
4. Cliquez sur le bouton **"Play"** (Trigger DAG) à droite pour lancer le scraping et l'ETL immédiatement.
5. Allez dans l'onglet **"Graph"** et attendez que les 4 carrés deviennent **Vert Foncé** (Succès).

### Étape 3 : Visualiser les Résultats (Metabase)
1. Ouvrez votre navigateur sur **http://localhost:3000**
2. Connectez la base de données PostgreSQL si ce n'est pas déjà fait :
   - Hôte : `postgres_dw`
   - Port : `5432`
   - Nom de la base : `data_warehouse`
   - Utilisateur : `admin`
   - Mot de passe : `password123`
3. Créez vos magnifiques tableaux de bord !

---

## Structure du Projet

```text
Projet_Data_Architecture/
│
├── airflow/dags/           # Fichiers d'orchestration (Le DAG du pipeline)
├── datalake/               # Scripts de connexion à Hadoop HDFS et couche Bronze
├── docker/                 # Fichier docker-compose.yml (Hadoop, Airflow, Postgres, Metabase...)
├── etl/                    # Scripts de transformation (Bronze -> Silver -> Gold)
├── ingestion/              # Scripts de Web Scraping (Hespress, Al Jazeera)
├── models/                 # Modélisation des objets métiers (Classe Article)
├── quality/                # Scripts de Data Quality (Great Expectations)
├── utils/                  # Outils de nettoyage et détection de langue
├── warehouse/              # Scripts de chargement SQL vers PostgreSQL
├── requirements.txt        # Dépendances Python du projet
└── README.md              
```


