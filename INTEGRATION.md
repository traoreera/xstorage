# Intégration — xstorage

## 1. Placer le plugin

Composant **sandboxed** (voir `plugin.yaml` : `execution_mode: sandboxed`)
— à placer dans le dossier des plugins de votre app (`plugins/xstorage/`
ou `app/xstorage/` selon la convention déclarée sous `plugins.directory`
dans votre `integration.yaml`).

## 2. Appeler xstorage depuis un autre plugin

```python
class MyPlugin(XCorePlugin):
    async def on_load(self):
        result = await self.call_plugin("xstorage", "xstorage.create", {
            "service": "invoices",
            "prefix": "2026/08",
            "filename": "facture.pdf",
            "content_b64": base64.b64encode(pdf_bytes).decode(),
        })
        if result["status"] == "ok":
            file_id = result["result"]["file_id"]
```

`call_plugin(plugin_name, action, payload)` est fourni par la classe de
base des plugins xcore (`xcore.kernel.api.contract`) — il route vers
`handle(action, payload)` du plugin cible via `ctx.caller`.

## 3. Actions disponibles

### `xstorage.create`
```python
await self.call_plugin("xstorage", "xstorage.create", {
    "service": "avatars",
    "prefix": "users/42",
    "filename": "photo.jpg",
    "content_b64": "...",
    "allowed_ext": [".heic"],   # optionnel — étend la liste blanche par défaut
})
# → {"status": "ok", "result": {"file_id": "...", "path": "...",
#     "size_bytes": ..., "mime_type": "...", "original_name": "photo.jpg"}}
```

### `xstorage.read`
```python
await self.call_plugin("xstorage", "xstorage.read", {
    "service": "avatars", "file_id": "3f9a...", "prefix": "users/42",
})
# → {"status": "ok", "result": {"content_b64": "...", "size_bytes": ...,
#     "mime_type": "...", "original_name": "photo.jpg"}}
```

### `xstorage.exist`
```python
await self.call_plugin("xstorage", "xstorage.exist", {
    "service": "avatars", "file_id": "3f9a...",
})
# → {"status": "ok", "exist": true}
```

### `xstorage.delete`
```python
await self.call_plugin("xstorage", "xstorage.delete", {
    "service": "avatars", "file_id": "3f9a...",
})
# → {"status": "ok", "result": {"deleted": true, "path": "..."}}
```

### `xstorage.list.ext`
```python
await self.call_plugin("xstorage", "xstorage.list.ext", {
    "service": "avatars", "prefix": "users/42",
})
# → {"status": "ok", "files": [{"path": "...", "name": "...",
#     "size_bytes": ...}, ...], "count": N}
```

### `xstorage.original_name`
```python
await self.call_plugin("xstorage", "xstorage.original_name", {
    "service": "avatars", "file_id": "3f9a...",
})
# → {"status": "ok", "original_name": "photo.jpg"}
```

### `xstorage.zip`
```python
await self.call_plugin("xstorage", "xstorage.zip", {
    "service": "avatars", "prefix": "users/42", "output_filename": "export",
})
# → {"status": "ok", "result": {"filename": "export.zip", "path": "...",
#     "size_bytes": ...}}
```

## 4. Isolation service/prefix

Chaque appel doit fournir un `service` (namespace — typiquement le nom du
plugin appelant) : les fichiers sont stockés sous
`data/files/<service>/<prefix>/`. Impossible de sortir de ce dossier via
`..` ou un chemin absolu — `_safe_dir` résout le chemin final et vérifie
qu'il reste sous `data/files/<service>/`.

## 5. Limites connues

- `xstorage.install_module` est déclaré dans `src/ipc.py` mais aucune
  méthode `install_module()` n'existe dans `StorageOperations` — ne pas
  l'appeler avant qu'elle soit implémentée.
- Ce composant n'expose aucune route HTTP lui-même — il est prévu comme
  exécuteur sandboxé appelé par un plugin xstorage "de confiance" (voir la
  description dans `plugin.yaml`).
