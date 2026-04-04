# wexample-runner — Guide de développement

## Concept

Un **runner** est un environnement d'exécution abstrait. Il encapsule la capacité d'exécuter des commandes, transférer des fichiers, et gérer un cycle de vie, indépendamment de la nature de l'environnement (local, Docker, SSH, etc.).

L'objectif est de fournir une syntaxe générique dont tous les packages wexample peuvent profiter, sans dépendance à filestate ou aux couches applicatives.

---

## Architecture

### `AbstractRunner`

Classe de base abstraite. Définit le contrat commun :

```
lifecycle   : build() / start() / stop() / destroy()
execution   : execute(cmd) → RunnerResult
transfer    : upload(local_path, remote_path) / download(remote_path, local_path)
properties  : is_running / is_built / is_ephemeral
context mgr : __enter__ / __exit__ (pour usage avec `with runner:`)
```

### Implémentations

| Classe | Description |
|--------|-------------|
| `LocalRunner` | Exécution sur la machine locale via subprocess. Utile pour uniformiser l'API même en local. |
| `DockerRunner` | Exécution dans un container Docker. Gère build d'image, création, démarrage, arrêt, destruction. Supporte volumes, variables d'env, working directory. |
| `SshRunner` | Exécution sur un serveur distant via SSH (paramiko). Supporte clé privée, mot de passe, port custom. |

### `RunnerResult`

Dataclass simple retournée par `execute()` :
```python
@dataclass
class RunnerResult:
    stdout: str
    stderr: str
    exit_code: int

    def is_success(self) -> bool: ...
    def raise_on_error(self) -> None: ...
```

### `RunnerRegistry`

Registre global des runners déclarés par les packages. Permet :
- Enregistrement d'un runner par nom/type
- Lookup par nom
- Listing de l'état de tous les runners connus
- Base pour des commandes de gestion futures (`status`, `rebuild`, `clean`)

---

## Lifecycle

Chaque runner suit ce cycle :

```
[absent] → build() → [built] → start() → [running] → stop() → [built] → destroy() → [absent]
```

- `build()` — prépare l'environnement (build image Docker, vérification SSH, etc.). No-op si déjà built.
- `start()` — démarre l'environnement. No-op si déjà running.
- `stop()` — arrête sans détruire. L'environnement peut être redémarré.
- `destroy()` — supprime complètement (container + image pour Docker, etc.).
- `ensure_running()` — méthode de confort : build + start si nécessaire.

### Mode éphémère

Si `ephemeral=True`, le runner se détruit automatiquement à la sortie du context manager :

```python
with DockerRunner(image="wex-php-roave", ephemeral=True) as runner:
    result = runner.execute(["php", "-v"])
# container détruit automatiquement ici
```

---

## Dépendances

Volontairement minimales — pas de dépendance à filestate, wex-addon-app, etc. :

- `wexample-helpers` — shell_run, helpers docker bas niveau
- `paramiko` — SSH (optionnel, importé uniquement par SshRunner)

---

## Roadmap

### Phase 1 — Socle
- [ ] Créer le package `wexample-runner` dans `PACKAGES/PYTHON/packages/runner/`
- [ ] Implémenter `AbstractRunner` + `RunnerResult`
- [ ] Implémenter `LocalRunner`
- [ ] Implémenter `DockerRunner` (remplace la logique dupliquée dans `WithDockerOptionMixin` et `PhpPackageWorkdir`)
- [ ] Implémenter `RunnerRegistry`

### Phase 2 — SSH
- [ ] Implémenter `SshRunner` (via paramiko)
- [ ] Support upload/download pour SSH et Docker

### Phase 3 — Intégration
- [ ] Migrer `WithDockerOptionMixin` pour utiliser `DockerRunner`
- [ ] Migrer `PhpPackageWorkdir._ensure_roave_container()` pour utiliser `DockerRunner`
- [ ] Ajouter `get_docker_services()` sur les addons pour déclaration dans le registre

### Phase 4 — Commandes de gestion (futur)
- [ ] `app::runner/status` — liste tous les runners connus et leur état
- [ ] `app::runner/rebuild [name]` — rebuild un runner
- [ ] `app::runner/clean` — détruit tous les runners inutilisés
