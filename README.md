# Empire sur Northflank

1. Crée un dépôt GitHub privé nommé Empire. Décompresse l’archive et ajoute les fichiers à la racine du dépôt.
2. Sur Northflank, clique sur **Deploy repository**, choisis le dépôt Empire et sa branche principale. Utilise le **Dockerfile** à la racine et un service CPU sur le plan gratuit.
3. Dans les variables d’environnement d’exécution, ajoute **GROQ_API_KEY** avec une clé du compte Groq Free et **EMPIRE_PASSWORD** avec un mot de passe unique. Garde ces deux valeurs dans Northflank.
4. Si nécessaire, configure le port **8080** en **HTTP**, accessible publiquement via l’URL HTTPS de Northflank. Pour une sonde HTTP, utilise **/health**.
5. Ouvre l’URL HTTPS du service et identifie-toi avec le nom **empire** et le mot de passe configuré. Lance une mission pour tester Groq et les six équipes.

Les six équipes et la direction partagent le modèle Groq GPT-OSS 20B. Les quotas gratuits peuvent ralentir ou interrompre une mission. Les champs Objectif et Données vérifiées sont transmis à Groq lors des appels IA.

L’application enregistre ses missions et brouillons dans /app/data. Sans volume persistant, les fichiers peuvent disparaître lors du remplacement du conteneur. Si ton plan propose un volume persistant gratuit, monte-le sur /app/data. Une mission interrompue par un redémarrage du service devra être relancée.
