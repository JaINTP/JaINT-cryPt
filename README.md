# JaiNT-cryPt

JaiNT-cryPt is a modular codec toolkit aimed at bug-bounty workflows. It provides
three front ends built on a shared strategy/registry runner:

- **`jaint-crypt`** – Unix-style filter that prints only the transformed value.
- **`jaint-crypt-cli`** – Rich table viewer that can run multiple operations.
- **`jaint-crypt-tui`** – Textual TUI with history and command palette.

![Placeholder](docs/images/banner.png)

## Installation

```bash
uv venv
uv pip install -e .
```

## `jaint-crypt` – single-operation filter

Runs a single encode/decode and prints only the result. Useful for piping and
shell scripting.

**Options**

- `--op <key>` – operation to run (required unless `--list-ops`).
- `--decode` – run the decoder instead of the encoder.
- `--from-file <path>` – read input from file.
- `--no-newline` – suppress trailing newline.
- `--list-ops [keys|json|table]` – list supported operations and exit.
- `--save` – store result in history database.
- `--name` / `--tag` – optional annotations for saved entries.

**Examples**

```bash
echo 'alert(1)' | jaint-crypt --op url
jaint-crypt --op b64 'hello world'
```

![Placeholder](assets/unix-filter.png)

## `jaint-crypt-cli` – Rich table viewer

Renders multiple operations in a formatted table using [Rich](https://rich.readthedocs.io/).

**Options**

- `--list-ops [keys|json|table|rich]` – list operations and exit.
- `--decode` – run decoders instead of encoders.
- Dynamic flags `--url`, `--b64`, etc. – include specific operations.
- `--from-file`, `--name`, `--tag` – same as `jaint-crypt`.

**Examples**

```bash
jaint-crypt-cli 'payload'
jaint-crypt-cli --decode --b64 --hex '74657374'
```

![Placeholder](assets/rich-cli.png)

## `jaint-crypt-tui` – Textual interface

Interactive Textual app with command palette and persistent history.

**Example**

```bash
jaint-crypt-tui
```

![Placeholder](assets/tui.png)

## History

Results can be stored in a SQLite database located at
`~/.jaint_crypt/history.db`. Use `--save` or the TUI to persist entries.

## Development

Run formatters before committing changes:

```bash
ruff check .
black .
```

## TODO:

- [ ] Implement more codecs.
- [ ] Add the ability to navigate and delete saved operations. 