# Plan d'Amélioration de Think-With-MCPs

Ce document détaille les axes d'amélioration identifiés pour le projet.

## 1. Architecture Asynchrone
Le projet actuel est synchrone. Pour gérer efficacement les serveurs MCP et les requêtes web multiples, le passage à `asyncio` est recommandé.
- Convertir `WebRetriever.search` en `async`.
- Convertir `MCPClientManager` pour gérer des sessions asynchrones.
- Mettre à jour `ThinkWithMCPsAgent.run` en `run_async`.

## 2. Intégration Réelle de MCP
Remplacer le placeholder par une implémentation fonctionnelle basée sur le SDK officiel.
- Utiliser la bibliothèque `mcp` (`mcp[cli]`) pour la gestion des sessions et des transports.
- Implémenter le support du transport `stdio` pour lancer des serveurs locaux.
- Gérer le cycle de vie des serveurs (connexion asynchrone, fermeture propre).
- Mapper les appels `tool:server/tool input` vers `session.call_tool`.

## 3. Amélioration de la Recherche Web
Passer de l'API "Instant Answer" limitée à une recherche complète.
- Utiliser la bibliothèque `duckduckgo-search` pour obtenir des snippets plus riches et plus nombreux.
- Implémenter la récupération asynchrone avec `httpx` pour les appels API optionnels (si configurés).

## 4. Consensus plus robuste
Améliorer l'algorithme de regroupement des réponses.
- Utiliser `difflib.SequenceMatcher` (standard library) pour calculer la similarité entre les snippets.
- Regrouper les sources qui disent "la même chose" même si le texte n'est pas identique au caractère près.
- Pondérer le consensus par le nombre de sources uniques et la cohérence textuelle.

## 5. CLI et Ergonomie
- Ajouter une barre de progression ou des logs plus détaillés en mode `thinking`.
- Améliorer le formatage de sortie (Markdown).

## 6. Tests et CI
- Ajouter des tests unitaires pour chaque composant.
- Ajouter des mocks pour les serveurs MCP et les réponses Web.
