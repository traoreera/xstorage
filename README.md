# xstorage

Plugin xcore de stockage fichiers **sandboxé** — toutes les opérations d'I/O
sont strictement isolées dans `data/files/<service>/<prefix>/`. Composant
exécuté en `execution_mode: sandboxed` (voir `plugin.yaml`), pensé pour être
appelé depuis un plugin de confiance, jamais exposé directement en HTTP.

## Fonctionnalités

- Écriture de fichiers avec validation d'extension (liste blanche/noire) et
  détection MIME par magic bytes
- Lecture, vérification d'existence, suppression
- Listing par service/préfixe
- Récupération du nom de fichier original
- Archivage ZIP d'un préfixe entier
- Isolation stricte par `service` + `prefix` — impossible de sortir de
  `data/files/<service>/` (résolution de chemin vérifiée dans `_safe_dir`)
- Noms de fichiers assainis (unicode → ascii, caractères dangereux filtrés)
  et stockés sous `<uuid_hex>_<nom_sanitisé>`

## Actions IPC

Toutes les actions sont enregistrées via `@action(...)` (voir `src/ipc.py`)
et s'appellent avec `call_plugin("xstorage", "<action>", payload)` depuis un
autre plugin xcore — détail complet dans [INTEGRATION.md](INTEGRATION.md).

| Action | Payload | Description |
|---|---|---|
| `xstorage.create` | `service, prefix, filename, content_b64, allowed_ext?` | Écrit un fichier (contenu base64) |
| `xstorage.read` | `service, file_id, prefix?` | Lit un fichier, retourne le contenu en base64 |
| `xstorage.exist` | `service, file_id, prefix?` | Vérifie l'existence d'un fichier |
| `xstorage.delete` | `service, file_id, prefix?` | Supprime un fichier |
| `xstorage.list.ext` | `service, prefix?` | Liste les fichiers d'un service/préfixe |
| `xstorage.original_name` | `service, file_id, prefix?` | Récupère le nom de fichier original |
| `xstorage.zip` | `service, prefix, output_filename?` | Zippe tous les fichiers d'un préfixe |

## Sécurité

- Extensions bloquées d'office (exécutables, scripts) : `.exe`, `.bat`,
  `.sh`, `.py`, `.js`, `.php`, etc. — voir `src/config.py::_BLOCKED_EXT`
- Extensions autorisées par défaut : documents, images, archives —
  extensible par appel via `allowed_ext`
- `execution_mode: sandboxed` (voir `plugin.yaml`) : imports Python limités
  à une liste blanche, accès filesystem restreint à `data/` (lecture/
  écriture), `src/` interdit en lecture
- Chaque fichier écrit reçoit un `file_id` (UUID hex 32) qui sert de clé de
  recherche — le nom original n'est jamais utilisé comme chemin direct

## Structure

```
xstorage/
├── plugin.yaml       # Manifeste (sandboxed, permissions xstorage.*)
├── src/
│   ├── main.py        # Plugin(IPCCommands) — point d'entrée
│   ├── ipc.py          # Déclaration des actions @action('xstorage.*')
│   ├── operations.py   # Logique métier (write/read/delete/list/zip)
│   ├── core.py          # StorageBase — résolution sûre des chemins
│   ├── config.py         # Listes d'extensions, magic bytes
│   ├── schemas.py         # Modèles Pydantic des payloads
│   └── utils.py            # sanitize_filename, detect_mime
```

## Limite connue

`xstorage.install_module` est déclaré dans `src/ipc.py`
(`@action('xstorage.install_module')`) mais aucune méthode
`install_module()` n'est implémentée dans `StorageOperations`/`StorageBase`
— l'appeler lève actuellement une `AttributeError`. À implémenter avant
d'exposer cette action.
