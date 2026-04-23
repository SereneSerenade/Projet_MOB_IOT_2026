## Capteurs

### 1) Configuration matérielle requise

Acheter les capteurs appropriés, ainsi que le microcontrôleur et la carte pour assembler le tout.

- L'Arduino Mega 2560 (dans ce cas, un genuino Mega 2560) fonctionne comme le « cerveau » de notre capteur.
  <img width="372" height="199" alt="image" src="https://github.com/user-attachments/assets/3afb9c40-a480-40f5-b7ff-8d4cea9798f6" />


- Nous y installerons une carte Arduino MEGA click shield afin de pouvoir y connecter ultérieurement nos 3 modules « click ». 
 Nous la plaçons sur l'Arduino comme le montre l'image.
<img width="912" height="528" alt="image" src="https://github.com/user-attachments/assets/f7bcbe4c-5a1d-45e4-805d-7949790b3719" />

- Module Wifi ESP click. Grâce à ce module, nous pouvons envoyer les informations reçues par les capteurs au STM32.
  <img width="361" height="480" alt="image" src="https://github.com/user-attachments/assets/e0eb8f92-8f6d-43fe-81e8-0f1099217aae" />

- Module fever click. Important pour mesurer la température ambiante et la température de l'utilisateur.
  <img width="434" height="460" alt="image" src="https://github.com/user-attachments/assets/4bc6c3ce-d486-4d0f-8cb4-b0860931cff5" />

- Module heart 4 rate click, qui nous permet de prendre le pouls de notre patient afin de détecter toute variation grave de son rythme cardiaque.
  
  <img width="329" height="410" alt="image" src="https://github.com/user-attachments/assets/73732f79-b733-4b4b-aeba-40f34fcf34d2" />

  

### 2) Montage

- Enfin, nous assemblons le tout comme indiqué sur l'image.
  
  <img width="380" height="244" alt="image" src="https://github.com/user-attachments/assets/845cb707-5382-4d7a-b586-90179c33dad8" />


### 3) Configuration du logiciel

1) Installer Arduino IDE sur l'ordinateur auquel nos modules seront connectés.
2) Installer les bibliothèques correspondantes
   - Sketch -> Include library -> Manage Libraries... 
   - Rechercher « Sparkfun MAX3010x »
   - Nous l'installons en obtenant ce qui suit
     <img width="921" height="138" alt="image" src="https://github.com/user-attachments/assets/1bc4bc61-c3a1-4b2e-8bd9-0237e6e4d273" />
3) Sélectionnez la plaque appropriée.
   - Arduino Mega or Mega 2560



### 4) Exécuter le code

Copiez et collez le code joint dans le dossier. Nous avons ici la logique suivante :

1. Connexion Wi-Fi
2. Connexion TCP
3. Collecte de données à intervalles de 20 secondes, avec des échantillons toutes les 1,5 seconde
4. Envoi de la moyenne des données après 20 secondes 

    
### 5) Résultats attendus

- Après avoir connecté l'Arduino au PC et allumé le STM32, sélectionnez 9600 bauds dans le moniteur série de l'IDE Arduino.

  Nous avons exécuté le code, vous devriez observer ce qui suit

  1. Starting Wifi...
  Connecting to "Red Wifi" ... OK!
  2. Connecting TCP ... > Connected to Server
  3. [Sampling] Temp: x | BPM: x 
  > Toutes les secondes et demie, un message s'affiche pour indiquer la température et le nombre de battements cardiaques par minute.
  4. TX 20s AVG SENT
  > Après chaque 20s



  
    
