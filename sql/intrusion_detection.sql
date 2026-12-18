-- =====================================================================
-- Intrusion Detection : creation + remplissage de la base (MLD valide par la professeure)
-- UN SEUL FICHIER a importer dans phpMyAdmin (onglet Importer) : il cree la base, les 10 tables
-- et toutes les donnees. Il supprime d'abord l'ancienne base : on peut le relancer a volonte.
-- =====================================================================
DROP DATABASE IF EXISTS intrusion_detection;
CREATE DATABASE intrusion_detection CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE intrusion_detection;

CREATE TABLE ZONE_RESEAU (
  id_reseau   INT AUTO_INCREMENT PRIMARY KEY,
  nom_reseau  VARCHAR(80) NOT NULL,
  description VARCHAR(255)
);

CREATE TABLE EQUIPEMENT (
  id_equipement        INT AUTO_INCREMENT PRIMARY KEY,
  nom_equipement       VARCHAR(80) NOT NULL,
  type_equipement      VARCHAR(40),
  adresse_ip           VARCHAR(45) NOT NULL UNIQUE,
  systeme_exploitation VARCHAR(60),
  date_ajout           DATE NOT NULL DEFAULT (CURRENT_DATE),
  etat                 ENUM('actif','inactif') NOT NULL DEFAULT 'actif',
  ZONE_RESEAU_id_reseau INT NOT NULL,
  FOREIGN KEY (ZONE_RESEAU_id_reseau) REFERENCES ZONE_RESEAU(id_reseau)
);

CREATE TABLE TYPE_EVENEMENT (
  id_type     INT AUTO_INCREMENT PRIMARY KEY,
  libelle     VARCHAR(80) NOT NULL UNIQUE,
  categorie   VARCHAR(40),
  description VARCHAR(255)
);

CREATE TABLE EVENEMENT (
  id_evenement   INT AUTO_INCREMENT PRIMARY KEY,
  date_heure     DATETIME NOT NULL,
  description    VARCHAR(255),
  gravite        ENUM('faible','moyenne','elevee','critique') NOT NULL,
  adresse_source VARCHAR(45),
  adresse_cible  VARCHAR(45),
  resultat       VARCHAR(40),
  EQUIPEMENT_id_equipement INT NOT NULL,
  TYPE_EVENEMENT_id_type   INT NOT NULL,
  FOREIGN KEY (EQUIPEMENT_id_equipement) REFERENCES EQUIPEMENT(id_equipement),
  FOREIGN KEY (TYPE_EVENEMENT_id_type)   REFERENCES TYPE_EVENEMENT(id_type),
  INDEX idx_evt_date (date_heure)
);

CREATE TABLE REGLE_DETECTION (
  id_regle            INT AUTO_INCREMENT PRIMARY KEY,
  nom_regle           VARCHAR(80) NOT NULL,
  description         VARCHAR(255),
  condition_detection VARCHAR(255) NOT NULL,   -- ex : type=Echec de connexion;fenetre=10;regroupement=equipement
  seuil               INT NOT NULL CHECK (seuil > 0),
  active              TINYINT(1) NOT NULL DEFAULT 1,
  date_creation       DATE NOT NULL DEFAULT (CURRENT_DATE)
);

CREATE TABLE DETECTE (
  EVENEMENT_id_evenement     INT NOT NULL,
  REGLE_DETECTION_id_regle   INT NOT NULL,
  PRIMARY KEY (EVENEMENT_id_evenement, REGLE_DETECTION_id_regle),
  FOREIGN KEY (EVENEMENT_id_evenement)   REFERENCES EVENEMENT(id_evenement) ON DELETE CASCADE,
  FOREIGN KEY (REGLE_DETECTION_id_regle) REFERENCES REGLE_DETECTION(id_regle)
);

CREATE TABLE ALERTE (
  id_alerte       INT AUTO_INCREMENT PRIMARY KEY,
  date_alerte     DATETIME NOT NULL,
  niveau_priorite ENUM('basse','moyenne','haute') NOT NULL,
  statut          ENUM('ouverte','en_cours','cloturee') NOT NULL DEFAULT 'ouverte',
  commentaire     VARCHAR(255),
  date_cloture    DATETIME NULL,
  EVENEMENT_id_evenement INT NOT NULL UNIQUE,   -- une alerte maximum par evenement
  FOREIGN KEY (EVENEMENT_id_evenement) REFERENCES EVENEMENT(id_evenement),
  CHECK ((statut = 'cloturee') = (date_cloture IS NOT NULL))
);

CREATE TABLE ROLE (
  id_role     INT AUTO_INCREMENT PRIMARY KEY,
  nom_role    VARCHAR(40) NOT NULL UNIQUE,
  description VARCHAR(255)
);

CREATE TABLE UTILISATEUR (
  id_utilisateur INT AUTO_INCREMENT PRIMARY KEY,
  nom            VARCHAR(60) NOT NULL,
  prenom         VARCHAR(60) NOT NULL,
  email          VARCHAR(120) NOT NULL UNIQUE,
  login          VARCHAR(40) NOT NULL UNIQUE,
  mot_de_passe   VARCHAR(255) NOT NULL,          -- empreinte (hash), jamais le mot de passe en clair
  actif          TINYINT(1) NOT NULL DEFAULT 1,
  ROLE_id_role   INT NOT NULL,
  FOREIGN KEY (ROLE_id_role) REFERENCES ROLE(id_role)
);

CREATE TABLE ACTION_DE_TRAITEMENT (
  id_action   INT AUTO_INCREMENT PRIMARY KEY,
  type_action VARCHAR(60) NOT NULL,
  date_action DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  commentaire VARCHAR(255),
  ALERTE_id_alerte           INT NOT NULL,
  UTILISATEUR_id_utilisateur INT NOT NULL,
  FOREIGN KEY (ALERTE_id_alerte)           REFERENCES ALERTE(id_alerte),
  FOREIGN KEY (UTILISATEUR_id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur)
);

-- =====================================================================
-- PARTIE 2 : donnees de reference (ce qui doit exister avant les evenements)
-- =====================================================================
INSERT INTO ROLE (nom_role, description) VALUES
 ('administrateur', 'Acces complet, gere equipements, regles et utilisateurs'),
 ('analyste',       'Saisit des evenements et traite les alertes'),
 ('lecteur',        'Consultation seule');

INSERT INTO ZONE_RESEAU (nom_reseau, description) VALUES
 ('DMZ',     'Serveurs exposes a Internet'),
 ('Interne', 'Serveurs de donnees et infrastructure'),
 ('Bureaux', 'Postes des employes'),
 ('Bordure', 'Routeurs et pare-feu vers l''exterieur');

INSERT INTO EQUIPEMENT (nom_equipement, type_equipement, adresse_ip, systeme_exploitation, etat, ZONE_RESEAU_id_reseau) VALUES
 ('Serveur-Web',      'serveur',    '192.168.1.10', 'Ubuntu 22.04', 'actif',   1),
 ('Serveur-Mail',     'serveur',    '192.168.1.11', 'Debian 12',    'actif',   1),
 ('Routeur-Edge',     'routeur',    '192.168.0.1',  'Cisco IOS',    'actif',   4),
 ('Pare-feu',         'pare-feu',   '192.168.0.2',  'pfSense',      'actif',   4),
 ('DB-Principal',     'serveur',    '192.168.2.20', 'Debian 12',    'actif',   2),
 ('Serveur-Fichiers', 'serveur',    '192.168.2.21', 'Windows Server 2022', 'actif', 2),
 ('Switch-Core',      'switch',     '192.168.2.1',  'Cisco IOS',    'actif',   2),
 ('Poste-RH-04',      'poste',      '192.168.3.44', 'Windows 11',   'actif',   3),
 ('Poste-Compta-02',  'poste',      '192.168.3.52', 'Windows 11',   'actif',   3),
 ('Imprimante-RDC',   'imprimante', '192.168.3.90', 'Firmware 4.2', 'inactif', 3);

INSERT INTO TYPE_EVENEMENT (libelle, categorie, description) VALUES
 ('Echec de connexion',            'authentification', 'Tentative de connexion refusee'),
 ('Connexion reussie',             'authentification', 'Connexion acceptee'),
 ('Scan de ports',                 'reconnaissance',   'Sondage de ports ouverts'),
 ('Acces non autorise',            'acces',            'Acces refuse a une ressource protegee'),
 ('Malware detecte',               'malveillance',     'Fichier ou processus malveillant'),
 ('Deni de service',               'disponibilite',    'Trafic excessif visant a saturer un service'),
 ('Modification de configuration', 'integrite',        'Changement de configuration d''un equipement'),
 ('Transfert volumineux',          'exfiltration',     'Volume de donnees sortant anormal');

INSERT INTO REGLE_DETECTION (nom_regle, description, condition_detection, seuil, active) VALUES
 ('Brute force',        '5 echecs de connexion en 10 minutes sur un meme equipement', 'type=Echec de connexion;fenetre=10', 5, 1),
 ('Scan de ports',      '4 scans en 5 minutes sur un meme equipement',               'type=Scan de ports;fenetre=5',      4, 1),
 ('Acces non autorise', '3 acces refuses en 30 minutes sur un meme equipement',      'type=Acces non autorise;fenetre=30', 3, 1),
 ('Deni de service',    '20 evenements de saturation en 1 minute (desactivee)',      'type=Deni de service;fenetre=1',    20, 0);

-- Zones supplementaires (ids 5 a 8)
INSERT INTO ZONE_RESEAU (nom_reseau, description) VALUES
 ('WiFi-Invites', 'Reseau sans fil pour les visiteurs, isole du reste'),
 ('Laboratoire',  'Salles de TP et postes des etudiants'),
 ('Datacenter',   'Salle serveurs : stockage et virtualisation'),
 ('Gestion',      'Administration et supervision de l''infrastructure');

-- Equipements supplementaires (ids 11 a 32)
INSERT INTO EQUIPEMENT (nom_equipement, type_equipement, adresse_ip, systeme_exploitation, etat, ZONE_RESEAU_id_reseau) VALUES
 ('Serveur-DNS', 'serveur', '192.168.1.12', 'Debian 12', 'actif', 1),
 ('Serveur-Proxy', 'serveur', '192.168.1.13', 'Ubuntu 22.04', 'actif', 1),
 ('Serveur-VPN', 'serveur', '192.168.1.14', 'Ubuntu 22.04', 'actif', 1),
 ('Serveur-Applications', 'serveur', '192.168.2.22', 'Ubuntu 22.04', 'actif', 2),
 ('Serveur-Sauvegarde', 'serveur', '192.168.2.23', 'Debian 12', 'actif', 2),
 ('Serveur-Annuaire', 'serveur', '192.168.2.24', 'Windows Server 2022', 'actif', 2),
 ('Switch-Etage1', 'switch', '192.168.2.2', 'Cisco IOS', 'actif', 2),
 ('Switch-Etage2', 'switch', '192.168.2.3', 'Cisco IOS', 'actif', 2),
 ('Poste-Direction-01', 'poste', '192.168.3.10', 'Windows 11', 'actif', 3),
 ('Poste-Compta-01', 'poste', '192.168.3.51', 'Windows 11', 'actif', 3),
 ('Poste-RH-01', 'poste', '192.168.3.41', 'Windows 11', 'actif', 3),
 ('Poste-Accueil-01', 'poste', '192.168.3.60', 'Windows 10', 'actif', 3),
 ('Imprimante-Etage1', 'imprimante', '192.168.3.91', 'Firmware 4.2', 'actif', 3),
 ('Imprimante-Etage2', 'imprimante', '192.168.3.92', 'Firmware 4.1', 'inactif', 3),
 ('Point-Acces-Visiteurs', 'point dacces', '192.168.5.2', 'Firmware 8.3', 'actif', 5),
 ('Portail-Captif', 'serveur', '192.168.5.3', 'Debian 12', 'actif', 5),
 ('Poste-Labo-01', 'poste', '192.168.6.11', 'Ubuntu 22.04', 'actif', 6),
 ('Poste-Labo-02', 'poste', '192.168.6.12', 'Ubuntu 22.04', 'actif', 6),
 ('Poste-Labo-03', 'poste', '192.168.6.13', 'Windows 11', 'inactif', 6),
 ('Serveur-Virtualisation', 'serveur', '192.168.7.5', 'Proxmox 8', 'actif', 7),
 ('Baie-Stockage-NAS', 'stockage', '192.168.7.6', 'Firmware 7.2', 'actif', 7),
 ('Poste-Supervision', 'poste', '192.168.8.5', 'Debian 12', 'actif', 8);

-- Types d'evenements supplementaires (ids 9 a 15)
INSERT INTO TYPE_EVENEMENT (libelle, categorie, description) VALUES
 ('Elevation de privilege',  'acces',           'Un compte obtient des droits qu''il ne devrait pas avoir'),
 ('Injection SQL',           'application',     'Requete suspecte visant la base de donnees d''un site'),
 ('Phishing detecte',        'malveillance',    'Message ou lien frauduleux signale'),
 ('Ransomware',              'malveillance',    'Chiffrement massif de fichiers'),
 ('Port inhabituel',         'reconnaissance',  'Connexion sur un port rarement utilise'),
 ('Deconnexion anormale',    'disponibilite',   'Equipement ou service coupe sans raison'),
 ('Mise a jour echouee',     'integrite',       'Echec d''une mise a jour de securite');

-- Regles supplementaires (ids 5 a 9) : elles s'appliquent aux NOUVEAUX evenements ajoutes depuis le site
INSERT INTO REGLE_DETECTION (nom_regle, description, condition_detection, seuil, active) VALUES
 ('Injection SQL',         '3 injections SQL en 10 minutes sur un meme equipement',  'type=Injection SQL;fenetre=10',          3, 1),
 ('Elevation de privilege','2 elevations de privilege en 15 minutes',                'type=Elevation de privilege;fenetre=15', 2, 1),
 ('Malware repete',        '2 detections de malware en 60 minutes',                  'type=Malware detecte;fenetre=60',        2, 1),
 ('Exfiltration',          '3 transferts volumineux en 60 minutes',                  'type=Transfert volumineux;fenetre=60',   3, 1),
 ('Phishing',              '3 messages frauduleux en 30 minutes (desactivee)',       'type=Phishing detecte;fenetre=30',       3, 0);

-- =====================================================================
-- PARTIE 3 : evenements, alertes, comptes et actions DEJA presents (aucun script a lancer)
-- =====================================================================
-- Evenements, alertes et actions DEJA PRESENTS dans la base (aucun script a lancer).

-- Evenements, alertes et actions DEJA PRESENTS (version de test : simulation realiste)

INSERT INTO EVENEMENT (id_evenement, date_heure, description, gravite, adresse_source, adresse_cible, resultat, EQUIPEMENT_id_equipement, TYPE_EVENEMENT_id_type) VALUES
 (1, '2026-11-20 03:23:44', 'Connexion sur un port rare', 'faible', '10.0.0.23', '192.168.2.1', 'detecte', 7, 13),
 (2, '2026-11-20 04:04:22', 'Echec dauthentification', 'faible', '203.0.113.7', '192.168.7.5', 'echec', 30, 1),
 (3, '2026-11-20 16:10:14', 'Connexion reussie', 'faible', '192.168.8.5', '192.168.8.5', 'succes', 32, 2),
 (4, '2026-11-20 16:24:40', 'Connexion reussie', 'faible', '192.168.5.3', '192.168.5.3', 'succes', 26, 2),
 (5, '2026-11-20 16:41:08', 'Sondage de ports detecte', 'moyenne', '192.168.3.40', '192.168.7.6', 'detecte', 31, 3),
 (6, '2026-11-20 20:11:32', 'Volume sortant anormal', 'moyenne', '10.0.0.23', '192.168.1.12', 'alerte', 11, 8),
 (7, '2026-11-20 20:26:03', 'Connexion reussie', 'faible', '192.168.6.11', '192.168.6.11', 'succes', 27, 2),
 (8, '2026-11-21 08:46:11', 'Echec dauthentification', 'faible', '91.240.118.5', '192.168.3.60', 'echec', 22, 1),
 (9, '2026-11-21 11:25:04', 'Mise a jour de securite echouee', 'faible', '192.168.1.11', '192.168.1.11', 'echec', 2, 15),
 (10, '2026-11-21 14:39:32', 'Configuration modifiee', 'faible', '192.168.5.2', '192.168.5.2', 'succes', 25, 7),
 (11, '2026-11-21 18:29:22', 'Service coupe sans raison', 'faible', '192.168.2.20', '192.168.2.20', 'echec', 5, 14),
 (12, '2026-11-21 21:05:14', 'Mise a jour de securite echouee', 'faible', '192.168.3.41', '192.168.3.41', 'echec', 21, 15),
 (13, '2026-11-21 21:16:09', 'Mise a jour de securite echouee', 'faible', '192.168.3.10', '192.168.3.10', 'echec', 19, 15),
 (14, '2026-11-21 23:44:37', 'Connexion sur un port rare', 'faible', '192.168.3.52', '192.168.3.41', 'detecte', 21, 13),
 (15, '2026-11-22 03:07:06', 'Echec dauthentification', 'faible', '203.0.113.7', '192.168.3.10', 'echec', 19, 1),
 (16, '2026-11-22 08:28:32', 'Connexion reussie', 'faible', '192.168.3.51', '192.168.3.51', 'succes', 20, 2),
 (17, '2026-11-22 12:18:33', 'Echec dauthentification', 'faible', '192.168.3.61', '192.168.1.10', 'echec', 1, 1),
 (18, '2026-11-22 19:23:42', 'Echec dauthentification', 'faible', '91.240.118.5', '192.168.1.12', 'echec', 11, 1),
 (19, '2026-11-22 22:58:39', 'Echec dauthentification', 'faible', '192.168.3.86', '192.168.1.11', 'echec', 2, 1),
 (20, '2026-11-23 02:40:02', 'Sondage de ports detecte', 'moyenne', '192.168.3.72', '192.168.7.5', 'detecte', 30, 3),
 (21, '2026-11-23 03:31:44', 'Configuration modifiee', 'faible', '192.168.1.10', '192.168.1.10', 'succes', 1, 7),
 (22, '2026-11-23 09:01:33', 'Echec dauthentification', 'faible', '45.155.205.9', '192.168.2.22', 'echec', 14, 1),
 (23, '2026-11-23 10:41:09', 'Connexion reussie', 'faible', '192.168.1.12', '192.168.1.12', 'succes', 11, 2),
 (24, '2026-11-23 13:22:36', 'Connexion reussie', 'faible', '192.168.2.20', '192.168.2.20', 'succes', 5, 2),
 (25, '2026-11-23 13:46:55', 'Connexion reussie', 'faible', '192.168.3.10', '192.168.3.10', 'succes', 19, 2),
 (26, '2026-11-23 18:33:53', 'Connexion reussie', 'faible', '192.168.1.12', '192.168.1.12', 'succes', 11, 2),
 (27, '2026-11-23 20:44:28', 'Service coupe sans raison', 'faible', '192.168.2.22', '192.168.2.22', 'echec', 14, 14),
 (28, '2026-11-24 07:50:21', 'Connexion reussie', 'faible', '192.168.1.11', '192.168.1.11', 'succes', 2, 2),
 (29, '2026-11-24 09:10:00', 'Echec dauthentification', 'moyenne', '91.240.118.5', '192.168.1.14', 'echec', 13, 1),
 (30, '2026-11-24 09:10:40', 'Echec dauthentification', 'moyenne', '198.51.100.14', '192.168.1.14', 'echec', 13, 1),
 (31, '2026-11-24 09:11:20', 'Echec dauthentification', 'moyenne', '91.240.118.5', '192.168.1.14', 'echec', 13, 1),
 (32, '2026-11-24 09:12:00', 'Echec dauthentification', 'moyenne', '192.168.3.83', '192.168.1.14', 'echec', 13, 1),
 (33, '2026-11-24 09:12:40', 'Echec dauthentification', 'moyenne', '192.168.3.51', '192.168.1.14', 'echec', 13, 1),
 (34, '2026-11-24 09:38:38', 'Connexion reussie', 'faible', '192.168.3.41', '192.168.3.41', 'succes', 21, 2),
 (35, '2026-11-24 12:42:25', 'Acces refuse a une ressource protegee', 'moyenne', '185.220.101.4', '192.168.1.11', 'bloque', 2, 4),
 (36, '2026-11-24 17:18:16', 'Echec dauthentification', 'faible', '203.0.113.7', '192.168.3.41', 'echec', 21, 1),
 (37, '2026-11-25 02:29:41', 'Service coupe sans raison', 'faible', '192.168.2.20', '192.168.2.20', 'echec', 5, 14),
 (38, '2026-11-25 09:39:01', 'Echec dauthentification', 'faible', '198.51.100.14', '192.168.3.51', 'echec', 20, 1),
 (39, '2026-11-25 10:08:29', 'Connexion sur un port rare', 'faible', '10.0.0.23', '192.168.3.52', 'detecte', 9, 13),
 (40, '2026-11-25 15:57:13', 'Acces refuse a une ressource protegee', 'moyenne', '185.220.101.4', '192.168.2.23', 'bloque', 15, 4),
 (41, '2026-11-25 16:31:10', 'Connexion reussie', 'faible', '192.168.3.44', '192.168.3.44', 'succes', 8, 2),
 (42, '2026-11-26 06:55:31', 'Configuration modifiee', 'faible', '192.168.2.20', '192.168.2.20', 'succes', 5, 7),
 (43, '2026-11-26 10:48:10', 'Mise a jour de securite echouee', 'faible', '192.168.1.14', '192.168.1.14', 'echec', 13, 15),
 (44, '2026-11-26 11:26:20', 'Sondage de ports detecte', 'moyenne', '45.155.205.9', '192.168.1.11', 'detecte', 2, 3),
 (45, '2026-11-26 11:31:56', 'Connexion reussie', 'faible', '192.168.1.10', '192.168.1.10', 'succes', 1, 2),
 (46, '2026-11-26 18:25:07', 'Acces refuse a une ressource protegee', 'moyenne', '10.0.0.23', '192.168.1.12', 'bloque', 11, 4),
 (47, '2026-11-26 19:37:58', 'Configuration modifiee', 'faible', '192.168.2.1', '192.168.2.1', 'succes', 7, 7),
 (48, '2026-11-26 23:40:00', 'Sondage de ports detecte', 'moyenne', '91.240.118.5', '192.168.0.2', 'detecte', 4, 3),
 (49, '2026-11-26 23:40:50', 'Sondage de ports detecte', 'moyenne', '203.0.113.7', '192.168.0.2', 'detecte', 4, 3),
 (50, '2026-11-26 23:41:40', 'Sondage de ports detecte', 'moyenne', '91.240.118.5', '192.168.0.2', 'detecte', 4, 3),
 (51, '2026-11-26 23:42:30', 'Sondage de ports detecte', 'moyenne', '185.220.101.4', '192.168.0.2', 'detecte', 4, 3),
 (52, '2026-11-26 23:51:49', 'Connexion reussie', 'faible', '192.168.1.14', '192.168.1.14', 'succes', 13, 2),
 (53, '2026-11-27 01:10:07', 'Connexion reussie', 'faible', '192.168.2.21', '192.168.2.21', 'succes', 6, 2),
 (54, '2026-11-27 02:27:14', 'Echec dauthentification', 'faible', '198.51.100.14', '192.168.1.11', 'echec', 2, 1),
 (55, '2026-11-27 02:44:40', 'Connexion sur un port rare', 'faible', '198.51.100.14', '192.168.3.52', 'detecte', 9, 13),
 (56, '2026-11-27 05:04:49', 'Connexion reussie', 'faible', '192.168.7.6', '192.168.7.6', 'succes', 31, 2),
 (57, '2026-11-27 06:03:18', 'Connexion sur un port rare', 'faible', '192.168.3.49', '192.168.3.44', 'detecte', 8, 13),
 (58, '2026-11-27 09:02:11', 'Connexion reussie', 'faible', '192.168.3.52', '192.168.3.52', 'succes', 9, 2),
 (59, '2026-11-27 10:08:20', 'Configuration modifiee', 'faible', '192.168.1.11', '192.168.1.11', 'succes', 2, 7),
 (60, '2026-11-27 13:27:14', 'Acces refuse a une ressource protegee', 'moyenne', '198.51.100.14', '192.168.1.12', 'bloque', 11, 4),
 (61, '2026-11-27 20:26:19', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (62, '2026-11-28 04:12:09', 'Message frauduleux signale', 'moyenne', '192.168.3.79', '192.168.3.52', 'signale', 9, 11),
 (63, '2026-11-28 10:15:30', 'Message frauduleux signale', 'moyenne', '192.168.3.44', '192.168.3.51', 'signale', 20, 11),
 (64, '2026-11-28 14:20:00', 'Acces refuse a une ressource protegee', 'moyenne', '91.240.118.5', '192.168.2.20', 'bloque', 5, 4),
 (65, '2026-11-28 14:23:20', 'Acces refuse a une ressource protegee', 'moyenne', '91.240.118.5', '192.168.2.20', 'bloque', 5, 4),
 (66, '2026-11-28 14:24:36', 'Sondage de ports detecte', 'moyenne', '45.155.205.9', '192.168.2.3', 'detecte', 18, 3),
 (67, '2026-11-28 14:26:40', 'Acces refuse a une ressource protegee', 'moyenne', '198.51.100.14', '192.168.2.20', 'bloque', 5, 4),
 (68, '2026-11-28 16:33:58', 'Mise a jour de securite echouee', 'faible', '192.168.2.24', '192.168.2.24', 'echec', 16, 15),
 (69, '2026-11-28 17:24:35', 'Connexion reussie', 'faible', '192.168.1.11', '192.168.1.11', 'succes', 2, 2),
 (70, '2026-11-28 21:17:02', 'Connexion reussie', 'faible', '192.168.1.12', '192.168.1.12', 'succes', 11, 2),
 (71, '2026-11-29 23:15:48', 'Connexion reussie', 'faible', '192.168.2.22', '192.168.2.22', 'succes', 14, 2),
 (72, '2026-11-30 02:34:47', 'Echec dauthentification', 'faible', '203.0.113.7', '192.168.3.51', 'echec', 20, 1),
 (73, '2026-11-30 03:15:00', 'Requete SQL suspecte', 'elevee', '192.168.3.89', '192.168.2.22', 'bloque', 14, 10),
 (74, '2026-11-30 03:16:30', 'Requete SQL suspecte', 'elevee', '192.168.3.89', '192.168.2.22', 'bloque', 14, 10),
 (75, '2026-11-30 03:18:00', 'Requete SQL suspecte', 'elevee', '198.51.100.14', '192.168.2.22', 'bloque', 14, 10),
 (76, '2026-12-01 12:56:06', 'Connexion reussie', 'faible', '192.168.6.11', '192.168.6.11', 'succes', 27, 2),
 (77, '2026-12-01 15:25:19', 'Configuration modifiee', 'faible', '192.168.1.10', '192.168.1.10', 'succes', 1, 7),
 (78, '2026-12-02 00:04:42', 'Connexion sur un port rare', 'faible', '192.168.3.84', '192.168.7.6', 'detecte', 31, 13),
 (79, '2026-12-02 02:08:05', 'Connexion sur un port rare', 'faible', '203.0.113.7', '192.168.1.13', 'detecte', 12, 13),
 (80, '2026-12-02 10:07:14', 'Connexion reussie', 'faible', '192.168.1.13', '192.168.1.13', 'succes', 12, 2),
 (81, '2026-12-02 10:40:00', 'Echec dauthentification', 'moyenne', '203.0.113.7', '192.168.1.10', 'echec', 1, 1),
 (82, '2026-12-02 10:40:45', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.1.10', 'echec', 1, 1),
 (83, '2026-12-02 10:41:30', 'Echec dauthentification', 'moyenne', '10.0.0.23', '192.168.1.10', 'echec', 1, 1),
 (84, '2026-12-02 10:42:15', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.1.10', 'echec', 1, 1),
 (85, '2026-12-02 10:43:00', 'Echec dauthentification', 'moyenne', '91.240.118.5', '192.168.1.10', 'echec', 1, 1),
 (86, '2026-12-02 10:43:45', 'Echec dauthentification', 'elevee', '192.168.3.67', '192.168.1.10', 'echec', 1, 1),
 (87, '2026-12-02 23:24:19', 'Connexion reussie', 'faible', '192.168.1.13', '192.168.1.13', 'succes', 12, 2),
 (88, '2026-12-02 23:39:40', 'Echec dauthentification', 'faible', '192.168.3.75', '192.168.7.5', 'echec', 30, 1),
 (89, '2026-12-03 08:01:33', 'Connexion reussie', 'faible', '192.168.1.13', '192.168.1.13', 'succes', 12, 2),
 (90, '2026-12-03 16:00:00', 'Droits eleves obtenus par un compte', 'critique', '198.51.100.14', '192.168.2.24', 'detecte', 16, 9),
 (91, '2026-12-03 16:05:00', 'Droits eleves obtenus par un compte', 'critique', '192.168.3.70', '192.168.2.24', 'detecte', 16, 9),
 (92, '2026-12-03 20:14:05', 'Mise a jour de securite echouee', 'faible', '192.168.8.5', '192.168.8.5', 'echec', 32, 15),
 (93, '2026-12-04 01:58:20', 'Configuration modifiee', 'faible', '192.168.0.2', '192.168.0.2', 'succes', 4, 7),
 (94, '2026-12-04 05:06:13', 'Configuration modifiee', 'faible', '192.168.1.10', '192.168.1.10', 'succes', 1, 7),
 (95, '2026-12-04 11:05:00', 'Malware detecte par lantivirus', 'elevee', '198.51.100.14', '192.168.3.52', 'quarantaine', 9, 5),
 (96, '2026-12-04 11:20:00', 'Malware detecte par lantivirus', 'elevee', '192.168.3.57', '192.168.3.52', 'quarantaine', 9, 5),
 (97, '2026-12-04 11:30:41', 'Sondage de ports detecte', 'moyenne', '192.168.3.73', '192.168.2.1', 'detecte', 7, 3),
 (98, '2026-12-04 13:48:55', 'Connexion reussie', 'faible', '192.168.8.5', '192.168.8.5', 'succes', 32, 2),
 (99, '2026-12-04 18:50:39', 'Echec dauthentification', 'faible', '198.51.100.14', '192.168.3.52', 'echec', 9, 1),
 (100, '2026-12-05 08:50:50', 'Configuration modifiee', 'faible', '192.168.1.11', '192.168.1.11', 'succes', 2, 7),
 (101, '2026-12-05 17:31:32', 'Connexion sur un port rare', 'faible', '203.0.113.7', '192.168.1.14', 'detecte', 13, 13),
 (102, '2026-12-05 21:30:00', 'Volume sortant anormal', 'elevee', '192.168.3.55', '192.168.2.21', 'alerte', 6, 8),
 (103, '2026-12-05 21:50:00', 'Volume sortant anormal', 'elevee', '185.220.101.4', '192.168.2.21', 'alerte', 6, 8),
 (104, '2026-12-05 22:10:00', 'Volume sortant anormal', 'elevee', '192.168.3.45', '192.168.2.21', 'alerte', 6, 8),
 (105, '2026-12-06 09:09:13', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (106, '2026-12-06 11:31:07', 'Service coupe sans raison', 'faible', '192.168.2.23', '192.168.2.23', 'echec', 15, 14),
 (107, '2026-12-06 17:47:12', 'Droits eleves obtenus par un compte', 'elevee', '198.51.100.14', '192.168.1.12', 'detecte', 11, 9),
 (108, '2026-12-06 19:20:15', 'Mise a jour de securite echouee', 'faible', '192.168.1.13', '192.168.1.13', 'echec', 12, 15),
 (109, '2026-12-06 22:15:00', 'Sondage de ports detecte', 'moyenne', '198.51.100.14', '192.168.0.1', 'detecte', 3, 3),
 (110, '2026-12-06 22:15:45', 'Sondage de ports detecte', 'moyenne', '192.168.3.44', '192.168.0.1', 'detecte', 3, 3),
 (111, '2026-12-06 22:16:30', 'Sondage de ports detecte', 'moyenne', '185.220.101.4', '192.168.0.1', 'detecte', 3, 3),
 (112, '2026-12-06 22:17:15', 'Sondage de ports detecte', 'moyenne', '45.155.205.9', '192.168.0.1', 'detecte', 3, 3),
 (113, '2026-12-07 07:19:25', 'Echec dauthentification', 'faible', '45.155.205.9', '192.168.2.24', 'echec', 16, 1),
 (114, '2026-12-07 10:40:27', 'Connexion reussie', 'faible', '192.168.7.5', '192.168.7.5', 'succes', 30, 2),
 (115, '2026-12-08 08:01:04', 'Echec dauthentification', 'faible', '10.0.0.23', '192.168.1.10', 'echec', 1, 1),
 (116, '2026-12-08 09:10:00', 'Echec dauthentification', 'moyenne', '192.168.3.41', '192.168.3.44', 'echec', 8, 1),
 (117, '2026-12-08 09:10:30', 'Echec dauthentification', 'moyenne', '192.168.3.88', '192.168.3.44', 'echec', 8, 1),
 (118, '2026-12-08 09:11:00', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.3.44', 'echec', 8, 1),
 (119, '2026-12-08 09:11:30', 'Echec dauthentification', 'moyenne', '185.220.101.4', '192.168.3.44', 'echec', 8, 1),
 (120, '2026-12-08 09:12:00', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.3.44', 'echec', 8, 1),
 (121, '2026-12-08 10:07:43', 'Connexion reussie', 'faible', '192.168.3.44', '192.168.3.44', 'succes', 8, 2),
 (122, '2026-12-08 14:32:30', 'Connexion reussie', 'faible', '192.168.2.20', '192.168.2.20', 'succes', 5, 2),
 (123, '2026-12-08 15:21:42', 'Connexion reussie', 'faible', '192.168.3.52', '192.168.3.52', 'succes', 9, 2),
 (124, '2026-12-08 20:10:03', 'Echec dauthentification', 'faible', '192.168.3.66', '192.168.2.22', 'echec', 14, 1),
 (125, '2026-12-08 21:38:44', 'Service coupe sans raison', 'faible', '192.168.1.11', '192.168.1.11', 'echec', 2, 14),
 (126, '2026-12-09 02:20:00', 'Requete SQL suspecte', 'elevee', '91.240.118.5', '192.168.1.10', 'bloque', 1, 10),
 (127, '2026-12-09 02:22:00', 'Requete SQL suspecte', 'elevee', '10.0.0.23', '192.168.1.10', 'bloque', 1, 10),
 (128, '2026-12-09 02:24:00', 'Requete SQL suspecte', 'critique', '192.168.3.71', '192.168.1.10', 'bloque', 1, 10),
 (129, '2026-12-09 02:59:05', 'Service coupe sans raison', 'faible', '192.168.0.1', '192.168.0.1', 'echec', 3, 14),
 (130, '2026-12-09 09:37:51', 'Connexion reussie', 'faible', '192.168.3.52', '192.168.3.52', 'succes', 9, 2),
 (131, '2026-12-09 10:14:31', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (132, '2026-12-09 11:48:07', 'Connexion reussie', 'faible', '192.168.1.14', '192.168.1.14', 'succes', 13, 2),
 (133, '2026-12-09 13:10:00', 'Connexion reussie', 'faible', '192.168.2.24', '192.168.2.24', 'succes', 16, 2),
 (134, '2026-12-09 15:24:21', 'Echec dauthentification', 'faible', '45.155.205.9', '192.168.1.14', 'echec', 13, 1),
 (135, '2026-12-09 17:18:46', 'Connexion reussie', 'faible', '192.168.1.13', '192.168.1.13', 'succes', 12, 2),
 (136, '2026-12-10 10:35:58', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (137, '2026-12-10 12:03:12', 'Connexion reussie', 'faible', '192.168.6.12', '192.168.6.12', 'succes', 28, 2),
 (138, '2026-12-10 13:16:59', 'Connexion reussie', 'faible', '192.168.3.60', '192.168.3.60', 'succes', 22, 2),
 (139, '2026-12-10 17:45:00', 'Acces refuse a une ressource protegee', 'moyenne', '45.155.205.9', '192.168.2.21', 'bloque', 6, 4),
 (140, '2026-12-10 17:50:00', 'Acces refuse a une ressource protegee', 'moyenne', '91.240.118.5', '192.168.2.21', 'bloque', 6, 4),
 (141, '2026-12-10 17:55:00', 'Acces refuse a une ressource protegee', 'moyenne', '192.168.3.86', '192.168.2.21', 'bloque', 6, 4),
 (142, '2026-12-10 20:16:40', 'Connexion reussie', 'faible', '192.168.6.12', '192.168.6.12', 'succes', 28, 2),
 (143, '2026-12-11 03:46:17', 'Volume sortant anormal', 'moyenne', '45.155.205.9', '192.168.2.20', 'alerte', 5, 8),
 (144, '2026-12-11 08:33:48', 'Service coupe sans raison', 'faible', '192.168.7.6', '192.168.7.6', 'echec', 31, 14),
 (145, '2026-12-11 09:43:13', 'Connexion reussie', 'faible', '192.168.7.6', '192.168.7.6', 'succes', 31, 2),
 (146, '2026-12-11 11:48:24', 'Connexion reussie', 'faible', '192.168.3.52', '192.168.3.52', 'succes', 9, 2),
 (147, '2026-12-11 20:00:00', 'Echec dauthentification', 'moyenne', '192.168.3.79', '192.168.1.11', 'echec', 2, 1),
 (148, '2026-12-11 20:00:35', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.1.11', 'echec', 2, 1),
 (149, '2026-12-11 20:01:10', 'Echec dauthentification', 'moyenne', '91.240.118.5', '192.168.1.11', 'echec', 2, 1),
 (150, '2026-12-11 20:01:45', 'Echec dauthentification', 'moyenne', '91.240.118.5', '192.168.1.11', 'echec', 2, 1),
 (151, '2026-12-11 20:02:20', 'Echec dauthentification', 'moyenne', '45.155.205.9', '192.168.1.11', 'echec', 2, 1),
 (152, '2026-12-11 21:15:03', 'Service coupe sans raison', 'faible', '192.168.5.2', '192.168.5.2', 'echec', 25, 14),
 (153, '2026-12-11 23:05:30', 'Malware detecte par lantivirus', 'elevee', '185.220.101.4', '192.168.3.41', 'quarantaine', 21, 5),
 (154, '2026-12-11 23:30:07', 'Sondage de ports detecte', 'moyenne', '198.51.100.14', '192.168.2.21', 'detecte', 6, 3),
 (155, '2026-12-12 10:30:00', 'Malware detecte par lantivirus', 'elevee', '185.220.101.4', '192.168.6.11', 'quarantaine', 27, 5),
 (156, '2026-12-12 10:40:00', 'Malware detecte par lantivirus', 'elevee', '192.168.3.64', '192.168.6.11', 'quarantaine', 27, 5),
 (157, '2026-12-12 11:00:51', 'Acces refuse a une ressource protegee', 'moyenne', '45.155.205.9', '192.168.2.24', 'bloque', 16, 4),
 (158, '2026-12-12 12:29:02', 'Message frauduleux signale', 'moyenne', '203.0.113.7', '192.168.3.51', 'signale', 20, 11),
 (159, '2026-12-12 17:43:08', 'Mise a jour de securite echouee', 'faible', '192.168.1.12', '192.168.1.12', 'echec', 11, 15),
 (160, '2026-12-12 23:39:41', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (161, '2026-12-13 08:54:47', 'Connexion reussie', 'faible', '192.168.3.60', '192.168.3.60', 'succes', 22, 2),
 (162, '2026-12-13 09:35:22', 'Connexion reussie', 'faible', '192.168.2.22', '192.168.2.22', 'succes', 14, 2),
 (163, '2026-12-13 16:43:37', 'Connexion reussie', 'faible', '192.168.2.23', '192.168.2.23', 'succes', 15, 2),
 (164, '2026-12-13 19:51:22', 'Connexion reussie', 'faible', '192.168.3.10', '192.168.3.10', 'succes', 19, 2),
 (165, '2026-12-13 20:08:32', 'Message frauduleux signale', 'moyenne', '91.240.118.5', '192.168.3.10', 'signale', 19, 11),
 (166, '2026-12-13 20:47:27', 'Configuration modifiee', 'faible', '192.168.2.21', '192.168.2.21', 'succes', 6, 7),
 (167, '2026-12-13 23:10:00', 'Droits eleves obtenus par un compte', 'critique', '185.220.101.4', '192.168.2.22', 'detecte', 14, 9),
 (168, '2026-12-13 23:14:00', 'Droits eleves obtenus par un compte', 'critique', '203.0.113.7', '192.168.2.22', 'detecte', 14, 9),
 (169, '2026-12-14 08:05:00', 'Echec dauthentification', 'moyenne', '192.168.3.81', '192.168.5.3', 'echec', 26, 1),
 (170, '2026-12-14 08:05:40', 'Echec dauthentification', 'moyenne', '203.0.113.7', '192.168.5.3', 'echec', 26, 1),
 (171, '2026-12-14 08:06:20', 'Echec dauthentification', 'moyenne', '192.168.3.52', '192.168.5.3', 'echec', 26, 1),
 (172, '2026-12-14 08:07:00', 'Echec dauthentification', 'moyenne', '192.168.3.79', '192.168.5.3', 'echec', 26, 1),
 (173, '2026-12-14 08:07:40', 'Echec dauthentification', 'moyenne', '198.51.100.14', '192.168.5.3', 'echec', 26, 1),
 (174, '2026-12-14 09:30:16', 'Connexion reussie', 'faible', '192.168.7.5', '192.168.7.5', 'succes', 30, 2),
 (175, '2026-12-14 13:30:00', 'Sondage de ports detecte', 'moyenne', '203.0.113.7', '192.168.1.14', 'detecte', 13, 3),
 (176, '2026-12-14 13:31:00', 'Sondage de ports detecte', 'moyenne', '198.51.100.14', '192.168.1.14', 'detecte', 13, 3),
 (177, '2026-12-14 13:32:00', 'Sondage de ports detecte', 'moyenne', '185.220.101.4', '192.168.1.14', 'detecte', 13, 3),
 (178, '2026-12-14 13:33:00', 'Sondage de ports detecte', 'moyenne', '192.168.3.50', '192.168.1.14', 'detecte', 13, 3),
 (179, '2026-12-14 13:48:46', 'Connexion reussie', 'faible', '192.168.8.5', '192.168.8.5', 'succes', 32, 2),
 (180, '2026-12-14 19:00:00', 'Volume sortant anormal', 'elevee', '91.240.118.5', '192.168.7.6', 'alerte', 31, 8),
 (181, '2026-12-14 19:18:34', 'Connexion reussie', 'faible', '192.168.3.44', '192.168.3.44', 'succes', 8, 2),
 (182, '2026-12-14 19:25:00', 'Volume sortant anormal', 'elevee', '192.168.3.89', '192.168.7.6', 'alerte', 31, 8),
 (183, '2026-12-14 19:50:00', 'Volume sortant anormal', 'elevee', '192.168.3.59', '192.168.7.6', 'alerte', 31, 8),
 (184, '2026-12-14 23:20:12', 'Connexion reussie', 'faible', '192.168.1.11', '192.168.1.11', 'succes', 2, 2),
 (185, '2026-12-15 03:58:42', 'Configuration modifiee', 'faible', '192.168.2.2', '192.168.2.2', 'succes', 17, 7),
 (186, '2026-12-15 11:11:46', 'Echec dauthentification', 'faible', '203.0.113.7', '192.168.2.22', 'echec', 14, 1),
 (187, '2026-12-15 14:49:14', 'Configuration modifiee', 'faible', '192.168.2.2', '192.168.2.2', 'succes', 17, 7),
 (188, '2026-12-15 20:02:12', 'Connexion sur un port rare', 'faible', '192.168.3.76', '192.168.2.21', 'detecte', 6, 13),
 (189, '2026-12-15 23:48:37', 'Volume sortant anormal', 'moyenne', '45.155.205.9', '192.168.2.23', 'alerte', 15, 8);

INSERT INTO ALERTE (id_alerte, date_alerte, niveau_priorite, statut, commentaire, date_cloture, EVENEMENT_id_evenement) VALUES
 (1, '2026-11-24 09:12:40', 'moyenne', 'cloturee', 'Equipement isole puis nettoye', '2026-11-24 11:25:40', 33),
 (2, '2026-11-26 23:42:30', 'moyenne', 'cloturee', 'Compte concerne securise', '2026-11-27 02:58:30', 51),
 (3, '2026-11-28 14:26:40', 'moyenne', 'cloturee', 'IP source bloquee sur le pare-feu', '2026-11-28 16:57:40', 67),
 (4, '2026-11-30 03:18:00', 'haute', 'cloturee', 'IP source bloquee sur le pare-feu', '2026-11-30 05:31:00', 75),
 (5, '2026-12-02 10:43:00', 'moyenne', 'cloturee', 'IP source bloquee sur le pare-feu', '2026-12-02 13:48:00', 85),
 (6, '2026-12-03 16:05:00', 'haute', 'cloturee', 'IP source bloquee sur le pare-feu', '2026-12-03 19:03:00', 91),
 (7, '2026-12-04 11:20:00', 'haute', 'cloturee', 'Equipement isole puis nettoye', '2026-12-04 14:53:00', 96),
 (8, '2026-12-05 22:10:00', 'haute', 'cloturee', 'Activite legitime confirmee', '2026-12-06 00:42:00', 104),
 (9, '2026-12-06 22:17:15', 'moyenne', 'cloturee', 'IP source bloquee sur le pare-feu', '2026-12-07 00:55:15', 112),
 (10, '2026-12-08 09:12:00', 'moyenne', 'cloturee', 'Activite legitime confirmee', '2026-12-08 13:02:00', 120),
 (11, '2026-12-09 02:24:00', 'haute', 'en_cours', NULL, NULL, 128),
 (12, '2026-12-10 17:55:00', 'moyenne', 'en_cours', NULL, NULL, 141),
 (13, '2026-12-11 20:02:20', 'moyenne', 'en_cours', NULL, NULL, 151),
 (14, '2026-12-12 10:40:00', 'haute', 'en_cours', NULL, NULL, 156),
 (15, '2026-12-13 23:14:00', 'haute', 'en_cours', NULL, NULL, 168),
 (16, '2026-12-14 08:07:40', 'moyenne', 'ouverte', NULL, NULL, 173),
 (17, '2026-12-14 13:33:00', 'moyenne', 'ouverte', NULL, NULL, 178),
 (18, '2026-12-14 19:50:00', 'haute', 'ouverte', NULL, NULL, 183);

INSERT INTO DETECTE (EVENEMENT_id_evenement, REGLE_DETECTION_id_regle) VALUES
 (33, 1),
 (51, 2),
 (67, 3),
 (75, 5),
 (85, 1),
 (91, 6),
 (96, 7),
 (104, 8),
 (112, 2),
 (120, 1),
 (128, 5),
 (141, 3),
 (151, 1),
 (156, 7),
 (168, 6),
 (173, 1),
 (178, 2),
 (183, 8);

-- Comptes de demonstration : les mots de passe sont stockes HACHES (admin123, analyste123, lecteur123)
INSERT INTO UTILISATEUR (nom, prenom, email, login, mot_de_passe, actif, ROLE_id_role) VALUES
 ('Barouch', 'Mohamed', 'admin@intrusion.local', 'admin', 'pbkdf2$6373d13af4a602c735e641917707644d$04d1403293cf286f0e70533bb04c372014e6da78f501b3d1c5c385f8d824ddc4', 1, 1),
 ('Bel Hanafi', 'Adam', 'analyste@intrusion.local', 'analyste', 'pbkdf2$3dd361566023e73a2a308230c5c6f2a9$489cb18562b678b6476a9322b5a0ae324335ab419e9b63648afc0f4b2d6f28d5', 1, 2),
 ('Ziadi', 'Kawthar', 'lecteur@intrusion.local', 'lecteur', 'pbkdf2$ea140b178c955b6176991d8fccaaa9ee$dd4479b96d9376a6ef7aaa1a070251c5df74d38d4f2ced5070b7e7a3ff87f2fa', 1, 3);

-- Utilisateurs supplementaires (ids 4 a 15) : 4 membres du groupe (ids 4 a 7, analystes) + collegues. Mot de passe de tous : demo1234 (stocke hache)
INSERT INTO UTILISATEUR (nom, prenom, email, login, mot_de_passe, actif, ROLE_id_role) VALUES
 ('Arradi', 'Mohamed Yassine', 'm.arradi@intrusion.local', 'm.arradi', 'pbkdf2$7827f9d832f42279446065bb0d559008$00778e7ec25531c1a6464894f1b842d9090a3e405990a8ab7349cec7614e926b', 1, 2),
 ('Boussakine', 'Youssef', 'y.boussakine@intrusion.local', 'y.boussakine', 'pbkdf2$716752f4e1fff2c3eb161da219fc861f$9bb1977b06a1529fbcf8a6fd2dcdc2e564ff515274af0b2f1c3c33ec89d5a114', 1, 2),
 ('Benhsayen', 'Youssef', 'y.benhsayen@intrusion.local', 'y.benhsayen', 'pbkdf2$42cc4782b9b8829ef094ee6b92ae055e$b26bfb8fe0a9184f0c03c69df14343579ee61ef396a09ce9a443cc0239583f21', 1, 2),
 ('Yachou', 'Hajar', 'h.yachou@intrusion.local', 'h.yachou', 'pbkdf2$548027f7a24a96232f1f42465ad3fe9e$1d6b03c7dcac9d440e58b6833bcc2316556d337c56a275e4d207acbb486d3c3c', 1, 2),
 ('Fassi', 'Nadia', 'n.fassi@intrusion.local', 'n.fassi', 'pbkdf2$d90581bd9e3cf13509db217cb34a163c$e46a66e9e1bdcf57c988c9d67b5ae34b2abf6f6c4dcd19ff69db0b1c0bdcc272', 1, 2),
 ('Haddad', 'Karim', 'k.haddad@intrusion.local', 'k.haddad', 'pbkdf2$e4c8e205cc27ee306068904b52f748d6$1e712f9aaca79ac3195c41b9518fc08c0227156f2485f0629ba47d231db4162e', 1, 2),
 ('Idrissi', 'Salma', 's.idrissi@intrusion.local', 's.idrissi', 'pbkdf2$116ea0cb5dcf73f0b7864f33ee00b852$bd29ccadbff696a4e32db6e1c4c5d788600accdf3c5b3780363a94de58f273fb', 1, 3),
 ('Lahlou', 'Anas', 'a.lahlou@intrusion.local', 'a.lahlou', 'pbkdf2$2339a527e0c92ac2cbb634adcad9baac$aa670c75194cb732a52a90e8e4ac56559e9305948cbff32c3c9269b67415b92b', 1, 3),
 ('Mansouri', 'Rania', 'r.mansouri@intrusion.local', 'r.mansouri', 'pbkdf2$846156d2bcdb7ccc7222ba482eb43f23$519fc5a2166c3821f7bc622535f3d30ff7aa6f588fc686d09fd19a3497916dfd', 1, 3),
 ('Naciri', 'Hamza', 'h.naciri@intrusion.local', 'h.naciri', 'pbkdf2$7949cc041293d3c6414a19d5fbd4fe25$db610abe68bc963ac7cfb8cfd9cebd5aa6bef0d2d15b570f5f3f64f168c3b066', 1, 3),
 ('Ouazzani', 'Meryem', 'm.ouazzani@intrusion.local', 'm.ouazzani', 'pbkdf2$48700ab14905c529d307401d8a4f41c6$717f74967e66321af0ef03f56d72cc2d307dd90f4613743c5736b107207b68a8', 0, 3),
 ('Tazi', 'Reda', 'r.tazi@intrusion.local', 'r.tazi', 'pbkdf2$62ec19db4dadefbd997d468ea9b0f2f7$1109e8243042af6d1902493a898e036566460ab883e7bdf651c1009f1f8763a3', 1, 1);

INSERT INTO ACTION_DE_TRAITEMENT (type_action, date_action, commentaire, ALERTE_id_alerte, UTILISATEUR_id_utilisateur) VALUES
 ('Prise en charge', '2026-11-24 09:25:40', 'Alerte prise en charge', 1, 2),
 ('Investigation', '2026-11-24 10:34:40', 'Analyse des journaux en cours', 1, 9),
 ('Isolation de lequipement', '2026-11-24 10:59:40', 'Equipement isole puis nettoye', 1, 2),
 ('Prise en charge', '2026-11-27 00:00:30', 'Alerte prise en charge', 2, 8),
 ('Investigation', '2026-11-27 00:48:30', 'Analyse des journaux en cours', 2, 4),
 ('Mot de passe reinitialise', '2026-11-27 02:18:30', 'Compte concerne securise', 2, 9),
 ('Prise en charge', '2026-11-28 14:36:40', 'Alerte prise en charge', 3, 2),
 ('Investigation', '2026-11-28 15:00:40', 'Analyse des journaux en cours', 3, 8),
 ('Blocage IP', '2026-11-28 16:29:40', 'IP source bloquee sur le pare-feu', 3, 2),
 ('Prise en charge', '2026-11-30 04:05:00', 'Alerte prise en charge', 4, 7),
 ('Investigation', '2026-11-30 04:38:00', 'Analyse des journaux en cours', 4, 6),
 ('Blocage IP', '2026-11-30 05:03:00', 'IP source bloquee sur le pare-feu', 4, 7),
 ('Prise en charge', '2026-12-02 10:55:00', 'Alerte prise en charge', 5, 5),
 ('Investigation', '2026-12-02 11:36:00', 'Analyse des journaux en cours', 5, 8),
 ('Blocage IP', '2026-12-02 13:21:00', 'IP source bloquee sur le pare-feu', 5, 4),
 ('Prise en charge', '2026-12-03 16:50:00', 'Alerte prise en charge', 6, 9),
 ('Investigation', '2026-12-03 17:57:00', 'Analyse des journaux en cours', 6, 7),
 ('Blocage IP', '2026-12-03 18:47:00', 'IP source bloquee sur le pare-feu', 6, 5),
 ('Prise en charge', '2026-12-04 11:56:00', 'Alerte prise en charge', 7, 2),
 ('Investigation', '2026-12-04 12:33:00', 'Analyse des journaux en cours', 7, 8),
 ('Isolation de lequipement', '2026-12-04 14:33:00', 'Equipement isole puis nettoye', 7, 9),
 ('Prise en charge', '2026-12-05 22:37:00', 'Alerte prise en charge', 8, 4),
 ('Investigation', '2026-12-05 23:05:00', 'Analyse des journaux en cours', 8, 6),
 ('Faux positif', '2026-12-06 00:25:00', 'Activite legitime confirmee', 8, 6),
 ('Prise en charge', '2026-12-06 22:56:15', 'Alerte prise en charge', 9, 5),
 ('Investigation', '2026-12-06 23:50:15', 'Analyse des journaux en cours', 9, 9),
 ('Blocage IP', '2026-12-07 00:38:15', 'IP source bloquee sur le pare-feu', 9, 2),
 ('Prise en charge', '2026-12-08 09:47:00', 'Alerte prise en charge', 10, 5),
 ('Investigation', '2026-12-08 10:37:00', 'Analyse des journaux en cours', 10, 9),
 ('Faux positif', '2026-12-08 12:35:00', 'Activite legitime confirmee', 10, 7),
 ('Prise en charge', '2026-12-09 03:06:00', 'Alerte prise en charge', 11, 6),
 ('Investigation', '2026-12-09 04:29:00', 'Analyse des journaux en cours', 11, 5),
 ('Prise en charge', '2026-12-10 18:06:00', 'Alerte prise en charge', 12, 2),
 ('Investigation', '2026-12-10 18:54:00', 'Analyse des journaux en cours', 12, 4),
 ('Prise en charge', '2026-12-11 20:49:20', 'Alerte prise en charge', 13, 5),
 ('Investigation', '2026-12-11 21:08:20', 'Analyse des journaux en cours', 13, 2),
 ('Prise en charge', '2026-12-12 11:28:00', 'Alerte prise en charge', 14, 6),
 ('Investigation', '2026-12-12 12:27:00', 'Analyse des journaux en cours', 14, 8),
 ('Prise en charge', '2026-12-13 23:44:00', 'Alerte prise en charge', 15, 6),
 ('Investigation', '2026-12-14 01:04:00', 'Analyse des journaux en cours', 15, 2);
