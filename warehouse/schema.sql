DROP TABLE IF EXISTS articles_par_jour CASCADE;
CREATE TABLE articles_par_jour (
    jour DATE PRIMARY KEY,
    nombre_articles INTEGER
);

DROP TABLE IF EXISTS articles_par_theme CASCADE;
CREATE TABLE articles_par_theme (
    categorie VARCHAR(255) PRIMARY KEY,
    nombre_articles INTEGER
);

DROP TABLE IF EXISTS articles_par_source CASCADE;
CREATE TABLE articles_par_source (
    source VARCHAR(255) PRIMARY KEY,
    nombre_articles INTEGER
);

DROP TABLE IF EXISTS articles_par_pays CASCADE;
CREATE TABLE articles_par_pays (
    pays VARCHAR(255) PRIMARY KEY,
    nombre_articles INTEGER
);

DROP TABLE IF EXISTS mots_cles_frequents CASCADE;
CREATE TABLE mots_cles_frequents (
    mot_cle VARCHAR(255) PRIMARY KEY,
    frequence INTEGER
);
