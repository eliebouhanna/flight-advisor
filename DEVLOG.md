# DEVLOG

SUIVI MEMENTO OPTIMISATION PRIX D’UN BILLET D’AVION

## 03/10/2026 : 

Infos sur mon ordi qui tournera pour collecter la data : 
-	Système d’exploitation : Windows 11
-	Fabriquant du système : Microsoft Corporation
-	Fabriquant : ASUSTeK COMPUTER INC ; Modèle : VivoBook S15 X530UN
-	Processeur : Intel Core i7
-	Mémoire RAM : 8Go
-	Type du système : PC à base de x64 (nécessaire pour faire tourner Ubuntu)
-	Mode BIOS : UEFI
-	Taille totale du disque dur : 237 Go

## 04/10/2026 :

J’ai installé sur la clé USB Ubuntu et ensuite j’ai réinitialisé l’ordi sous Ubuntu. 
J’ai ensuite fait en sorte que l’ordi ne s’éteigne pas même sous une longue période d’inactivité ou quand je ferme l’ordi. (« sudo systemctl reboot -i » pour redémarrer et faire en sorte que c’est mis à jour et effectif parce que ca a été bloqué sur la premiere tentative)
Adresse de l’ordi : 192.168.1.67 : ca me servira à transférer les données à mon ordi principal et donc à reconnaitre l’ordi collectant les données. 
	Attention, cette adresse pourra changer et faudra mettre « hostname -I » pour réobtenir la nouvelle adresse distribuée par la box. Et il faudra se connecter avec l’ordi principal par « ssh elie@192.168.1.67 » avec la nouvelle adresse.
Ensuite, je connecte les deux ordinateurs et je vérifie que les infos demandées sur l’ordi principal à l’ordi qui collecte les données donne bien un résultat sur l’ordi principal.

## 05/10/2026 :

Aujourd’hui : hostname = 129.104.221.3
Probleme : le wifi de l’école bloque la connection entre mes deux ordinateurs.
Je crée le projet sur github et je connecte avec mon ordi collecteur de données. Je commence à prendre en main les connections entre modif sur l’ordi collecteur et le projet github. 
Si je veux toute l’historique des commit : « git log » et pour le quitter si yen a trop : « q »
