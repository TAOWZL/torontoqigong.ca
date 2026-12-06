# torontoqigong.ca

Static site for Toronto Qigong (Wuji Xuan Life Wellness Ltd.), 255 Broadview Ave.

- `src/pages.py`: page copy. `src/build.py`: template, schema, settings (NAP, noindex flag).
- `docs/`: the built site. GitHub Pages serves this folder.

Rebuild after any edit: `python3 src/build.py`, then commit `docs/`.

Launch: set `noindex` to `False` in `src/build.py`, rebuild, push. Then connect Search Console and submit at search.brave.com.

seats_note in src/build.py drops itself from every page and prints a warning when older than 60 days. Run `python3 src/build.py --strict` to fail the build instead. After the owner confirms the number of open places, update seats_note and its date.
