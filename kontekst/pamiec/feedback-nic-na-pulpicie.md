---
name: feedback-nic-na-pulpicie
description: "Od 30.11.2026 agenci OpenBot nic nie zapisują na pulpicie, w Dokumentach ani w Pobranych; surówki kopiują do OpenBot, projekty i eksporty trzymają w /Users/jd/OpenBot"
metadata:
  node_type: memory
  type: feedback
  modified: 2026-11-30T12:00:00.000Z
---

30.11.2026 Jakub (przez COO i Personal Brand Managera) ustalił stałą zasadę: agenci nie tworzą ani nie zapisują niczego na pulpicie (`~/Desktop`), w `~/Documents` ani w `~/Downloads`. Pliki robocze, eksporty, zrzuty, pobrane materiały i kopie repozytoriów trzymają w `/Users/jd/OpenBot` (folder agenta, `Shared`, `Robocze`). `/tmp` nie służy do kopii, które mają przetrwać. Rozstrzygnięcie COO z tego samego dnia: `~/Desktop/Montażysta AI` i `~/Desktop/Jakub Marka osobista` to foldery Jakuba, agenci tylko z nich czytają i kopiują do OpenBot; nie przenoszą też niczego między ich podfolderami. Wyjątek do odczytu: `~/Desktop/Zdjęcia do karuzel (wrzucaj tutaj)`.

**How to apply:**
- `Surówki/nie zmontowane/` to skrzynka Jakuba. Nowe nagranie kopiuj pojedynczo do `/Users/jd/OpenBot/Shared/PersonalBrand/surowki/` (`cp -c`: klon APFS na tym samym dysku, nie zajmuje miejsca) i pracuj na kopii. Obsłużone nagranie wpisz na listę agenta (plik w jego folderze w OpenBot), zamiast przenosić plik do `zmontowane/`.
- Projekt montażu zakładaj w folderze agenta w `/Users/jd/OpenBot/Agents/<agent>/projekty/<nazwa nagrania>/`, z `VIDEO` w `aroll.py` na kopię. Skrypty liczą ścieżkę projektu od siebie (`Path(__file__)`), więc projekt działa w każdym miejscu.
- Eksport rolki personal brand: `/Users/jd/OpenBot/Shared/PersonalBrand/eksporty/Rolki/Nieopublikowane/<RRRR-MM-DD Tytuł>/`; po zaplanowaniu i publikacji folder przenosi się tylko tam (`Zaplanowane/`, `Opublikowane/`). Social Media Manager bierze pliki stamtąd.
- Muzykę, SFX, zdjęcie profilowe i referencje z `~/Desktop/Montażysta AI` skrypty dalej tylko czytają. Pobrane grafiki zapisuj w `/Users/jd/OpenBot/Shared/PersonalBrand/grafiki/`.
- Dysk 30.11.2026: ok. 10 GB wolne (98% zajęte). Kopię surówki usuń z OpenBot po zatwierdzonym eksporcie; oryginał zostaje u Jakuba.
