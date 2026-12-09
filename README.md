[README.md](https://github.com/user-attachments/files/36123250/README.md)
# Gen 5 Save State Fixer

Fixes save states that **freeze when you save or enter an area** in Pokémon **Boundless Black 2**, Black 2, White 2, Black, White and other Gen 5 ROM hacks, when played on **Delta**, **Delta Legacy**, **melonDS for Switch** or any other emulator built on an old melonDS core.

**[▶ Use it in your browser](https://YOUR-USERNAME.github.io/YOUR-REPO/)**: no install, nothing uploaded, works on iPhone.

## The problem

Old melonDS versions have a bug that the C-Gear triggers. The emulated Wi-Fi chip gets stuck in "receiving" mode, and the game then waits on it forever whenever it saves or enters certain areas. Every save state made after that point carries the stuck state with it.

## The fix

A melonDS save state (`MELN` header) is a list of sections: a 4-byte name, a 4-byte length and 8 reserved bytes each. The `WIFI` section starts with 0x2000 bytes of Wi-Fi RAM followed by the Wi-Fi I/O registers. This tool finds the `W_RFStatus` register (I/O offset `0x214`) and, if it's stuck at `1`, sets it to `9` (idle).

That's the same one-byte change the original [gen5statefix](https://nhp.sh/gen5statefix/) tool makes. This version parses the section layout directly and falls back to the original search method for unusual files. Your game data, party and progress aren't touched, and the ROM isn't needed.

## How to use

### In the browser (recommended)
1. Open the page and choose your save state file.
2. Download the fixed file (or tap **Save to Files** on iPhone) and replace the original with it, using the same name.
3. Load the state, **turn the C-Gear off right away**, and save in-game.

The page has step-by-step guides for Delta, Delta Legacy, melonDS on Switch and melonDS on PC.

### Command line
Requires Python 3, with no other dependencies.

```bash
python3 fix_state.py MyState.ml1             # writes MyState.ml1.fixed
python3 fix_state.py --in-place MyState.ml1  # overwrites, keeps MyState.ml1.bak
python3 fix_state.py --check *.ml*           # report only
python3 fix_state.py --force MyState.ml1     # fix even if not stuck at 1
```

Exit codes: `0` fixed (or needs fixing with `--check`), `1` not a melonDS state, `2` doesn't have the bug.

## Hosting your own copy (GitHub Pages)

1. Push this repository to GitHub.
2. Go to **Settings → Pages**, set **Source** to *Deploy from a branch*, then pick `main` and `/ (root)`.
3. The site goes live at `https://<username>.github.io/<repo>/`. Put that link at the top of this README.

`index.html` is a single self-contained file with no build step, no dependencies and no server.

## After fixing

- Keep the C-Gear **off** for the rest of the playthrough, or the bug can come back.
- Save in-game regularly. Save states aren't a replacement for in-game saves.

## Credits

- Original tool: [gen5statefix](https://nhp.sh/gen5statefix/) by Nadia Holmquist Pedersen.
- Original fix: `fix-pokemon-state.c` by RSDuck (melonDS team).
- Register details from the [melonDS](https://github.com/melonDS-emu/melonDS) source.

The melonDS team doesn't support forks such as Delta, so please don't send them reports about this.

This is an unofficial fan tool, not affiliated with Nintendo, Game Freak, The Pokémon Company, melonDS or Delta.

## License

MIT. See [LICENSE](LICENSE).
