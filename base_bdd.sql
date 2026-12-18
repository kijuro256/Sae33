-- Script de création de la base de données
 
 
DROP DATABASE IF EXISTS `sae33`;
 
CREATE DATABASE `sae33`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;
 
USE `sae33`;
 
 
 
-- LES TABLES
 
-- Règles ON DELETE (que faire des lignes liées quand on supprime) :
--   - interfaces et VLAN d'un équipement : CASCADE (ils n'ont pas de sens sans leur équipement) ;
--   - adresse et VLAN d'une interface : SET NULL (l'interface existe toujours, elle perd juste ce lien) ;
--   - adresse d'administration d'un équipement : RESTRICT ;
--   - historique (configurations, mesure_test, evenements) : RESTRICT (on ne supprime pas ce qui a laissé une trace dans l'historique).
 
 
CREATE TABLE `user` (
    `id`       INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `login`    VARCHAR(191) NOT NULL,
    `password` VARCHAR(191) NOT NULL COMMENT 'salt + hash, jamais le mot de passe en clair',
    PRIMARY KEY (`id`),
    CONSTRAINT `uq_user_login` UNIQUE (`login`)
) ENGINE=InnoDB;
 
 
CREATE TABLE `address` (
    `id`         INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `ip_address` VARCHAR(255) NOT NULL,
    `masque`     VARCHAR(255) NULL COMMENT 'vide pour l''adresse d''un client : le serveur ne connaît pas son masque',
    PRIMARY KEY (`id`)
) ENGINE=InnoDB;
 
 
CREATE TABLE `equipement` (
    `id`                INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `type`              VARCHAR(255) NOT NULL COMMENT 'routeur, switch, point_acces',
    `equipement_statut` VARCHAR(255) NOT NULL DEFAULT 'inconnu',
    `hostname`          VARCHAR(255) NOT NULL,
    `id_admin_address`  INT UNSIGNED NOT NULL,
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_equipement_id_admin_address_address`
        FOREIGN KEY (`id_admin_address`) REFERENCES `address` (`id`)
        ON DELETE RESTRICT
) ENGINE=InnoDB;
 
 
CREATE TABLE `vlan` (
    `id`            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `nom`           VARCHAR(255) NOT NULL,
    `numero`        INT UNSIGNED NOT NULL,
    `id_equipement` INT UNSIGNED NOT NULL,
    PRIMARY KEY (`id`),
    CONSTRAINT `uq_vlan_equipement_numero` UNIQUE (`id_equipement`, `numero`),
    CONSTRAINT `chk_vlan_numero` CHECK (`numero` BETWEEN 1 AND 4094),
    CONSTRAINT `fk_vlan_id_equipement_equipement`
        FOREIGN KEY (`id_equipement`) REFERENCES `equipement` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB;
 
 
CREATE TABLE `interface` (
    `id`               INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `nom`              VARCHAR(191) NOT NULL COMMENT 'ex. GigabitEthernet0/0, FastEthernet0/1',
    `interface_statut` VARCHAR(191) NOT NULL DEFAULT 'inconnu',
    `id_address`       INT UNSIGNED NULL,
    `id_vlan`          INT UNSIGNED NULL,
    `id_equipement`    INT UNSIGNED NOT NULL,
    PRIMARY KEY (`id`),
    CONSTRAINT `uq_interface_equipement_nom` UNIQUE (`id_equipement`, `nom`),
    CONSTRAINT `fk_interface_id_address_address`
        FOREIGN KEY (`id_address`) REFERENCES `address` (`id`)
        ON DELETE SET NULL,
    CONSTRAINT `fk_interface_id_vlan_vlan`
        FOREIGN KEY (`id_vlan`) REFERENCES `vlan` (`id`)
        ON DELETE SET NULL,
    CONSTRAINT `fk_interface_id_equipement_equipement`
        FOREIGN KEY (`id_equipement`) REFERENCES `equipement` (`id`)
        ON DELETE CASCADE
) ENGINE=InnoDB;
 
 
CREATE TABLE `configurations` (
    `id`                 INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `date`               DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `type_configuration` VARCHAR(255) NOT NULL COMMENT 'ex. renommer, configurer_ip, creer_vlan, consulter_config',
    `parametre`          VARCHAR(255) NULL COMMENT 'nouveau hostname, numéro de VLAN, port... ; vide si l''opération n''en a pas',
    `reussite`           BOOLEAN NOT NULL,
    `resultat`           TEXT NOT NULL COMMENT 'réponse de l''équipement, par exemple un show running-config',
    `id_user`            INT UNSIGNED NOT NULL,
    `id_address`         INT UNSIGNED NOT NULL COMMENT 'adresse IP du client qui a fait la demande',
    `id_equipement`      INT UNSIGNED NOT NULL,
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_configurations_id_user_user`
        FOREIGN KEY (`id_user`) REFERENCES `user` (`id`)
        ON DELETE RESTRICT,
    CONSTRAINT `fk_configurations_id_address_address`
        FOREIGN KEY (`id_address`) REFERENCES `address` (`id`)
        ON DELETE RESTRICT,
    CONSTRAINT `fk_configurations_id_equipement_equipement`
        FOREIGN KEY (`id_equipement`) REFERENCES `equipement` (`id`)
        ON DELETE RESTRICT
) ENGINE=InnoDB;
 
 
CREATE TABLE `mesure_test` (
    `id`            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `date`          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `type`          VARCHAR(255) NOT NULL COMMENT 'ex. ping, etat_interfaces',
    `reussite`      BOOLEAN NOT NULL,
    `temps_reponse` NUMERIC(5,4) NULL COMMENT 'en secondes ; vide si pas de réponse',
    `taux_perte`    NUMERIC(5,2) NULL COMMENT 'en pourcents, de 0 à 100',
    `resultat`      TEXT NOT NULL,
    `id_equipement` INT UNSIGNED NOT NULL,
    `id_user`       INT UNSIGNED NULL COMMENT 'vide = test lancé par la supervision automatique',
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_mesure_test_id_equipement_equipement`
        FOREIGN KEY (`id_equipement`) REFERENCES `equipement` (`id`)
        ON DELETE RESTRICT,
    CONSTRAINT `fk_mesure_test_id_user_user`
        FOREIGN KEY (`id_user`) REFERENCES `user` (`id`)
        ON DELETE RESTRICT
) ENGINE=InnoDB;
 
 
CREATE TABLE `evenements` (
    `id`            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    `date`          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `type`          VARCHAR(255) NOT NULL COMMENT 'ex. info, alerte',
    `message`       TEXT NOT NULL,
    `id_equipement` INT UNSIGNED NULL COMMENT 'vide si l''événement ne concerne aucun équipement (connexion d''un client...)',
    PRIMARY KEY (`id`),
    CONSTRAINT `fk_evenements_id_equipement_equipement`
        FOREIGN KEY (`id_equipement`) REFERENCES `equipement` (`id`)
        ON DELETE RESTRICT
) ENGINE=InnoDB;
 
 
-- ---------------------------------------------------------------------
-- 3. LE COMPTE DE L'APPLICATION
-- ---------------------------------------------------------------------
-- Le programme serveur Python se connecte avec ce compte, jamais avec root.
--   - 'localhost' : il ne peut se connecter que depuis le PC serveur.
--   - SELECT, INSERT, UPDATE : lire, ajouter, modifier.
--     Pas de DELETE : l'application ne peut pas effacer l'historique.
--     Pas de CREATE, DROP, ALTER : elle ne touche pas à la structure.
 
DROP USER IF EXISTS 'admin'@'localhost';
CREATE USER 'admin'@'localhost' IDENTIFIED BY 'rtlry';
GRANT SELECT, INSERT, UPDATE ON `sae33`.* TO 'admin'@'localhost';
 
-- ---------------------------------------------------------------------
-- 4. LES DONNÉES DE DÉPART
-- ---------------------------------------------------------------------
-- LAST_INSERT_ID() renvoie l'id que vient de générer l'INSERT précédent :
-- chaque équipement est donc inséré juste après son adresse d'administration.
 
-- Routeur (l'application le renommera en R1SAE33)
INSERT INTO `address` (`ip_address`, `masque`)
    VALUES ('192.168.173.254', '255.255.255.0');
INSERT INTO `equipement` (`type`, `hostname`, `id_admin_address`)
    VALUES ('routeur', 'ROUTER173', LAST_INSERT_ID());
 
-- Switch1
INSERT INTO `address` (`ip_address`, `masque`)
    VALUES ('192.168.174.1', '255.255.255.0');
INSERT INTO `equipement` (`type`, `hostname`, `id_admin_address`)
    VALUES ('switch', 'SWITCH173', LAST_INSERT_ID());
 
-- Switch Catalyst 1000 faisant office de point d'accès
-- (choix validé avec l'enseignant)
INSERT INTO `address` (`ip_address`, `masque`)
    VALUES ('192.168.174.2', '255.255.255.0');
INSERT INTO `equipement` (`type`, `hostname`, `id_admin_address`)
    VALUES ('switch', 'PointAcces173', LAST_INSERT_ID());
 
-- ---------------------------------------------------------------------
-- VLAN ET INTERFACES : état de la maquette avant toute modification
-- (d'après les show running-config des trois équipements)
-- ---------------------------------------------------------------------
-- @nom est une variable de session MariaDB : elle garde un id pour la suite
-- du script, ce qui évite de deviner les numéros générés par AUTO_INCREMENT.
--
-- Statut des interfaces : la configuration ne donne que l'état administratif.
--   - « administratively down » : interface éteinte par shutdown ;
--   - « inconnu » : les autres, en attendant la première supervision
--     (show ip interface brief), qui dira si elles sont réellement up ou down.
--
-- Noms des VLAN : « default » pour le VLAN 1, VLAN0010 et VLAN0100 pour les
-- autres. Ce sont les noms donnés par défaut par Cisco : à vérifier avec
-- show vlan brief si vous les avez renommés.
--
-- Non représentés par le schéma : les ip default-gateway des switchs, les
-- PC de la maquette (leur adresse sera enregistrée à leur première requête).
 
 
-- ROUTER173 -----------------------------------------------------------
-- Un routeur n'a pas de base de VLAN comme un switch. Mais ses sous-interfaces
-- étiquettent le trafic des VLAN 10 et 100 (encapsulation dot1Q) : on déclare
-- ces deux VLAN sur le routeur pour relier chaque sous-interface au sien.
SET @id_routeur = (SELECT `id` FROM `equipement` WHERE `hostname` = 'ROUTER173');
 
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('VLAN0010', 10, @id_routeur);
SET @vlan10_routeur = LAST_INSERT_ID();
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('VLAN0100', 100, @id_routeur);
SET @vlan100_routeur = LAST_INSERT_ID();
 
-- Passerelle du VLAN 10 : c'est l'adresse d'administration du routeur, déjà saisie.
SET @ip_routeur_10 = (SELECT `id_admin_address` FROM `equipement` WHERE `id` = @id_routeur);
-- Passerelle du VLAN 100 : nouvelle adresse.
INSERT INTO `address` (`ip_address`, `masque`) VALUES ('192.168.174.254', '255.255.255.0');
SET @ip_routeur_100 = LAST_INSERT_ID();
 
INSERT INTO `interface` (`nom`, `interface_statut`, `id_address`, `id_vlan`, `id_equipement`) VALUES
    ('FastEthernet0/0',     'inconnu',               NULL,            NULL,             @id_routeur),
    ('FastEthernet0/0.10',  'inconnu',               @ip_routeur_10,  @vlan10_routeur,  @id_routeur),
    ('FastEthernet0/0.100', 'inconnu',               @ip_routeur_100, @vlan100_routeur, @id_routeur),
    ('FastEthernet0/1',     'administratively down', NULL,            NULL,             @id_routeur),
    ('Serial0/0/0',         'administratively down', NULL,            NULL,             @id_routeur),
    ('Serial0/0/1',         'administratively down', NULL,            NULL,             @id_routeur);
 
 
-- SWITCH173 -----------------------------------------------------------
SET @id_switch = (SELECT `id` FROM `equipement` WHERE `hostname` = 'SWITCH173');
 
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('default', 1, @id_switch);
SET @vlan1_switch = LAST_INSERT_ID();
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('VLAN0010', 10, @id_switch);
SET @vlan10_switch = LAST_INSERT_ID();
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('VLAN0100', 100, @id_switch);
SET @vlan100_switch = LAST_INSERT_ID();
 
SET @ip_switch = (SELECT `id_admin_address` FROM `equipement` WHERE `id` = @id_switch);
 
-- Gi1/0/10 est en mode trunk (vers le routeur) : il transporte plusieurs VLAN,
-- il n'appartient donc à aucun en particulier (id_vlan vide).
INSERT INTO `interface` (`nom`, `interface_statut`, `id_address`, `id_vlan`, `id_equipement`) VALUES
    ('GigabitEthernet1/0/1',  'inconnu',               NULL,       @vlan10_switch,  @id_switch),
    ('GigabitEthernet1/0/2',  'inconnu',               NULL,       @vlan10_switch,  @id_switch),
    ('GigabitEthernet1/0/3',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/4',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/5',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/6',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/7',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/8',  'inconnu',               NULL,       @vlan1_switch,   @id_switch),
    ('GigabitEthernet1/0/9',  'inconnu',               NULL,       @vlan100_switch, @id_switch),
    ('GigabitEthernet1/0/10', 'inconnu',               NULL,       NULL,            @id_switch),
    ('Vlan1',                 'administratively down', NULL,       @vlan1_switch,   @id_switch),
    ('Vlan100',               'inconnu',               @ip_switch, @vlan100_switch, @id_switch);
 
 
-- PointAcces173 -------------------------------------------------------
-- Le VLAN 100 existe aussi ici : chaque switch a sa propre base de VLAN,
-- d'où une seconde ligne VLAN 100, rattachée à cet équipement.
SET @id_pa = (SELECT `id` FROM `equipement` WHERE `hostname` = 'PointAcces173');
 
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('default', 1, @id_pa);
SET @vlan1_pa = LAST_INSERT_ID();
INSERT INTO `vlan` (`nom`, `numero`, `id_equipement`) VALUES ('VLAN0100', 100, @id_pa);
SET @vlan100_pa = LAST_INSERT_ID();
 
SET @ip_pa = (SELECT `id_admin_address` FROM `equipement` WHERE `id` = @id_pa);
 
-- Gi1/0/9 : vers SWITCH173. Interface Vlan1 : sans adresse, mais pas en shutdown.
INSERT INTO `interface` (`nom`, `interface_statut`, `id_address`, `id_vlan`, `id_equipement`) VALUES
    ('GigabitEthernet1/0/1',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/2',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/3',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/4',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/5',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/6',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/7',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/8',  'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('GigabitEthernet1/0/9',  'inconnu', NULL,   @vlan100_pa, @id_pa),
    ('GigabitEthernet1/0/10', 'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('Vlan1',                 'inconnu', NULL,   @vlan1_pa,   @id_pa),
    ('Vlan100',               'inconnu', @ip_pa, @vlan100_pa, @id_pa);

INSERT INTO `user` (`login`, `password`) VALUES
    ('rt', 'e0a5b14adb1f64febfa7d33523f43d278a683a2776e6bed8df760782f3c52e86');