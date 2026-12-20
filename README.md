# duplicate-file-finder

Find duplicate files by **content** (SHA-256), see how much space the extra
copies waste — and delete nothing. Read-only by design, zero dependencies.

Same name does not mean same file, and same file often hides under different
names (`photo.jpg`, `photo (1).jpg`, `IMG_copy.jpg`). This tool groups files
by size first, then hashes only same-size candidates, so big folders scan fast.

## Try it in 1 minute

```bash
git clone https://github.com/kangrian07-wq/duplicate-file-finder
cd duplicate-file-finder
python3 duplicate_file_finder.py ~/Downloads ~/Pictures
```

Example output:

```text
3 copies x 2.4 MB (wasted 4.8 MB)  sha256:9f2c41aa07b1...
  /home/you/Downloads/photo.jpg
  /home/you/Pictures/photo (1).jpg
  /home/you/Pictures/backup/photo.jpg

1 duplicate group(s), 4.8 MB wasted. Nothing was deleted.
```

## Options

- `--min-size N` — ignore files smaller than N bytes
- `--json` — machine-readable output for scripts

Symlinks are skipped by default. Empty files are ignored (`--min-size 1`).

## Tests

```bash
python3 -m unittest -v
```

## License

MIT
