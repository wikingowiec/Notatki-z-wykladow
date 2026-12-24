"""Angielskie tłumaczenia interfejsu: polski tekst z kodu → angielski (zob. i18n.py).

Brakujące wpisy wypisuje: python _internal/tools/i18n_check.py --stub
Parametry w nawiasach klamrowych ({n}, {title}…) muszą zostać takie same jak w tekście polskim."""

EN: dict[str, str] = {
    # ------------------------------------------------------------------ pasek boczny, okno główne
    "Nowa notatka": "New note",
    "Nowa notatka – nagranie albo pliki": "New note – recording or files",
    "Nowa notatka z nagrania, wideo albo zdjęć slajdów": "New note from a recording, video or photos of slides",
    "Nowa notatka z plików": "New note from files",
    "Nowa notatka z ostatnimi ustawieniami ({keys})": "New note with the last settings ({keys})",
    "\nNagrywanie zacznie się dopiero po kliknięciu przycisku nagrywania.":
        "\nRecording starts only when you click the record button.",
    "{keys} — ustawienia jak ostatnio ({q})": "{keys} — same settings as last time ({q})",
    "{keys} — ustawienia jak ostatnio": "{keys} — same settings as last time",
    "Wróć do nagrywania": "Back to recording",
    "Nagrywanie {tm} – wróć do nagrywania": "Recording {tm} – back to recording",
    "Nagrywanie": "Recording",
    "Pauza": "Paused",
    "AI PRACUJE W TLE": "AI WORKING IN THE BACKGROUND",
    "{x}% · zostało ok. {fmt_left}": "{x}% · about {fmt_left} left",
    "minuta": "a minute",
    "Ustawienia": "Settings",
    "Biblioteka": "Library",
    "Wszystkie wykłady": "All lectures",
    "Bez przedmiotu": "No subject",
    "Nauka": "Study",
    "Fiszki": "Flashcards",
    "Fiszka": "Flashcard",
    "Zapytaj": "Ask",
    "Egzamin próbny": "Practice exam",
    "Zacznij serię nauki": "Start a streak",
    "nowa wersja": "new version",
    "Ustawienia – dostępna wersja {ver}": "Settings – version {ver} available",
    "Trwa nagrywanie": "Recording in progress",
    "Najpierw zakończ bieżące nagrywanie.": "Stop the current recording first.",
    "Trwa zadanie": "Task in progress",
    "Poczekaj, aż skończy się przetwarzanie tego wykładu.": "Wait until this lecture has finished processing.",
    "Trwa nagrywanie – zaktualizuj po jego zakończeniu.": "Recording in progress – update when it's finished.",
    "Trwa: {name}. Zaktualizuj, gdy się skończy.": "In progress: {name}. Update when it's done.",
    "Zakończyć nagrywanie i zamknąć aplikację? Nagranie zostanie zapisane.":
        "Stop recording and close the app? The recording will be saved.",
    "Trwa: {name}. Przerwać i zamknąć?": "In progress: {name}. Stop it and close?",
    "Nie rozpoznano mowy": "No speech recognized",
    "W nagraniu nie rozpoznano mowy. Sprawdź, czy wybrano właściwe źródło dźwięku – pasek poziomu powinien się "
    "ruszać, gdy prowadzący mówi.":
        "No speech was recognized in the recording. Check that the right audio source is selected – the level bar "
        "should move when the lecturer speaks.",
    "Odzyskane nagranie": "Recovered recording",
    "Generowanie notatek dla „{title}” zostało przerwane (aplikacja się zamknęła).\n\nWygenerować notatki teraz?":
        "Generating notes for “{title}” was interrupted (the app closed).\n\nGenerate the notes now?",
    "Aplikacja została zamknięta w trakcie nagrywania „{title}”.\n\nNagranie ({fmt_time}) zostało uratowane. ":
        "The app closed while recording “{title}”.\n\nThe recording ({fmt_time}) was saved. ",
    "Dokończyć transkrypcję i zrobić notatki?": "Finish the transcript and make notes?",
    "Zrobić teraz notatki?": "Make notes now?",

    # ------------------------------------------------------------------ Ctrl+K
    "nagranie albo pliki": "recording or files",
    "nauka z powtórkami": "spaced repetition",
    "pytania do notatek": "questions about your notes",
    "sprawdź się": "test yourself",
    "Szukaj wykładu, tematu albo ekranu…": "Search lectures, topics or screens…",
    "↑ ↓ wybór · Enter otwórz · Esc zamknij": "↑ ↓ select · Enter open · Esc close",
    "Ekran": "Screen",
    "Wykład": "Lecture",
    "Temat": "Topic",
    "Nic nie pasuje – spróbuj innego słowa.": "No matches – try another word.",

    # ------------------------------------------------------------------ kontrolki, stany wykładu
    "Gotowe": "Done",
    "Bez notatek": "No notes",
    "W toku": "In progress",
    "Błąd": "Error",
    "Przedmiot": "Subject",
    "Profil {title}": "{title} profile",
    "POLECANY": "RECOMMENDED",

    # ------------------------------------------------------------------ profile sprzętu (perf.py)
    "Lekki": "Light",
    "Zrównoważony": "Balanced",
    "Pełna moc": "Full power",
    "Laptop albo komputer bez mocnej karty graficznej": "Laptop or PC without a powerful graphics card",
    "Karta graficzna NVIDIA z 8 GB pamięci": "NVIDIA graphics card with 8 GB of memory",
    "Karta graficzna NVIDIA z 12 GB pamięci lub więcej": "NVIDIA graphics card with 12 GB of memory or more",
    "Mniejsze modele, bez notatek na żywo i bez opisywania obrazów na slajdach. Notatki powstają po wykładzie – "
    "spokojnie, bez zacinania komputera.":
        "Smaller models, no live notes and no image descriptions for slides. Notes are created after the lecture – "
        "calmly, without slowing your computer down.",
    "Szybszy model mowy, notatki na żywo i gotowe fragmenty z nagrywania zostają w notatce – po wykładzie dopisuje "
    "się tylko reszta.":
        "Faster speech model and live notes; parts written during the recording stay in the note – only the rest is "
        "added after the lecture.",
    "Najdokładniejsze rozpoznawanie mowy, większy kontekst i dokładniejsze opisy slajdów. Po wykładzie cała notatka "
    "powstaje od nowa mocniejszym modelem.":
        "Most accurate speech recognition, larger context and more detailed slide descriptions. After the lecture "
        "the whole note is rewritten by a stronger model.",
    "Mac z 8 GB pamięci": "Mac with 8 GB of memory",
    "Mac z 16–24 GB pamięci": "Mac with 16–24 GB of memory",
    "Mac z 32 GB pamięci lub więcej": "Mac with 32 GB of memory or more",
    "Mniejsze modele i bez opisywania obrazów na slajdach. Notatki powstają spokojnie, bez zacinania Maca.":
        "Smaller models and no image descriptions for slides. Notes are created calmly, without slowing your Mac down.",
    "Szybki i dokładny model mowy, mocniejszy model notatek i opisy obrazów na slajdach.":
        "Fast and accurate speech model, a stronger notes model and image descriptions for slides.",
    "Najdokładniejsze rozpoznawanie mowy, większy kontekst i dokładniejsze opisy slajdów – cała notatka mocniejszymi "
    "modelami.":
        "Most accurate speech recognition, larger context and more detailed slide descriptions – the whole note by "
        "stronger models.",
    "Procesor": "Processor",
    "bez osobnej karty graficznej": "no dedicated graphics card",
    "{x:.0f} GB pamięci wspólnej": "{x:.0f} GB unified memory",
    "GPU {n} rdzeni": "{n}-core GPU",
    "Mac ma {r} GB pamięci wspólnej – zmieszczą się największe modele.":
        "Your Mac has {r} GB of unified memory – the largest models will fit.",
    "Mac ma {r} GB pamięci wspólnej – wystarczy na mocniejszy model notatek.":
        "Your Mac has {r} GB of unified memory – enough for a stronger notes model.",
    "Mac ma {r} GB pamięci wspólnej – większe modele zwalniałyby komputer.":
        "Your Mac has {r} GB of unified memory – larger models would slow it down.",
    "Karta NVIDIA ma {gb} pamięci – zmieszczą się największe modele.":
        "Your NVIDIA card has {gb} of memory – the largest models will fit.",
    "Karta NVIDIA ma {gb} pamięci – wystarczy na szybki model mowy i notatki na żywo.":
        "Your NVIDIA card has {gb} of memory – enough for the fast speech model and live notes.",
    "Karta NVIDIA ma tylko {gb} pamięci – większe modele zwalniałyby komputer.":
        "Your NVIDIA card has only {gb} of memory – larger models would slow the computer down.",
    "Nie ma karty NVIDIA, więc rozpoznawanie mowy i notatki liczy procesor.":
        "There's no NVIDIA card, so the processor handles speech recognition and notes.",

    # ------------------------------------------------------------------ zgody macOS
    "Zgoda udzielona": "Allowed",
    "Brak zgody": "Not allowed",
    "macOS jeszcze nie pytał": "macOS hasn't asked yet",
    "Zezwól…": "Allow…",
    "Otwórz Ustawienia systemowe": "Open System Settings",
    "Uruchom ponownie": "Restart",
    "macOS włącza nagrywanie ekranu dopiero po ponownym uruchomieniu aplikacji":
        "macOS turns on screen recording only after the app restarts",
    " Kliknij „Zezwól…”, a jeśli macOS nie zapyta – ": " Click “Allow…”, and if macOS doesn't ask – ",
    " macOS zapyta o zgodę przy pierwszym nagrywaniu – możesz zezwolić już teraz.":
        " macOS will ask for permission on the first recording – you can allow it now.",

    # ------------------------------------------------------------------ Ustawienia
    "Wygląd": "Appearance",
    "Motyw zmienia kolory, fonty i zaokrąglenia. Zmiana działa od razu.":
        "The theme changes colors, fonts and corner rounding. Takes effect immediately.",
    "Motyw {x}": "{x} theme",
    "Tryb": "Mode",
    "Jak system": "System",
    "Jasny": "Light",
    "Ciemny": "Dark",
    "Jasny – papier, ciemny – tablica. „Jak system” – zgodnie z {system_name}.":
        "Light – paper, dark – blackboard. “System” follows {system_name}.",
    "Ogólne": "General",
    "Zmiana działa po ponownym uruchomieniu aplikacji.": "Takes effect after restarting the app.",
    "Zapisano – nowy język będzie widoczny po ponownym uruchomieniu aplikacji.":
        "Saved – the new language will appear after restarting the app.",
    "Rozmiar interfejsu": "Interface size",
    "100% – domyślny": "100% – default",
    "Większy na dużym monitorze, mniejszy na małym ekranie. Działa po ponownym uruchomieniu.":
        "Larger on a big monitor, smaller on a small screen. Takes effect after a restart.",
    "Zapisano – nowy rozmiar będzie widoczny po ponownym uruchomieniu aplikacji.":
        "Saved – the new size will appear after restarting the app.",
    "Folder biblioteki": "Library folder",
    "Zmień…": "Change…",
    "Otwórz": "Open",
    "Cel dzienny": "Daily goal",
    " fiszek": " cards",
    "Ile fiszek dziennie chcesz powtórzyć – pierścień na ekranie Fiszki.":
        "How many cards you want to review each day – the ring on the Flashcards screen.",
    "Notatki po nagraniu": "Notes after recording",
    "Po zakończeniu nagrania automatycznie twórz notatki i podsumowanie (fiszki – gdy przy nagraniu "
    "włączysz „Zrób fiszki z tego wykładu”).":
        "Automatically create notes and a summary when a recording ends (flashcards too, if you turn on "
        "“Make flashcards from this lecture” when recording).",
    "Wydajność": "Performance",
    "Profil dobiera modele i tryby pracy do mocy komputera. Pojedyncze ustawienia możesz potem zmieniać niżej – "
    "wtedy profil zmienia się na „Własne”.":
        "A profile matches models and modes to your computer's power. You can change individual settings below – "
        "the profile then becomes “Custom”.",
    "Twój komputer": "Your computer",
    "Sprawdzam sprzęt…": "Checking hardware…",
    "Sprawdź ponownie": "Check again",
    "Nie udało się sprawdzić sprzętu.": "Couldn't check the hardware.",
    "{describe}<br>Polecany profil: <b>{x}</b>. {why}": "{describe}<br>Recommended profile: <b>{x}</b>. {why}",
    "Profil": "Profile",
    "Pobierz brakujące": "Download missing",
    "Do pobrania ok. {fmt_gb}": "About {fmt_gb} to download",
    "<b>Własne ustawienia</b> – coś zmieniono ręcznie. Kliknij profil, żeby wrócić do gotowego zestawu.":
        "<b>Custom settings</b> – something was changed manually. Click a profile to go back to a preset.",
    "Do pobrania: {items} – ok. {size}.": "To download: {items} – about {size}.",
    "model mowy {whisper_model}": "speech model {whisper_model}",
    "model mowy {whisper}…": "speech model {whisper}…",
    "Wszystkie modele są pobrane.": "All models are downloaded.",
    "Ollama nie działa – modele AI pobiorą się, gdy ją uruchomisz.":
        "Ollama isn't running – AI models will download once you start it.",
    "Transkrypcja": "Transcription",
    "Rozpoznawanie mowy (Whisper) działa lokalnie na komputerze.": "Speech recognition (Whisper) runs locally on "
                                                                   "your computer.",
    "Język wykładów": "Lecture language",
    "Język, w którym mówi prowadzący. Transkrypcja zawsze zostaje w tym języku – język notatek ustawisz w „Notatki "
    "AI”.":
        "The language the lecturer speaks. The transcript always stays in this language – set the notes language "
        "under “AI notes”.",
    "Wykryj automatycznie": "Detect automatically",
    "Polski": "Polish",
    "Angielski": "English",
    "Niemiecki": "German",
    "Hiszpański": "Spanish",
    "Francuski": "French",
    "Model": "Model",
    "large-v3 – najdokładniejszy": "large-v3 – most accurate",
    "large-v3-turbo – szybszy": "large-v3-turbo – faster",
    "medium – słabsze karty": "medium – weaker GPUs",
    "small – najszybszy": "small – fastest",
    "Dokładniejszy model = lepszy tekst, ale wolniejsza transkrypcja.":
        "A more accurate model = better text, but slower transcription.",
    "Dokładniejszy model = lepszy tekst, ale większe obciążenie karty.":
        "A more accurate model = better text, but more load on the graphics card.",
    "Dokładność": "Accuracy",
    "Szybko": "Fast",
    "Zrównoważona": "Balanced",
    "Najdokładniej": "Most accurate",
    "„Szybko” rozpoznaje mowę ok. 2× szybciej kosztem drobnych pomyłek.":
        "“Fast” recognizes speech about 2× faster at the cost of small mistakes.",
    "Urządzenie": "Device",
    "Automatycznie": "Automatic",
    "Karta graficzna (CUDA)": "Graphics card (CUDA)",
    "Na Macu mowę rozpoznaje procesor (rdzenie wydajnościowe).":
        "On a Mac, speech is recognized by the processor (performance cores).",
    "Fragment na żywo co": "Live chunk every",
    "Co ile sekund dopisywać tekst podczas wykładu.": "How often (in seconds) to add text during the lecture.",
    "Karta graficzna": "Graphics card",
    "Nie sprawdzono": "Not checked",
    "Sprawdź": "Check",
    "Działa – transkrypcja na karcie graficznej.": "Works – transcription runs on the graphics card.",
    "Nie wykryto karty NVIDIA – użyty zostanie procesor.": "No NVIDIA card detected – the processor will be used.",
    "Błąd: {e}": "Error: {e}",
    "Wykrywanie slajdów": "Slide detection",
    "Próg zmiany slajdu": "Slide change threshold",
    "Jaka część obrazu musi się zmienić. Łapie za dużo – zwiększ. Gubi slajdy – zmniejsz.":
        "How much of the image must change. Catching too much – increase. Missing slides – decrease.",
    "Slajd musi stać przez": "Slide must stay for",
    "Chroni przed zapisywaniem przejść i animacji.": "Prevents saving transitions and animations.",
    "Sprawdzaj ekran co": "Check the screen every",
    "Odczytuj tekst ze slajdów": "Read text from slides",
    "OCR {x} – treść slajdów trafia do notatek.": "{x} OCR – slide text goes into the notes.",
    "Dźwięk": "Audio",
    "Zmień, jeśli przy nagrywaniu wybranej aplikacji pasek poziomu dźwięku stoi w miejscu.":
        "Change this if the audio level bar doesn't move when recording the selected app.",
    " „Automatycznie” = Core Audio (macOS 14.4+), a gdy się nie uda – ScreenCaptureKit.":
        " “Automatic” = Core Audio (macOS 14.4+), falling back to ScreenCaptureKit.",
    "Przechwytywanie aplikacji": "App audio capture",
    "Wbudowany (WASAPI)": "Built-in (WASAPI)",
    "wyłączony": "off",
    "Autostop po ciszy": "Auto-stop after silence",
    "Gdy tyle minut nic nie słychać albo zamkniesz aplikację z wykładem, nagrywanie zakończy się po 60 s (możesz "
    "to anulować).":
        "If nothing is heard for this many minutes or you close the lecture app, recording stops after 60 s (you "
        "can cancel it).",
    "Zgody macOS": "macOS permissions",
    "macOS pyta o zgodę osobno na mikrofon, dźwięk aplikacji i nagrywanie ekranu. Wszystko zostaje na tym Macu.":
        "macOS asks separately for the microphone, app audio and screen recording. Everything stays on this Mac.",
    "Sprawdzanie…": "Checking…",
    "Odśwież": "Refresh",
    "Pobierz": "Download",
    "8 tys. tokenów": "8K tokens",
    "16 tys. tokenów": "16K tokens",
    "32 tys. tokenów": "32K tokens",
    "Notatki AI": "AI notes",
    "Bielik 11B – polski model (polecany), ~7 GB": "Bielik 11B – Polish model (recommended), ~7 GB",
    "Gemma 3 12B – bardzo dobry polski, ~8 GB": "Gemma 3 12B – very good multilingual, ~8 GB",
    "Qwen3 14B – mocny, ~9 GB": "Qwen3 14B – strong, ~9 GB",
    "Bielik 4.5B – lżejszy i szybszy, ~5 GB": "Bielik 4.5B – lighter and faster, ~5 GB",
    "Qwen3-VL 8B – czyta schematy, wykresy i wzory (polecany), ~6 GB":
        "Qwen3-VL 8B – diagrams, charts, formulas (recommended), ~6 GB",
    "Gemma 3 12B – dobry polski, ~8 GB": "Gemma 3 12B – good multilingual, ~8 GB",
    "Qwen3-VL 4B – szybszy, słabsze karty, ~3 GB": "Qwen3-VL 4B – faster, weaker GPUs, ~3 GB",
    "Stan": "Status",
    "Gotowe – oba modele są pobrane.": "Ready – both models are downloaded.",
    "Ollama działa, ale brakuje modelu: ": "Ollama is running, but a model is missing: ",
    "(do pobrania)": "(to download)",
    "Pobieranie: {status}": "Downloading: {status}",
    "Język notatek": "Notes language",
    "Jak wykład": "Same as lecture",
    "Domyślny język notatek, fiszek i podsumowania. „Jak wykład” – w języku, w którym mówi prowadzący. Inny język: "
    "terminy fachowe dostaną oryginał w nawiasie, a cytaty i definicje słowo w słowo zostaną w oryginale. Możesz to "
    "zmienić przy każdej notatce.":
        "Default language of notes, flashcards and the summary. “Same as lecture” – the language the lecturer speaks. "
        "Another language: technical terms get the original in brackets, and verbatim quotes and definitions stay in "
        "the original. You can change it for each note.",
    "Model notatek (po wykładzie)": "Notes model (after the lecture)",
    "Mocniejszy model – pełna notatka, podsumowanie, fiszki, pytania i egzaminy.":
        "The stronger model – full note, summary, flashcards, questions and exams.",
    "Model na żywo (w trakcie)": "Live model (during the lecture)",
    "Lżejszy model do notatek w trakcie nagrywania – zostawia miejsce na karcie dla rozpoznawania mowy. Po "
    "zakończeniu notatka powstaje od nowa mocniejszym modelem.":
        "A lighter model for notes while recording – leaves room on the graphics card for speech recognition. "
        "Afterwards the note is rewritten by the stronger model.",
    "Notatki i pytania na żywo": "Live notes and questions",
    "Szybkie zakończenie": "Quick finish",
    "Fragmenty napisane w trakcie nagrywania zostają w notatce – po wykładzie dopisuje się tylko reszta, fiszki i "
    "podsumowanie. Dużo szybciej, ale te fragmenty pisał lżejszy model.":
        "Parts written during the recording stay in the note – after the lecture only the rest, flashcards and the "
        "summary are added. Much faster, but those parts were written by the lighter model.",
    "Opisuj obrazy na slajdach": "Describe images on slides",
    "Model do slajdów (widzi obrazy)": "Slide model (sees images)",
    "Pobiera się sam przy pierwszym użyciu.": "Downloads automatically on first use.",
    "Fiszek na fragment wykładu": "Cards per lecture part",
    "Kontekst modelu": "Model context",
    "Więcej = model widzi dłuższe fragmenty, ale zużywa więcej pamięci karty.":
        "More = the model sees longer passages, but uses more graphics memory.",
    "Adres serwera Ollama": "Ollama server address",
    "Pomoc": "Help",
    "Otwórz log": "Open log",
    "Dziennik zdarzeń": "Log file",
    "Gdy coś nie działa, prześlij treść logu.": "If something doesn't work, send the contents of the log.",
    "Gdy coś nie działa, {debug} albo prześlij treść logu.":
        "If something doesn't work, {debug} or send the contents of the log.",
    "w Terminalu wpisz „/Applications/Wykłady.app/Contents/MacOS/Wyklady --debug” (komunikaty w oknie Terminala)":
        "type “/Applications/Wykłady.app/Contents/MacOS/Wyklady --debug” in Terminal (messages appear in the "
        "Terminal window)",
    "uruchom „Wykłady.exe --debug” (okno z komunikatami)": "run “Wykłady.exe --debug” (a window with messages)",
    "Strona projektu": "Project page",

    # ------------------------------------------------------------------ Ustawienia: telefon, aktualizacje
    "Notatki na telefonie": "Notes on your phone",
    "Aplikacja zapisuje notatkę jako PDF w formacie telefonu w folderze, który Dysk Google (albo iCloud / OneDrive) "
    "sam wysyła do chmury. Na telefonie otwierasz ją w aplikacji Dysk Google – także bez internetu, jeśli oznaczysz "
    "folder „Dostępne offline”.":
        "The app saves each note as a phone-sized PDF in a folder that Google Drive (or iCloud / OneDrive) uploads to "
        "the cloud. On your phone you open it in the Google Drive app – even offline if you mark the folder "
        "“Available offline”.",
    "Wysyłaj notatki na telefon": "Send notes to your phone",
    "Po każdej gotowej albo poprawionej notatce PDF podmienia się sam.":
        "The PDF updates itself after each finished or edited note.",
    "Wybierz…": "Choose…",
    "Folder": "Folder",
    "Wyślij wszystkie teraz": "Send all now",
    "Wszystkie notatki": "All notes",
    "nie wybrano": "not selected",
    "✓ Notatki trafiają do: {x}": "✓ Notes go to: {x}",
    "Folder <b>{subfolder}</b> – na telefonie znajdziesz go w aplikacji ":
        "Folder <b>{subfolder}</b> – on your phone you'll find it in the app ",
    "Dysk Google.": "Google Drive.",
    "Pliki (iCloud Drive).": "Files (iCloud Drive).",
    "Znaleziono Dysk Google na tym komputerze": "Google Drive found on this computer",
    "{root}<br>Kliknij „Użyj Dysku Google” – notatki będą w folderze <b>{subfolder}</b>.":
        "{root}<br>Click “Use Google Drive” – notes will go to the <b>{subfolder}</b> folder.",
    "Użyj Dysku Google": "Use Google Drive",
    "Nie znaleziono Dysku Google na tym komputerze": "Google Drive not found on this computer",
    "1. Zainstaluj <b>Dysk Google na komputer</b> (za darmo) i zaloguj się kontem Google.<br>2. Wróć tutaj i "
    "kliknij <b>Sprawdź ponownie</b> – folder ustawi się sam.<br>3. Na telefonie zainstaluj aplikację <b>Dysk "
    "Google</b> (App Store / Google Play) – notatki będą w folderze <b>{subfolder}</b>.":
        "1. Install <b>Google Drive for desktop</b> (free) and sign in with your Google account.<br>2. Come back here "
        "and click <b>Check again</b> – the folder will be set automatically.<br>3. On your phone install the "
        "<b>Google Drive</b> app (App Store / Google Play) – notes will be in the <b>{subfolder}</b> folder.",
    "Pobierz Dysk Google": "Get Google Drive",
    "Użyj {name}": "Use {name}",
    "Ostatni błąd: {err}": "Last error: {err}",
    "Wyślij od razu wszystkie gotowe notatki (np. po włączeniu tej opcji).":
        "Send all finished notes right away (e.g. after turning this on).",
    "Folder na notatki (synchronizowany z chmurą)": "Folder for notes (synced with the cloud)",
    "Notatki na telefon": "Notes on your phone",
    "Wysłać teraz wszystkie gotowe notatki ({n})?": "Send all finished notes now ({n})?",
    "Zapisywanie notatek…": "Saving notes…",
    "Przerwij": "Stop",
    "Notatka {i} z {n}": "Note {i} of {n}",
    "Zapisano {done} z {n} notatek w folderze {phone_dir}.": "Saved {done} of {n} notes in {phone_dir}.",
    "\n\nBłąd: {last_error}": "\n\nError: {last_error}",
    "Aktualizacje przez Microsoft Store": "Updates via Microsoft Store",
    "Nowe wersje instaluje Microsoft Store. Notatki, nagrania i ustawienia zostają bez zmian.":
        "New versions are installed by the Microsoft Store. Notes, recordings and settings stay as they are.",
    "Aktualizacje": "Updates",
    "Nowe wersje pobierają się z repozytorium na GitHubie. Notatki, nagrania i ustawienia zostają bez zmian.":
        "New versions are downloaded from the GitHub repository. Notes, recordings and settings stay as they are.",
    "Wersja aplikacji": "App version",
    "Otwórz w Microsoft Store": "Open in Microsoft Store",
    "Nowe wersje": "New versions",
    "Store sprawdza i instaluje aktualizacje sam.": "The Store checks for and installs updates automatically.",
    "Repozytorium na GitHubie": "GitHub repository",
    "Adres albo „użytkownik/nazwa” – stąd pobierane są nowe wersje.":
        "URL or “user/name” – new versions are downloaded from here.",
    "Sprawdź aktualizacje": "Check for updates",
    "Wpisz repozytorium, np. „uzytkownik/wyklady”.": "Enter a repository, e.g. “user/lectures”.",
    "Sprawdzam…": "Checking…",
    "Nie udało się sprawdzić: {err}": "Couldn't check: {err}",
    "Masz najnowszą wersję ({version}).": "You have the latest version ({version}).",
    "Zaktualizuj do {version}": "Update to {version}",
    "Dostępna nowa wersja: {version}.": "New version available: {version}.",
    "Pobieram wersję {version} w przeglądarce – otwórz plik i przeciągnij Wykłady do Aplikacji.":
        "Downloading version {version} in your browser – open the file and drag Wykłady to Applications.",
    "Aktualizacja": "Update",
    "Zaktualizować do wersji {version}? Aplikacja uruchomi się ponownie.{notes}":
        "Update to version {version}? The app will restart.{notes}",
    "Pobieranie…": "Downloading…",
    "Podmieniam pliki…": "Replacing files…",
    "Pobieranie… {x:.1f} z {x2:.1f} MB": "Downloading… {x:.1f} of {x2:.1f} MB",
    "Pobieranie… {x:.1f} MB": "Downloading… {x:.1f} MB",
    "Aktualizacja nie powiodła się: {err}": "Update failed: {err}",
    "Zaktualizowano – uruchamiam ponownie…": "Updated – restarting…",

    # ------------------------------------------------------------------ nagrywanie: ekran wyboru
    "Dzień dobry! Co dziś notujemy?": "Good morning! What are we taking notes on today?",
    "Miłego popołudnia! Co dziś notujemy?": "Good afternoon! What are we taking notes on today?",
    "Dobry wieczór! Co dziś notujemy?": "Good evening! What are we taking notes on today?",
    " Wybierz rodzaj notatki – transkrypcja i notatki zrobią się same.":
        " Choose the kind of note – the transcript and notes will be made for you.",
    "Nagrywanie na żywo na Macu wymaga macOS 14.4 (Sonoma) lub nowszego. Zaktualizuj system albo dodaj nagranie lub "
    "wideo z pliku.":
        "Live recording on a Mac requires macOS 14.4 (Sonoma) or later. Update macOS or add a recording or video "
        "from a file.",
    "Wymaga macOS 14.4": "Requires macOS 14.4",
    "Dźwięk + slajdy": "Audio + slides",
    "Nagrywa dźwięk wykładu i łapie slajdy z ekranu.": "Records the lecture audio and captures slides from the screen.",
    "Tylko dźwięk": "Audio only",
    "Nagranie z aplikacji albo mikrofonu – notatki z tego, co mówi prowadzący.":
        "Recording from an app or microphone – notes from what the lecturer says.",
    "Tylko slajdy": "Slides only",
    "Zrzuty slajdów z ekranu – notatki z treści slajdów.": "Slide screenshots – notes from the slide content.",
    "Z pliku": "From file",
    "Nagranie z Dyktafonu (m4a), mp3 lub wideo + zdjęcia slajdów.":
        "A voice recording (m4a), mp3 or video + photos of slides.",
    "Nowa notatka zamiast tego": "New note instead",
    "Kontynuacja notatki": "Continue a note",
    "<b>{escape}</b> – część {n}. Nagranie, slajdy albo zdjęcia dopiszą się do tej samej notatki (czas biegnie "
    "dalej od {fmt_time}). Możesz wybrać dowolny rodzaj poniżej.":
        "<b>{escape}</b> – part {n}. The recording, slides or photos will be added to the same note (time continues "
        "from {fmt_time}). You can choose any kind below.",
    "Pusty tytuł = data i godzina. Przedmiot grupuje wykłady w bibliotece.":
        "Empty title = date and time. The subject groups lectures in the library.",
    "Tytuł": "Title",
    "np. Analiza matematyczna – wykład 3": "e.g. Calculus – lecture 3",
    "np. Analiza matematyczna": "e.g. Calculus",
    "Dźwięk nagrywa się tylko z wybranej aplikacji – inne programy (np. muzyka w tle) nie trafią do nagrania. "
    "Aplikacja z wykładem sama pojawi się na górze listy, gdy zacznie grać. Na zajęciach stacjonarnych wybierz "
    "mikrofon.":
        "Audio is recorded only from the selected app – other programs (e.g. background music) won't get into the "
        "recording. The lecture app moves to the top of the list once it starts playing. For in-person classes, "
        "choose the microphone.",
    "Źródło dźwięku": "Audio source",
    "Slajdy": "Slides",
    "Ekran lub okno": "Screen or window",
    "Odśwież listę ekranów i okien": "Refresh the list of screens and windows",
    "Zaznacz obszar slajdu…": "Select slide area…",
    "Zaznacz obszar slajdu": "Select slide area",
    "Cały obraz": "Full image",
    "Opcje": "Options",
    "Język wykładu": "Lecture language",
    "Język, w którym mówi prowadzący – w nim powstanie transkrypcja.":
        "The language the lecturer speaks – the transcript will be in this language.",
    "Notatki, fiszki i podsumowanie powstaną w tym języku – np. wykład po angielsku, notatki po polsku. Terminy "
    "fachowe dostaną oryginał w nawiasie.":
        "Notes, flashcards and the summary will be in this language – e.g. a lecture in Polish, notes in English. "
        "Technical terms get the original in brackets.",
    "Transkrypcja na żywo": "Live transcription",
    "Tekst pojawia się w trakcie wykładu. Wyłącz, by odciążyć kartę graficzną – transkrypcja zrobi się po "
    "zakończeniu.":
        "Text appears during the lecture. Turn it off to ease the load on the graphics card – the transcript will be "
        "made afterwards.",
    "AI pisze notatki z każdego zakończonego fragmentu (po zmianie slajdu albo co kilka minut), a Ty możesz zadawać "
    "pytania w trakcie wykładu. Mocniej obciąża kartę graficzną.":
        "AI writes notes for each finished part (after a slide change or every few minutes) and you can ask questions "
        "during the lecture. Puts more load on the graphics card.",
    "Rozpocznij nagrywanie": "Start recording",
    "Rozpocznij zrzuty slajdów": "Start capturing slides",
    "Nagrywanie możesz zakończyć w dowolnym momencie.": "You can stop recording at any time.",
    "Notatka powstanie z tekstu na slajdach (bez dźwięku).": "The note will be made from the slide text (no audio).",
    "Transkrypcja i notatki zrobią się w tle – postęp zobaczysz w bibliotece.":
        "The transcript and notes will be made in the background – you'll see progress in the library.",
    "Utwórz notatkę": "Create note",
    "Dodaj nagranie…": "Add recording…",
    "Usuń": "Remove",
    "Obszar slajdu…": "Slide area…",
    "Zaznacz, w której części filmu jest slajd (bez kamerki prowadzącego i czatu)":
        "Mark where in the video the slide is (without the lecturer's camera and chat)",
    "Nagranie": "Recording",
    "Dyktafon z iPhone'a (.m4a), mp3, wav albo wideo (mp4, mov). Kilka plików = kolejne części jednego wykładu (w "
    "podanej kolejności). Pliki możesz też przeciągnąć tutaj.":
        "iPhone Voice Memos (.m4a), mp3, wav or video (mp4, mov). Several files = consecutive parts of one lecture "
        "(in the given order). You can also drag files here.",
    "Dodaj zdjęcia…": "Add photos…",
    "Zdjęcia slajdów (opcjonalnie)": "Photos of slides (optional)",
    "Zdjęcia z telefonu (JPG, HEIC, PNG). Każde zostanie dopasowane do miejsca w nagraniu – po godzinie zrobienia "
    "zdjęcia, a gdy się nie da, po treści slajdu. Bez nagrania notatka powstanie z samych zdjęć.":
        "Photos from your phone (JPG, HEIC, PNG). Each one is matched to a point in the recording – by the time it "
        "was taken or, failing that, by the slide content. Without a recording the note is made from the photos alone.",
    "Wyprostuj zdjęcia": "Straighten photos",
    "Wykrywa slajd na zdjęciu i prostuje perspektywę.": "Detects the slide in the photo and corrects the perspective.",
    "Wybierz nagranie": "Choose a recording",
    "Nagrania ({pat});;Wszystkie pliki (*.*)": "Recordings ({pat});;All files (*.*)",
    "Wybierz zdjęcia slajdów": "Choose photos of slides",
    "Zdjęcia ({pat});;Wszystkie pliki (*.*)": "Photos ({pat});;All files (*.*)",
    "  ·  slajd: zaznaczony obszar": "  ·  slide: selected area",
    "  ·  slajd: cały obraz": "  ·  slide: full image",
    "Dodaj nagranie albo zdjęcia slajdów.": "Add a recording or photos of slides.",
    "Potrzebna zgoda macOS": "macOS permission needed",
    "Anuluj": "Cancel",
    "Żadna aplikacja teraz nie gra – włącz dźwięk wykładu i odśwież listę.":
        "No app is playing right now – start the lecture audio and refresh the list.",
    "Nie udało się pobrać podglądu. ": "Couldn't get a preview. ",
    "Slajdy będą wykrywane tylko w zaznaczonym obszarze.": "Slides will be detected only in the selected area.",
    "Wykrywanie obejmuje cały obraz. Jeśli obok slajdu jest kamerka lub czat, zaznacz sam slajd.":
        "Detection covers the full image. If there's a camera or chat next to the slide, select just the slide.",
    "Obszar slajdu": "Slide area",
    "Nie ma jeszcze zrzutu ekranu – spróbuj za chwilę.": "No screenshot yet – try again in a moment.",
    "Najpierw nagraj coś raz zwykłym sposobem – potem {keys} wypełni te same ustawienia.":
        "Record something the usual way first – then {keys} will fill in the same settings.",
    "ostatnie źródło dźwięku": "last audio source",
    "Ostatnio było „{name}”, teraz nie gra – włącz wykład i odśwież listę.":
        "Last time it was “{name}”, which isn't playing now – start the lecture and refresh the list.",
    "ostatni ekran": "last screen",
    "otwórz to okno": "open that window",
    "podłącz ten ekran": "connect that screen",
    "Ostatnio było „{name}”, teraz jest niedostępne – {todo} i odśwież listę.":
        "Last time it was “{name}”, which isn't available now – {todo} and refresh the list.",
    "Cały dźwięk": "All system audio",
    "dźwięk systemu": "system audio",
    "Monitor {index}": "Monitor {index}",
    "Okno: ": "Window: ",
    "okno": "window",

    # ------------------------------------------------------------------ nagrywanie: w trakcie
    "NAGRYWANIE": "RECORDING",
    "PAUZA": "PAUSED",
    "  ·  część {part_index}": "  ·  part {part_index}",
    "część {part_index}": "part {part_index}",
    "bez dźwięku": "no audio",
    "bez slajdów": "no slides",
    "Zrzuty slajdów – notatka powstanie z ich treści po zakończeniu.":
        "Slide screenshots – the note will be made from their content afterwards.",
    "Ładowanie modelu rozpoznawania mowy…": "Loading the speech recognition model…",
    "Nagrywanie – transkrypcja zrobi się po zakończeniu.": "Recording – the transcript will be made afterwards.",
    "Poziom dźwięku – powinien się ruszać, gdy prowadzący mówi": "Audio level – it should move when the lecturer speaks",
    "Zaznacz ważne": "Mark important",
    "Zaznacz ważny fragment (Ctrl+M): kliknij, gdy się zaczyna – zaznaczenie obejmie też ostatnie ~20 s – i kliknij "
    "ponownie, gdy się kończy.":
        "Mark an important part (Ctrl+M): click when it starts – the mark also covers the last ~20 s – and click again "
        "when it ends.",
    "Rodzaj zaznaczenia": "Mark type",
    "Zaznacz: {get}": "Mark: {get}",
    "Zakończ zaznaczanie": "Stop marking",
    "Zaznaczanie od {fmt_time} ({get}) – kliknij „Zakończ zaznaczanie” (Ctrl+M), gdy fragment się skończy.":
        "Marking from {fmt_time} ({get}) – click “Stop marking” (Ctrl+M) when the part ends.",
    "Zaznaczono {fmt_time}–{fmt_time2} · {get}. W notatce pojawi się ramka „Ważne” z tym fragmentem.":
        "Marked {fmt_time}–{fmt_time2} · {get}. An “Important” box with this part will appear in the note.",
    "Pauza – dźwięk, transkrypcja i slajdy się zatrzymują, czas stoi":
        "Pause – audio, transcript and slides stop, the clock stops",
    "Wznów": "Resume",
    "Wznów nagrywanie": "Resume recording",
    "Pauza – dźwięk, transkrypcja i slajdy nie są nagrywane. Czas stoi.":
        "Paused – audio, transcript and slides aren't being recorded. The clock is stopped.",
    "Nagrywanie wznowione.": "Recording resumed.",
    "Zakończ": "Stop",
    "Zakończ nagrywanie – notatki zrobią się same": "Stop recording – notes will be made automatically",
    "Nagrywaj dalej": "Keep recording",
    "Zakończ teraz": "Stop now",
    "Aplikacja, z której nagrywasz dźwięk, została zamknięta.": "The app you're recording audio from was closed.",
    "Od {x} min nic nie słychać – wygląda na to, że wykład się skończył.":
        "Nothing has been heard for {x} min – it looks like the lecture is over.",
    "{autostop_reason} Nagrywanie zakończy się za {x} s.": "{autostop_reason} Recording will stop in {x} s.",
    "↓ Na bieżąco": "↓ Live",
    "TRANSKRYPCJA": "TRANSCRIPT",
    "Zapytaj o to, co już padło na wykładzie…  (Ctrl K)": "Ask about what's been said so far…  (Ctrl K)",
    "Pytania działają, gdy włączona jest transkrypcja na żywo.": "Questions work when live transcription is on.",
    "Notatki": "Notes",
    "NOTATKI NA ŻYWO": "LIVE NOTES",
    "NOTATKI": "NOTES",
    "Ładowanie…": "Loading…",
    "Zmień obszar slajdu": "Change slide area",
    "Zaznacz na nowo, gdzie na ekranie jest slajd – nagrywanie trwa dalej, złapane slajdy zostają":
        "Select again where the slide is on screen – recording continues, captured slides stay",
    "SLAJDY · 0": "SLIDES · 0",
    "SLAJDY · {count}": "SLIDES · {count}",
    "Obszar slajdu zmieniony – kolejne slajdy będą wykrywane w nowym obszarze.":
        "Slide area changed – next slides will be detected in the new area.",
    "Slajdy są teraz wykrywane na całym obrazie.": "Slides are now detected on the full image.",
    "<body style='color:{text2}'><p>Pierwszy fragment notatek pojawi się po zmianie slajdu albo po kilku minutach "
    "mowy. Kolejne będą się dopisywać w trakcie wykładu.</p>":
        "<body style='color:{text2}'><p>The first part of the notes will appear after a slide change or a few minutes "
        "of speech. More will be added during the lecture.</p>",
    "<body style='color:{text2}'><p><b style='color:{text}'>Notatki na żywo są wyłączone.</b></p><p>Notatka powstanie "
    "po zakończeniu nagrywania. Możesz je włączyć w opcjach przed nagraniem („Notatki i pytania na żywo”).</p></body>":
        "<body style='color:{text2}'><p><b style='color:{text}'>Live notes are off.</b></p><p>The note will be made "
        "after the recording ends. You can turn them on in the options before recording (“Live notes and "
        "questions”).</p></body>",
    "<p style='color:{text3}'>Pierwszy fragment tekstu pojawi się po około 20–30 sekundach od rozpoczęcia mowy.</p>":
        "<p style='color:{text3}'>The first text will appear about 20–30 seconds after speech starts.</p>",
    "<p style='color:{text2}'>Tryb „Tylko slajdy” – bez dźwięku i transkrypcji. Złapane slajdy widać po prawej; "
    "notatka powstanie z ich treści.</p>":
        "<p style='color:{text2}'>“Slides only” mode – no audio or transcript. Captured slides appear on the right; "
        "the note will be made from their content.</p>",
    "Piszę ten fragment…": "Writing this part…",
    "Piszę po zmianie slajdu albo za ~{mins} min": "Writing after a slide change or in ~{mins} min",
    "Piszę po zmianie slajdu albo za kilka minut": "Writing after a slide change or in a few minutes",
    "Kończenie – zapisywanie nagrania i dokończenie transkrypcji…":
        "Finishing – saving the recording and completing the transcript…",
    "Zapisano „{title}” ({fmt_time}).": "Saved “{title}” ({fmt_time}).",
    "Transkrypcja nie nadąża (opóźnienie {x} s) – nadrobi po zakończeniu.":
        "Transcription is falling behind ({x} s delay) – it will catch up afterwards.",
    "Błąd dźwięku: {error}": "Audio error: {error}",
    "Slajd {index} uzupełniony (animacja) – zrzut podmieniony.": "Slide {index} completed (animation) – screenshot "
                                                                 "replaced.",
    "Powrót do slajdu {index} ({fmt_time}).": "Back to slide {index} ({fmt_time}).",
    "Usunięto slajd {index}. Jeśli ten sam obraz wróci (np. kamerka), nie zapisze się ponownie.":
        "Slide {index} removed. If the same image comes back (e.g. a camera), it won't be saved again.",
    " – przywróć okno albo wybierz cały monitor.": " – restore the window or choose the whole monitor.",

    # ------------------------------------------------------------------ nagrywanie: podgląd na żywo, slajdy
    "Slajd {x}": "Slide {x}",
    "WAŻNE": "IMPORTANT",
    "PISZĘ NASTĘPNY FRAGMENT": "WRITING THE NEXT PART",
    "Powiększ": "Enlarge",
    "TEKST ZE SLAJDU": "SLIDE TEXT",
    "Kopiuj": "Copy",
    "Skopiowano ✓": "Copied ✓",
    "Zostaw oba": "Keep both",
    "Slajdy {a} i {b} to prawie to samo.": "Slides {a} and {b} are almost the same.",
    "Usuń {b}": "Remove {b}",
    "Pierwszy slajd pojawi się tutaj.": "The first slide will appear here.",
    "<span style='color:{text3}'>Odczytuję tekst…</span>": "<span style='color:{text3}'>Reading text…</span>",

    # ------------------------------------------------------------------ wybór dźwięku, obszar slajdu
    "Odsłuchaj": "Listen",
    "Zbierz listę jeszcze raz (np. po włączeniu wykładu)": "Rebuild the list (e.g. after starting the lecture)",
    "Pokaż wszystkie": "Show all",
    "Pokaż wszystkie ({hidden})": "Show all ({hidden})",
    "Pokaż mniej": "Show less",
    "Grają teraz": "Playing now",
    "Urządzenia": "Devices",
    "Pozostałe aplikacje": "Other apps",
    "Przy mikrofonie odsłuch dawałby sprzężenie (pisk) – sprawdź wskaźnik poziomu przy nazwie: powinien skakać, gdy "
    "mówisz.":
        "Listening to a microphone would cause feedback (squealing) – check the level indicator next to its name: it "
        "should jump when you speak.",
    "Nagra {preview_s} s z tego źródła i od razu je odtworzy – usłyszysz dokładnie to, co trafi do nagrania.":
        "Records {preview_s} s from this source and plays it back right away – you'll hear exactly what goes into "
        "the recording.",
    "Słucham {preview_s} s…": "Listening {preview_s} s…",
    "Nagrywam {preview_s} sekundy z „{label}”…": "Recording {preview_s} seconds from “{label}”…",
    "Nic nie było słychać. ": "Nothing was heard. ",
    "Ta aplikacja teraz nie gra – włącz wykład i spróbuj jeszcze raz.":
        "This app isn't playing right now – start the lecture and try again.",
    "Na komputerze nic teraz nie gra.": "Nothing is playing on the computer right now.",
    "Odtwarzam…": "Playing…",
    "Odtwarzam to, co się nagrało – tak będzie brzmiało nagranie wykładu.":
        "Playing what was recorded – this is how the lecture recording will sound.",
    "Odsłuch zakończony. Jeśli było słychać wykład – możesz nagrywać.":
        "Playback finished. If you heard the lecture – you're ready to record.",
    "Nie udało się odtworzyć: {e}": "Couldn't play it back: {e}",
    "Nie udało się nagrać z tego źródła: {e}": "Couldn't record from this source: {e}",
    "Przeciągnij myszką prostokąt wokół slajdu. Zmiany poza nim (kamerka, czat, kursor) nie będą traktowane jako "
    "nowy slajd.":
        "Drag a rectangle around the slide. Changes outside it (camera, chat, cursor) won't count as a new slide.",
    "<b>{name}</b><br>Przeciągnij myszką prostokąt wokół slajdu – zmiany poza nim (kamerka prowadzącego, czat) nie "
    "będą traktowane jako nowy slajd. Jeśli kadr jest czarny albo nie widać slajdu, przesuń suwak.":
        "<b>{name}</b><br>Drag a rectangle around the slide – changes outside it (the lecturer's camera, chat) won't "
        "count as a new slide. If the frame is black or no slide is visible, move the slider.",
    "Moment filmu:": "Video position:",
    "Wczytywanie klatki…": "Loading frame…",
    "Nie udało się odczytać klatki w tym miejscu – przesuń suwak.": "Couldn't read a frame here – move the slider.",
    "Nie udało się odczytać filmu: {e}": "Couldn't read the video: {e}",
    "{name}: zakończono": "{name}: done",

    # ------------------------------------------------------------------ dźwięk, ekran, transkrypcja (komunikaty)
    "gra teraz": "playing now",
    "teraz cisza": "silent now",
    "jeszcze nic nie grała": "hasn't played anything yet",
    "Cały dźwięk systemowy": "All system audio",
    "wszystko, co słychać": "everything you hear",
    "domyślny": "default",
    "urządzenie wirtualne": "virtual device",
    "Mikrofon: {name}": "Microphone: {name}",
    "WASAPI: {x}": "WASAPI: {x}",
    "Nie udało się przechwycić dźwięku aplikacji.\n": "Couldn't capture the app's audio.\n",
    "\n\nSpróbuj opcji „Cały dźwięk systemowy”.": "\n\nTry the “All system audio” option.",
    "🖥 Monitor {i}  ({x}×{x2})": "🖥 Monitor {i}  ({x}×{x2})",
    "Okno zostało zamknięte": "The window was closed",
    "Okno jest zminimalizowane": "The window is minimized",
    "PrintWindow nie powiodło się": "PrintWindow failed",
    "Błąd zrzutu ekranu: {e}": "Screenshot error: {e}",
    "Transkrypcja na żywo działa ({device})": "Live transcription is running ({device})",
    "⚠ Transkrypcja na żywo niedostępna: {e}. Nagranie trwa – transkrypcja zostanie zrobiona z pliku.":
        "⚠ Live transcription unavailable: {e}. Recording continues – the transcript will be made from the file.",
    "Zatrzymywanie nagrywania…": "Stopping the recording…",
    "Kończenie transkrypcji ostatnich fragmentów…": "Finishing the transcript of the last parts…",
    "Nagranie zapisane": "Recording saved",
    "Ładowanie modelu Whisper {model_name} ({device})… przy pierwszym uruchomieniu model się pobiera (~3 GB)":
        "Loading the Whisper model {model_name} ({device})… on first use the model is downloaded (~3 GB)",
    "Nie udało się załadować modelu Whisper: {last}": "Couldn't load the Whisper model: {last}",
    "Przekroczono czas aktywacji przechwytywania dźwięku procesu": "Timed out activating process audio capture",
    "Aktywacja przechwytywania nie powiodła się (HRESULT 0x{x:08X}). Wymagany Windows 10 w wersji 2004 lub nowszej.":
        "Capture activation failed (HRESULT 0x{x:08X}). Windows 10 version 2004 or later is required.",
    "Nie udało się zainicjalizować przechwytywania: {last_exc}": "Couldn't initialize capture: {last_exc}",
    "Notatki na żywo wyłączone: Ollama nie działa. Notatki powstaną po zakończeniu.":
        "Live notes off: Ollama isn't running. Notes will be made afterwards.",
    "Notatki na żywo wyłączone: model AI nie jest pobrany (Ustawienia → AI).":
        "Live notes off: the AI model isn't downloaded (Settings → AI).",
    "Notatki na żywo: czekam na pierwszy pełny fragment (zmiana slajdu albo kilka minut mowy).":
        "Live notes: waiting for the first full part (a slide change or a few minutes of speech).",
    "Notatki na żywo: błąd ({e}) – spróbuję ponownie.": "Live notes: error ({e}) – will try again.",
    "Notatki na żywo: piszę fragment {i}…": "Live notes: writing part {i}…",
    "Notatki na żywo: gotowe fragmenty – {done_sections}. Następny po zmianie slajdu albo po kilku minutach.":
        "Live notes: parts done – {done_sections}. Next one after a slide change or a few minutes.",

    # ------------------------------------------------------------------ biblioteka: lista wykładów
    "Brak wykładów": "No lectures",
    "Wykłady": "Lectures",
    "Szukaj w tytułach i notatkach": "Search titles and notes",
    "Wszystkie": "All",
    "Do nauki": "To study",
    "Do nauki – są fiszki do powtórki dziś · W toku – nagrywanie albo praca AI":
        "To study – cards due today · In progress – recording or AI at work",
    "Ten tydzień": "This week",
    "Wcześniej": "Earlier",
    " · do powtórki dziś: {due}": " · due today: {due}",
    "Notatka z pliku (m4a, mp3, wideo)…": "Note from a file (m4a, mp3, video)…",
    "Plik audio lub wideo (mp3, m4a, wav, mp4, mkv…), np. nagranie z e-learningu":
        "An audio or video file (mp3, m4a, wav, mp4, mkv…), e.g. an e-learning recording",
    "Słownik terminów przedmiotu…": "Subject glossary…",
    "Nazwiska i terminy, które mają być dobrze rozpoznawane w nagraniach tego przedmiotu":
        "Names and terms that should be recognized correctly in this subject's recordings",
    "Słownik: {subj}": "Glossary: {subj}",
    "Terminy, nazwiska i skróty z tego przedmiotu (oddzielone przecinkami lub w osobnych liniach).\nPomagają "
    "poprawnie rozpoznawać je w nagraniach. Terminy ze slajdów dodają się same.":
        "Terms, names and abbreviations from this subject (separated by commas or on separate lines).\nThey help "
        "recognize them correctly in recordings. Terms from slides are added automatically.",

    # ------------------------------------------------------------------ biblioteka: wykład
    "Wybierz wykład": "Choose a lecture",
    "Tu zobaczysz notatki, slajdy, transkrypcję i fiszki wybranego wykładu.":
        "Here you'll see the notes, slides, transcript and flashcards of the selected lecture.",
    "Generuj notatki": "Generate notes",
    "Generuj ponownie": "Regenerate",
    "Generuj ponownie w języku": "Regenerate in language",
    "Generuj notatki w języku": "Generate notes in language",
    "Jak wykład ({get})": "Same as lecture ({get})",
    "Ucz się": "Study",
    "Eksportuj": "Export",
    "Otwórz w przeglądarce (HTML)": "Open in browser (HTML)",
    "Zapisz jako PDF…": "Save as PDF…",
    "Fiszki do Anki…": "Flashcards for Anki…",
    "Kopiuj notatki (Markdown)": "Copy notes (Markdown)",
    "Więcej": "More",
    "Kontynuuj nagrywanie (kolejna część)": "Continue recording (next part)",
    "Edytuj notatki": "Edit notes",
    "Dodaj zdjęcia slajdów…": "Add photos of slides…",
    "Zmień tytuł i przedmiot…": "Change title and subject…",
    "Transkrybuj ponownie z nagrania": "Re-transcribe from the recording",
    "Otwórz nagranie audio": "Open audio recording",
    "Pokaż w folderze": "Show in folder",
    "Usuń wykład…": "Delete lecture…",
    "Usuń wykład": "Delete lecture",
    "Usunąć „{title}”?": "Delete “{title}”?",
    "Nagranie, slajdy, notatki i fiszki zostaną trwale usunięte.":
        "The recording, slides, notes and flashcards will be permanently deleted.",
    "Trwa zadanie dla tego wykładu.": "A task is running for this lecture.",
    "Model notatek: {notes_model}": "Notes model: {notes_model}",
    "Wykład: {get}, notatki: {get2}": "Lecture: {get}, notes: {get2}",
    "Ostatnia próba nie powiodła się: {error}": "The last attempt failed: {error}",
    "Do powtórki dziś: {due}": "Due today: {due}",
    "Wszystkie fiszki tego wykładu": "All flashcards of this lecture",
    "Ściąga": "Cheat sheet",
    "Egzamin": "Exam",
    "Slajdy {n_slides}": "Slides {n_slides}",
    "Fiszki {n_cards}": "Flashcards {n_cards}",
    "Tekst": "Text",
    "Test": "Test",
    "Pokaż, co pisze AI": "Show what the AI is writing",
    "Ukryj podgląd": "Hide preview",
    "Brak notatek": "No notes",
    "Lokalny model AI przygotuje podsumowanie i notatki według slajdów (fiszki – na życzenie). Nic nie jest "
    "wysyłane do internetu.":
        "A local AI model will prepare a summary and notes following the slides (flashcards on request). Nothing is "
        "sent to the internet.",
    # fiszki na życzenie (2.3)
    "Wygeneruj fiszki": "Generate flashcards",
    "Dodaj więcej fiszek": "Add more flashcards",
    "Generowanie fiszek": "Generating flashcards",
    "Dodawanie fiszek": "Adding flashcards",
    "Fiszki: czytam notatki…": "Flashcards: reading the notes…",
    "Fiszki gotowe": "Flashcards ready",
    "Ten wykład nie ma jeszcze notatek – najpierw wygeneruj notatki.":
        "This lecture has no notes yet – generate the notes first.",
    "W notatkach nie ma tematów, z których dałoby się zrobić fiszki.":
        "The notes have no topics that flashcards could be made from.",
    "Fiszki powstają tylko na życzenie – zrobię je z gotowych notatek (bez ponownej transkrypcji).":
        "Flashcards are made only on request – I'll create them from the finished notes (no new transcription).",
    "Fiszki powstają tylko na życzenie. Zrobię je z gotowych notatek – bez ponownej transkrypcji.":
        "Flashcards are made only on request. I'll create them from the finished notes – no new transcription.",
    "Najpierw wygeneruj notatki – potem zrobisz z nich fiszki.":
        "Generate the notes first – then you can make flashcards from them.",
    "Nie przybyło nowych fiszek – model powtarzał pytania, które już masz.":
        "No new flashcards – the model kept repeating questions you already have.",
    "Zrób fiszki z tego wykładu": "Make flashcards from this lecture",
    "Fiszki do nauki powstaną razem z notatkami. Wyłączone – szybciej; fiszki zrobisz później jednym kliknięciem "
    "w widoku wykładu.":
        "Study flashcards will be created along with the notes. Off – faster; you can make flashcards later with one "
        "click in the lecture view.",
    "Fiszki powstają tylko na życzenie. Zrobię je z gotowych notatek wykładu „{title}” – bez ponownej transkrypcji.":
        "Flashcards are made only on request. I'll create them from the finished notes of “{title}” – no new "
        "transcription.",
    "Fiszki powstają tylko na życzenie: włącz „Zrób fiszki z tego wykładu” przy nowej notatce albo kliknij "
    "„Wygeneruj fiszki” w widoku wykładu.":
        "Flashcards are made only on request: turn on “Make flashcards from this lecture” for a new note, or click "
        "“Generate flashcards” in the lecture view.",
    "Zapisz zmiany": "Save changes",
    "Edycja notatki (Markdown): # nagłówki, - punkty, **pogrubienie**, wzory $x^2$.":
        "Editing the note (Markdown): # headings, - bullets, **bold**, formulas $x^2$.",
    "Edycja": "Editing",
    "Poczekaj, aż skończy się generowanie notatek.": "Wait until the notes have finished generating.",
    "Notatki były ręcznie poprawiane. Nowe notatki zastąpią Twoje zmiany (kopia zostanie zapisana jako "
    "notes_poprawione.md). Kontynuować?":
        "The notes were edited by hand. New notes will replace your changes (a copy will be saved as "
        "notes_poprawione.md). Continue?",
    "Generowanie notatek": "Generating notes",
    "Trwa inne zadanie": "Another task is running",
    "Trwa: {name}. Poczekaj, aż się skończy.": "In progress: {name}. Wait until it's done.",
    "Zastąpić obecną transkrypcję nową, zrobioną z pliku nagrania?":
        "Replace the current transcript with a new one made from the recording file?",
    "Wybierz nagranie wykładu": "Choose the lecture recording",
    "Audio/Wideo (*.mp3 *.m4a *.wav *.flac *.ogg *.opus *.aac *.wma *.mp4 *.mkv *.webm *.mov *.avi);;Wszystkie (*.*)":
        "Audio/Video (*.mp3 *.m4a *.wav *.flac *.ogg *.opus *.aac *.wma *.mp4 *.mkv *.webm *.mov *.avi);;All (*.*)",
    "Importuj nagranie": "Import recording",
    "Tytuł wykładu:": "Lecture title:",
    "Import nagrania": "Importing recording",
    "Zdjęcia slajdów": "Photos of slides",
    "Dodawanie zdjęć slajdów": "Adding photos of slides",
    "Eksport": "Export",
    "Najpierw wygeneruj notatki.": "Generate the notes first.",
    "Zapisz PDF": "Save PDF",
    "Ten wykład nie ma fiszek.": "This lecture has no flashcards.",
    "Fiszki - {title}.txt": "Flashcards - {title}.txt",
    "Fiszki do Anki": "Flashcards for Anki",
    "Tekst (*.txt)": "Text (*.txt)",
    "Zapisano. W Anki wybierz Plik → Importuj i wskaż ten plik.": "Saved. In Anki choose File → Import and pick this file.",

    # ------------------------------------------------------------------ czytnik notatki
    "Przeczytano 0%": "0% read",
    "Przeczytano {pct}%": "{pct}% read",
    "W TEJ NOTATCE": "IN THIS NOTE",
    "PRZEJDŹ DO": "GO TO",
    "ZAPYTAJ NOTATKĘ": "ASK THE NOTE",
    "W TYM MIEJSCU WYKŁADU": "AT THIS POINT IN THE LECTURE",
    "Odpowiedź": "Answer",
    "Zrób z tego fiszkę": "Make a flashcard",
    "Podaj przykład": "Give an example",
    "Wyjaśnij prościej": "Explain more simply",
    "Najpierw zadaj pytanie": "Ask a question first",
    "Taka fiszka już jest.": "This flashcard already exists.",
    "Dodano fiszkę": "Flashcard added",
    " do kategorii „{cat}”.": " to the “{cat}” category.",
    "Zwiń panel (Ctrl+J)": "Collapse panel (Ctrl+J)",
    "<p style='color:{text3}'>Wczytywanie notatek…</p>": "<p style='color:{text3}'>Loading notes…</p>",
    "<p style='color:{text3}'>Wczytywanie…</p>": "<p style='color:{text3}'>Loading…</p>",
    "<p style='color:{text2}'>Brak transkrypcji. Użyj „Więcej → Transkrybuj ponownie z nagrania”.</p>":
        "<p style='color:{text2}'>No transcript. Use “More → Re-transcribe from the recording”.</p>",
    "<span style='color:{text3}'>Brak transkrypcji w tym miejscu.</span>":
        "<span style='color:{text3}'>No transcript at this point.</span>",
    "Notatka": "Note",
    "Definicje": "Definitions",
    "Wzory": "Formulas",
    "Przykłady": "Examples",
    "Ważne": "Important",
    "Następna ramka: {lower}": "Next box: {lower}",
    "W tej notatce nie ma: {lower}": "This note has no {lower}",
    "Wszystko": "All",
    "Wszystko {n}": "All {n}",
    "Ściąga jest pusta": "The cheat sheet is empty",
    "Ściąga zbiera definicje, wzory, przykłady i ważne rzeczy z ramek w notatce. Starsze notatki nie mają ramek – "
    "kliknij „Generuj ponownie”.":
        "The cheat sheet collects definitions, formulas, examples and important points from the boxes in the note. "
        "Older notes have no boxes – click “Regenerate”.",
    "Brak slajdów": "No slides",
    "Ten wykład był nagrany bez źródła slajdów.": "This lecture was recorded without a slide source.",
    "Tekst ze wszystkich slajdów": "Text from all slides",
    "Miniatury": "Thumbnails",
    "Usuń slajd": "Delete slide",
    "Usunąć slajd {index}? Zniknie też z notatki.": "Delete slide {index}? It will also disappear from the note.",
    "Poczekaj, aż skończy się zadanie dla tego wykładu.": "Wait until the task for this lecture is finished.",
    "Otwórz plik": "Open file",
    "Slajd {x} · {fmt_time}": "Slide {x} · {fmt_time}",
    "Slajd {index} · {fmt_time}": "Slide {index} · {fmt_time}",
    "Slajd {data}": "Slide {data}",
    "Brak fiszek": "No flashcards",
    "Opanowane: {known} z {n}": "Mastered: {known} of {n}",
    "Przygotuj egzamin": "Prepare an exam",
    "Egzamin próbny z tego wykładu": "Practice exam from this lecture",
    "Pytania A–D, prawda/fałsz i otwarte – każde sprawdzone w tej notatce. Liczbę pytań i poziom wybierzesz na "
    "następnym ekranie.":
        "Multiple-choice, true/false and open questions – each checked against this note. You'll choose the number "
        "of questions and the level on the next screen.",

    # ------------------------------------------------------------------ slajdy, odtwarzacz
    "Kliknij, aby powiększyć": "Click to enlarge",
    "Podgląd slajdu": "Slide preview",
    "Poprzedni (←)": "Previous (←)",
    "Następny (→)": "Next (→)",
    "Zamknij": "Close",
    "({i} z {n})": "({i} of {n})",
    "Nie można wczytać obrazu.": "Couldn't load the image.",
    "Tekst slajdów": "Slide text",
    "Kopiuj wszystko": "Copy all",
    "Zamknij odtwarzacz": "Close player",
    "Nie udało się odtworzyć nagrania: ": "Couldn't play the recording: ",
    "Brak nagrania": "No recording",
    "Ten wykład nie ma pliku audio.": "This lecture has no audio file.",

    # ------------------------------------------------------------------ Zapytaj
    "Odpowiedzi pochodzą wyłącznie z notatki. Jeśli czegoś w niej nie ma, zobaczysz to wprost – AI nie zgaduje. "
    "Każda odpowiedź ma cytat i odnośnik do fragmentu notatki.":
        "Answers come only from the note. If something isn't in it, you'll be told plainly – the AI doesn't guess. "
        "Every answer has a quote and a link to the part of the note.",
    "W trakcie wykładu AI szuka odpowiedzi w gotowych fragmentach notatek i w transkrypcji ostatnich minut. Jeśli "
    "czegoś jeszcze nie było, zobaczysz to wprost – AI nie zgaduje.":
        "During the lecture the AI looks for answers in the finished parts of the notes and the transcript of the "
        "last minutes. If something hasn't come up yet, you'll be told plainly – the AI doesn't guess.",
    "Zadaj pytanie, np. „Jak brzmi twierdzenie o wartości średniej?”":
        "Ask a question, e.g. “What does the mean value theorem say?”",
    "Wyczyść": "Clear",
    "Najpierw potrzebne są notatki": "Notes are needed first",
    "Pytania zadajesz do gotowej notatki. Wygeneruj ją przyciskiem „Generuj notatki”.":
        "You ask questions about a finished note. Generate it with the “Generate notes” button.",
    "Pytaj w trakcie wykładu – np. gdy coś Ci umknęło. Źródłem są gotowe fragmenty notatek i transkrypcja ostatnich "
    "minut.":
        "Ask during the lecture – e.g. when you missed something. The sources are the finished parts of the notes and "
        "the transcript of the last minutes.",
    "Wpisz pytanie z zadania lub ćwiczeń. Odpowiedź powstaje tylko na podstawie tej notatki i zawsze pokazuje cytat, "
    "na którym się opiera.":
        "Type a question from your homework or exercises. The answer is based only on this note and always shows the "
        "quote it relies on.",
    "Zapytaj notatkę": "Ask the note",
    "Przykłady: <i>„Czym jest całka oznaczona?”</i>, <i>„Jakie warunki musi spełniać funkcja…?”</i>":
        "Examples: <i>“What is a definite integral?”</i>, <i>“What conditions must the function meet…?”</i>",
    "Odpowiedź z notatki": "Answer from the note",
    "Częściowo w notatce": "Partly in the note",
    "Brak w notatce": "Not in the note",
    "Nie potwierdzono w notatce": "Not confirmed in the note",
    "<p style='margin:0 0 6px 0'>Tej informacji nie ma w notatce, więc nie podaję odpowiedzi.</p>":
        "<p style='margin:0 0 6px 0'>This information isn't in the note, so no answer is given.</p>",
    "<p style='margin:0 0 6px 0'>Nie udało się potwierdzić odpowiedzi cytatem z notatki – najpewniej tej informacji "
    "w niej nie ma. Nie podaję odpowiedzi, żeby nie wprowadzić Cię w błąd.</p>":
        "<p style='margin:0 0 6px 0'>The answer couldn't be confirmed with a quote from the note – most likely the "
        "information isn't there. No answer is given so as not to mislead you.</p>",
    "<p style='margin:0 0 6px 0; color:{text2}'>Najbliższe tematy w notatce: {links}</p>":
        "<p style='margin:0 0 6px 0; color:{text2}'>Closest topics in the note: {links}</p>",
    "<p style='margin:22px 0 6px 0; font-family:\"{display_family}\"; font-size:13pt; font-weight:600'>{escape}</p>"
    "<p style='color:{text2}'>Szukam odpowiedzi w notatce…</p>":
        "<p style='margin:22px 0 6px 0; font-family:\"{display_family}\"; font-size:13pt; font-weight:600'>{escape}</p>"
        "<p style='color:{text2}'>Looking for the answer in the note…</p>",
    "Model AI jest teraz zajęty innym zadaniem – odpowiedź pojawi się, gdy będzie wolny.":
        "The AI model is busy with another task – the answer will appear when it's free.",
    "Ollama nie działa – uruchom ją i spróbuj ponownie.": "Ollama isn't running – start it and try again.",
    "Nie udało się: {e}": "Failed: {e}",
    "Odpowiedzi pochodzą wyłącznie z notatek z wybranego zakresu – każda z cytatem i odnośnikiem do wykładu. Jeśli "
    "czegoś w nich nie ma, zobaczysz to wprost.":
        "Answers come only from the notes in the selected range – each with a quote and a link to the lecture. If "
        "something isn't in them, you'll be told plainly.",
    "Pytania do notatek z wielu wykładów – np. przy zadaniach domowych albo przed kolokwium.":
        "Questions about notes from many lectures – e.g. for homework or before a test.",
    "W tym zakresie nie ma jeszcze notatek.": "There are no notes in this range yet.",
    "Ta notatka jest pusta.": "This note is empty.",
    "Model nie wskazał fragmentu notatki, który potwierdza odpowiedź.":
        "The model didn't point to a part of the note that confirms the answer.",
    "Część odpowiedzi nie ma potwierdzenia w notatce – sprawdź w źródle.":
        "Part of the answer isn't confirmed by the note – check the source.",
    "Odpowiedź zawiera liczby ({nums}), których nie ma w notatce – traktuj ją ostrożnie i sprawdź w źródle.":
        "The answer contains numbers ({nums}) that aren't in the note – treat it with caution and check the source.",
    "Odpowiedź zawiera sformułowania, których nie ma w notatce – traktuj ją ostrożnie i sprawdź w źródle.":
        "The answer contains wording that isn't in the note – treat it with caution and check the source.",

    # ------------------------------------------------------------------ zadania w tle (postęp, błędy)
    "Brak pliku audio do transkrypcji.": "No audio file to transcribe.",
    "Transkrypcja części {k}/{n}": "Transcribing part {k}/{n}",
    "Dekodowanie dźwięku…": "Decoding audio…",
    "Plik: {name}": "File: {name}",
    "Wykrywanie slajdów w wideo…": "Detecting slides in the video…",
    "Ollama nie działa. Zainstaluj ją z https://ollama.com/download i uruchom, a potem kliknij „{button}”.":
        "Ollama isn't running. Install it from https://ollama.com/download, start it, then click “{button}”.",
    "Pobieranie modelu {model} (jednorazowo)…": "Downloading model {model} (one time)…",
    "Pobieranie modelu: {st}": "Downloading model: {st}",
    "Pobieranie modelu do opisu slajdów {vision} (jednorazowo, ~6 GB)…":
        "Downloading the slide description model {vision} (one time, ~6 GB)…",
    "Pobieranie modelu do slajdów: {st}": "Downloading slide model: {st}",
    "Wczytywanie nagrania {k}/{n}: {name}": "Loading recording {k}/{n}: {name}",
    "Zdjęcia slajdów: {k}/{n} (prostowanie i odczyt tekstu)": "Photos of slides: {k}/{n} (straightening and reading text)",
    "Zdjęcia slajdów ({n})": "Photos of slides ({n})",
    "Generowanie notatek zostało przerwane (aplikacja się zamknęła).":
        "Generating notes was interrupted (the app closed).",
    "Nie udało się odczytać nagrania: {e}": "Couldn't read the recording: {e}",
    "Opisywanie slajdów: {k}/{n}": "Describing slides: {k}/{n}",
    "Nie udało się pobrać modelu {model}: {x}": "Couldn't download model {model}: {x}",
    "Brak połączenia z Ollamą. Czy Ollama jest uruchomiona?": "No connection to Ollama. Is Ollama running?",
    "Ollama zwróciła błąd {status_code}: {x}": "Ollama returned error {status_code}: {x}",
    "Opisy slajdów pominięte ({x}) – notatki z tekstu slajdów.": "Slide descriptions skipped ({x}) – notes from slide text.",
    "Brak transkrypcji i tekstu ze slajdów – nie ma z czego zrobić notatek.":
        "No transcript and no slide text – there's nothing to make notes from.",
    "Notatki: fragment {i}/{n}": "Notes: part {i}/{n}",
    "Nagłówki tematów w języku notatek…": "Topic headings in the notes language…",
    "Zaznaczone fragmenty: {j}/{n}": "Marked parts: {j}/{n}",
    "Szukam informacji o egzaminie…": "Looking for exam information…",
    "Porządkuję tematy w kategorie…": "Grouping topics into categories…",
    "Fiszki: fragment {i}/{n}": "Flashcards: part {i}/{n}",
    "Podsumowanie wykładu…": "Lecture summary…",
    "Podsumowanie: skracanie części {j}/{n}": "Summary: condensing part {j}/{n}",
    "Zapisywanie…": "Saving…",
    "Dysk Google ({c})": "Google Drive ({c})",
    "Na egzamin": "For the exam",
    "Ciekawe": "Interesting",
    "Niejasne": "Unclear",
    "Wykład {now:%d.%m.%Y %H:%M}": "Lecture {now:%m/%d/%Y %H:%M}",

    # ------------------------------------------------------------------ fiszki
    "{due} dziś": "{due} today",
    "na dziś gotowe": "done for today",
    "{known} opanowane · {learning} w nauce · {new} nowe": "{known} mastered · {learning} learning · {new} new",
    "Zacznij serię": "Start a streak",
    "jutro": "tomorrow",
    "OPIS AI": "AI DESCRIPTION",
    "odtwórz fragment": "play this part",
    "slajd {a}": "slide {a}",
    "slajdy {a}–{b}": "slides {a}–{b}",
    "Cel dzienny: {goal} ocenionych fiszek (zmiana w Ustawieniach)": "Daily goal: {goal} rated cards (change in Settings)",
    "cel osiągnięty ✓": "goal reached ✓",
    "cel dzienny": "daily goal",
    "Edytuj kartę": "Edit card",
    "PYTANIE": "QUESTION",
    "ODPOWIEDŹ": "ANSWER",
    "Wzory piszesz jak w notatce, np. $x^2$. Zakreślenie: ==tekst==.":
        "Write formulas like in the note, e.g. $x^2$. Highlight: ==text==.",
    "Zapisz": "Save",
    "NAUKA": "STUDY",
    "Ucz się wszystkich": "Study all",
    "Ucz się wszystkich · {due}": "Study all · {due}",
    "KATEGORIE": "CATEGORIES",
    "Przeglądaj": "Browse",
    "Zakończ sesję": "End session",
    "Spacja – pokaż odpowiedź": "Space – show answer",
    "E — edytuj kartę": "E — edit card",
    "Pokaż odpowiedź · Spacja": "Show answer · Space",
    "Spacja – odpowiedź · 1 / 2 – ocena · Ctrl+Z – cofnij · E – edytuj":
        "Space – answer · 1 / 2 – rate · Ctrl+Z – undo · E – edit",
    "Powtórz wszystkie": "Review all",
    "Powtórz wszystkie · {n}": "Review all · {n}",
    "Na dziś wszystko": "All done for today",
    "Kolejne fiszki wrócą w wyznaczonym dniu (1, 3, 7… dni). Możesz też powtórzyć wszystkie od nowa.":
        "Cards come back on their scheduled day (1, 3, 7… days). You can also review them all again.",
    "Wszystkie fiszki": "All flashcards",
    "Wszystkie kategorie": "All categories",
    "Wszystkie kategorie · {due}": "All categories · {due}",
    "<p style='color:{text3}'>Brak fiszek w tym zakresie.</p>": "<p style='color:{text3}'>No flashcards in this range.</p>",
    "{due} do powtórki dziś": "{due} due today",
    "{total} wszystkie": "{total} total",
    "{name} · karta {i} z {n}": "{name} · card {i} of {n}",
    "Sesja zakończona": "Session finished",
    "Ocenione w tej sesji: {done}. ": "Rated this session: {done}. ",
    "Jeszcze nie · 1\nwróci w tej sesji": "Not yet · 1\ncomes back this session",
    "Umiem · 2\nnastępna powtórka {nl}": "I know it · 2\nnext review {nl}",
    "Z notatki:": "From the note:",

    # ------------------------------------------------------------------ egzamin próbny
    "Łatwy": "Easy",
    "Średni": "Medium",
    "Trudny": "Hard",
    "Test z Twoich notatek – z jednego wykładu albo całego przedmiotu. Każde pytanie opiera się na konkretnym "
    "fragmencie notatki, więc od razu zobaczysz, skąd jest odpowiedź.":
        "A test from your notes – from one lecture or a whole subject. Every question is based on a specific part of "
        "a note, so you'll see right away where the answer comes from.",
    "Zakres": "Scope",
    "Z czego": "From",
    "Cały przedmiot: ": "Whole subject: ",
    "Liczba pytań": "Number of questions",
    "Pytania": "Questions",
    "Pytania otwarte sprawdza AI, porównując Twoją odpowiedź z notatką.":
        "Open questions are graded by the AI by comparing your answer with the note.",
    "Jednokrotnego wyboru (A–D)": "Multiple choice (A–D)",
    "Prawda / fałsz": "True / false",
    "Otwarte": "Open",
    "Poziom": "Level",
    "Np. „egzamin obejmuje wykłady 3–6”, „dużo pytań o definicje”, „prowadzący mówił, że będzie zadanie z "
    "twierdzenia Lagrange’a”…":
        "E.g. “the exam covers lectures 3–6”, “lots of questions on definitions”, “the lecturer said there will be a "
        "problem on Lagrange's theorem”…",
    "Twoje wskazówki": "Your hints",
    "Uwzględnij informacje o egzaminie z wykładów": "Use exam information from the lectures",
    "Wzmianki prowadzącego typu „to będzie na egzaminie” i fragmenty zaznaczone jako „Na egzamin”.":
        "Lecturer remarks like “this will be on the exam” and parts marked “For the exam”.",
    "Utwórz egzamin": "Create exam",
    "Poprzednie egzaminy": "Previous exams",
    "Najpierw potrzebne są wykłady z gotowymi notatkami.": "You need lectures with finished notes first.",
    " · najlepszy wynik {best}%": " · best score {best}%",
    "Rozwiąż": "Take",
    "Wybierz przynajmniej jeden rodzaj pytań.": "Choose at least one question type.",
    "Układam pytania i sprawdzam każde w notatkach…": "Writing questions and checking each one against the notes…",
    "Twoja odpowiedź…": "Your answer…",
    "Sprawdź odpowiedź": "Check answer",
    "Zobacz w notatce": "See in note",
    "Zobacz w notatce: {get}": "See in note: {get}",
    "Dalej": "Next",
    "Zobacz wynik": "See result",
    "Pytanie {x} z {n}": "Question {x} of {n}",
    "Jednokrotny wybór": "Multiple choice",
    "Prawda czy fałsz?": "True or false?",
    "Pytanie otwarte": "Open question",
    "Prawda": "True",
    "Fałsz": "False",
    "<span style='color:{green}'>✓ Dobrze</span>": "<span style='color:{green}'>✓ Correct</span>",
    "<span style='color:{red}'>✗ Źle</span>": "<span style='color:{red}'>✗ Wrong</span>",
    "✓ Dobrze": "✓ Correct",
    "◐ Częściowo": "◐ Partly",
    "✗ Źle": "✗ Wrong",
    "Nie udało się sprawdzić: {e}": "Couldn't check: {e}",
    "<b>Wzorcowa odpowiedź:</b> {text_to_html}": "<b>Model answer:</b> {text_to_html}",
    "Powtórz błędne": "Retry wrong ones",
    "Rozwiąż jeszcze raz": "Take again",
    "Nowy egzamin": "New exam",
    "Wynik: {score}%": "Score: {score}%",
    "Odpowiedziałeś na {n} z {n2} pytań. ": "You answered {n} of {n2} questions. ",
    "Świetnie – wszystko dobrze!": "Great – all correct!",
    "Do powtórki: {n}. Kliknij temat, żeby otworzyć ten fragment notatki.":
        "To review: {n}. Click a topic to open that part of the note.",
    "Poprawnie:": "Correct:",
    "Brak odpowiedzi": "No answer",
    "W wybranym zakresie nie ma wykładów z gotowymi notatkami.": "There are no lectures with finished notes in the "
                                                                "selected range.",
    "Notatki są puste.": "The notes are empty.",
    "Układam pytania… {n}/{n2} · szacuję czas…": "Writing questions… {n}/{n2} · estimating time…",
    "Układam pytania… {n}/{n2} · zostało mniej niż minuta": "Writing questions… {n}/{n2} · less than a minute left",
    "Układam pytania… {n}/{n2} · zostało około {m} min": "Writing questions… {n}/{n2} · about {m} min left",
    "Zwalniam pamięć po innych modelach i ładuję model AI…": "Freeing memory from other models and loading the AI model…",
    "W wyznaczonym czasie nie udało się ułożyć żadnego pytania. Wybierz „Szybciej” albo mniejszy zakres.":
        "No questions could be written in the time limit. Choose “Faster” or a smaller scope.",
    "Udało się ułożyć {n} z {n2} pytań w wyznaczonym czasie.": "{n} of {n2} questions were written within the time limit.",
    "Szybciej": "Faster",
    "Dokładniej": "More accurate",
    "Tempo": "Speed",
    "Szybciej – mniejszy model AI. Dokładniej – staranniejsze pytania, ale dłużej. Najwyżej 25 min.":
        "Faster – a smaller AI model. More accurate – more careful questions, but slower. 25 min at most.",
    "Nie udało się ułożyć pytań potwierdzonych w notatkach. Spróbuj ponownie.":
        "Couldn't write questions confirmed by the notes. Try again.",
    "Brak odpowiedzi.": "No answer.",

    # ------------------------------------------------------------------ motywy
    "Zielony, papierowy – domyślny.": "Green, papery – the default.",
    "Granatowy, miękki, zaokrąglony.": "Navy, soft, rounded.",
    "Bordowy, książkowy, ostre rogi.": "Burgundy, bookish, sharp corners.",

    # ------------------------------------------------------------------ ekran przygotowania (pierwsze uruchomienie)
    "Przygotowanie": "Setup",
    "Przygotowuję wszystko do pierwszego wykładu": "Getting everything ready for your first lecture",
    "Doinstalowuję nowości po aktualizacji": "Installing what's new after the update",
    "Na jaki komputer przygotować aplikację?": "What kind of computer should the app be set up for?",
    "Sprawdzam procesor, pamięć i kartę graficzną…": "Checking the processor, memory and graphics card…",
    "Wybrano automatycznie po sprawdzeniu sprzętu.": "Chosen automatically after checking your hardware.",
    "Ten profil może być za ciężki dla tego komputera – notatki będą powstawać wolno.":
        "This profile may be too heavy for this computer – notes will be slow.",
    "Lżejszy niż polecany – szybciej, ale notatki mogą być trochę mniej dokładne.":
        "Lighter than recommended – faster, but notes may be a little less accurate.",
    "{msg} Pobierze się ok. {gb}. Profil zmienisz później w Ustawieniach → Wydajność.":
        "{msg} About {gb} will be downloaded. You can change the profile later in Settings → Performance.",
    "Zainstaluj": "Install",
    "Zainstaluj · {x}": "Install · {x}",
    "Zminimalizuj": "Minimize",
    "To zajmie chwilę.": "This will take a moment.",
    "Coś poszło nie tak": "Something went wrong",
    "Spróbuj ponownie": "Try again",
    "Gotowe! Otwieram aplikację…": "Done! Opening the app…",
    "Przerwać?": "Stop?",
    "Przerwać przygotowanie? Dokończy się przy następnym uruchomieniu aplikacji.":
        "Stop the setup? It will continue the next time you open the app.",
    "Biblioteki aplikacji": "App libraries",
    "Model rozpoznawania mowy": "Speech recognition model",
    "Modele AI do notatek": "AI models for notes",
    "Skrót na pulpicie": "Desktop shortcut",
    "Brak połączenia z internetem. Sprawdź sieć i spróbuj ponownie.":
        "No internet connection. Check your network and try again.",
    "Za mało miejsca na dysku. Zwolnij kilka GB i spróbuj ponownie.": "Not enough disk space. Free up a few GB and try "
                                                                    "again.",
    "kod błędu {rc}": "error code {rc}",
    "Sprawdzam: {x}": "Checking: {x}",
    "Pobieram biblioteki: {x} · {gb} z {gb2}": "Downloading libraries: {x} · {gb} of {gb2}",
    "Instaluję biblioteki…": "Installing libraries…",
    "Odczyt tekstu ze slajdów (OCR)…": "Reading text from slides (OCR)…",
    "Pobieram model rozpoznawania mowy · {gb} z {gb2}": "Downloading the speech recognition model · {gb} of {gb2}",
    "Pobieram Ollamę · {gb} z {total}": "Downloading Ollama · {gb} of {total}",
    "Pobieram Ollamę · {gb}": "Downloading Ollama · {gb}",
    "Instaluję Ollamę…": "Installing Ollama…",
    "Rozpakowuję Ollamę…": "Unpacking Ollama…",
    "Uruchamiam Ollamę…": "Starting Ollama…",
    "Ollama nie odpowiada.": "Ollama isn't responding.",
    "Nie udało się zainstalować Ollamy – pobierz ją z ollama.com/download.":
        "Couldn't install Ollama – download it from ollama.com/download.",
    "Ollama nie działa – modele pobiorą się przy pierwszych notatkach.":
        "Ollama isn't running – the models will download with your first notes.",
    "Pobieram model {short} · {gb} z {total}": "Downloading model {short} · {gb} of {total}",
    "Pobieram model {short}": "Downloading model {short}",
    "Nie pobrano: {models} – pobiorą się przy pierwszych notatkach.":
        "Not downloaded: {models} – they'll download with your first notes.",
    "W tym pliku nie ma ścieżki dźwiękowej.": "This file has no audio track.",

    # ------------------------------------------------------------------ aktualizator (wersja z GitHuba)
    "Nie ustawiono repozytorium na GitHubie (np. „uzytkownik/wyklady”).": "No GitHub repository set (e.g. “user/lectures”).",
    "GitHub odpowiedział błędem {code}.": "GitHub returned error {code}.",
    "W repozytorium nie ma pliku _internal/app/version.py.": "The repository has no _internal/app/version.py file.",
    "Anulowano.": "Cancelled.",
    "Tę wersję aktualizuje Microsoft Store.": "This version is updated by the Microsoft Store.",
    "Aktualizacja działa w aplikacji uruchomionej z Wykłady.app.": "Updating works in the app launched from Wykłady.app.",
    "Wykłady działają prosto z pobranego pliku. Przeciągnij Wykłady do folderu Aplikacje, uruchom je stamtąd i "
    "zaktualizuj ponownie.":
        "Wykłady is running straight from the downloaded file. Drag Wykłady to the Applications folder, open it from "
        "there and update again.",
    "Aktualizacja działa w wersji zainstalowanej z Wykłady.exe (folder z plikiem Wykłady.exe i podfolderem _internal).":
        "Updating works in the version installed from Wykłady.exe (the folder with Wykłady.exe and the _internal "
        "subfolder).",
    "Brak uprawnień do zapisu w Wykłady.app – przeciągnij aplikację do folderu Aplikacje.":
        "No permission to write to Wykłady.app – drag the app to the Applications folder.",
    "Brak uprawnień do zapisu w folderze aplikacji – przenieś go np. do Dokumentów.":
        "No permission to write to the app folder – move it, e.g. to Documents.",
    "Pobrana paczka nie wygląda na aplikację Wykłady (brak _internal/app).":
        "The downloaded package doesn't look like the Wykłady app (no _internal/app).",
    "Nie znaleziono Wykłady.app.": "Wykłady.app not found.",
    "Nie udało się otworzyć pobranego pliku .dmg: {x}": "Couldn't open the downloaded .dmg file: {x}",
    "Pobrana paczka nie wygląda na aplikację Wykłady (brak Wykłady.app).":
        "The downloaded package doesn't look like the Wykłady app (no Wykłady.app).",

    # ------------------------------------------------------------------ macOS: dźwięk, ekran, zgody
    "rozmiar właściwości": "property size",
    "właściwość": "property",
    "{what}: błąd Core Audio {txt}": "{what}: Core Audio error {txt}",
    "Core Audio: {get_str}": "Core Audio: {get_str}",
    "Urządzenie {d}": "Device {d}",
    "start urządzenia": "device start",
    "urządzenie zbiorcze": "aggregate device",
    "Core Audio (aplikacja)": "Core Audio (app)",
    "Core Audio (cały system)": "Core Audio (whole system)",
    "Ten macOS nie ma process taps (potrzebny macOS 14.4 lub nowszy)":
        "This macOS has no process taps (macOS 14.4 or later required)",
    "Ta aplikacja jeszcze nic nie grała": "This app hasn't played anything yet",
    "ScreenCaptureKit nie odpowiedział": "ScreenCaptureKit didn't respond",
    "ScreenCaptureKit: {err}": "ScreenCaptureKit: {err}",
    "ScreenCaptureKit: {x}": "ScreenCaptureKit: {x}",
    "ScreenCaptureKit: {localizeddescription}": "ScreenCaptureKit: {localizeddescription}",
    "ScreenCaptureKit: brak ekranu": "ScreenCaptureKit: no display",
    "ScreenCaptureKit nie widzi tej aplikacji": "ScreenCaptureKit can't see this app",
    "ScreenCaptureKit (aplikacja)": "ScreenCaptureKit (app)",
    "ScreenCaptureKit (cały system)": "ScreenCaptureKit (whole system)",
    "Nie udało się przechwycić dźwięku {what}.\n": "Couldn't capture audio from {what}.\n",
    "\n\nSprawdź zgody w Ustawieniach systemowych → Prywatność i ochrona → Nagrywanie ekranu i dźwięku systemu.":
        "\n\nCheck the permissions in System Settings → Privacy & Security → Screen & System Audio Recording.",
    "\nMożesz też spróbować opcji „Cały dźwięk systemowy”.": "\nYou can also try the “All system audio” option.",
    "Brak zgody na nagrywanie ekranu – zezwól w Ustawieniach systemowych i uruchom Wykłady ponownie":
        "No screen recording permission – allow it in System Settings and restart Wykłady",
    "brak listy okien": "no window list",
    "🖥 Monitor {i}": "🖥 Monitor {i}",
    "Ekran został odłączony": "The display was disconnected",
    "Okno jest zminimalizowane albo niedostępne": "The window is minimized or unavailable",
    "pusty zrzut": "empty screenshot",
    "Nie udało się złapać okna: {e}": "Couldn't capture the window: {e}",
    "Nie udało się zrobić zrzutu ekranu: {e}": "Couldn't take a screenshot: {e}",
    "Dostęp do mikrofonu": "Microphone access",
    "Nagrywanie dźwięku aplikacji": "App audio recording",
    "Nagrywanie ekranu (slajdy)": "Screen recording (slides)",
    "Wykłady nagrywają mikrofon tylko w trakcie nagrywania, a dźwięk zostaje na tym Macu.":
        "Wykłady records the microphone only while recording, and the audio stays on this Mac.",
    "Żeby nagrać wykład z Teams, Zooma albo przeglądarki, macOS musi pozwolić Wykładom słuchać dźwięku wybranej "
    "aplikacji. Nic nie wychodzi poza tego Maca.":
        "To record a lecture from Teams, Zoom or a browser, macOS must allow Wykłady to listen to the selected app's "
        "audio. Nothing leaves this Mac.",
    "Slajdy są łapane ze zrzutów wybranego ekranu albo okna. macOS wymaga na to zgody na nagrywanie ekranu.":
        "Slides are captured from screenshots of the selected screen or window. macOS requires screen recording "
        "permission for this.",
    "Ustawienia systemowe › Prywatność i ochrona › Mikrofon › włącz „Wykłady”.":
        "System Settings › Privacy & Security › Microphone › turn on “Wykłady”.",
    "Ustawienia systemowe › Prywatność i ochrona › Nagrywanie ekranu i dźwięku systemu › w części „Tylko nagrywanie "
    "dźwięku systemu” włącz „Wykłady”.":
        "System Settings › Privacy & Security › Screen & System Audio Recording › under “System Audio Recording Only” "
        "turn on “Wykłady”.",
    "Ustawienia systemowe › Prywatność i ochrona › Nagrywanie ekranu i dźwięku systemu › włącz „Wykłady”, potem "
    "uruchom Wykłady ponownie.":
        "System Settings › Privacy & Security › Screen & System Audio Recording › turn on “Wykłady”, then restart "
        "Wykłady.",

    # ------------------------------------------------------------------ odinstalowanie
    "Odinstaluj": "Uninstall",
    "Odinstaluj aplikację": "Uninstall the app",
    "Odinstaluj aplikację…": "Uninstall the app…",
    "Usuń aplikację z komputera": "Remove the app from this computer",
    "Usuwa biblioteki, modele AI i ustawienia – tylko to, co zainstalowała aplikacja. Przed usunięciem zobaczysz "
    "listę i zdecydujesz, co zostaje. Notatki i nagrania domyślnie zostają.":
        "Removes libraries, AI models and settings – only what the app installed. Before anything is removed you "
        "will see a list and decide what stays. Your notes and recordings stay by default.",
    "Trwa pobieranie modeli – odinstaluj, gdy się skończy.": "Models are downloading – uninstall when it finishes.",
    "Trwa nagrywanie – zakończ je, zanim odinstalujesz aplikację.":
        "Recording in progress – stop it before uninstalling the app.",
    "Trwa: {name}. Odinstaluj aplikację, gdy się skończy (albo przerwij zadanie).":
        "In progress: {name}. Uninstall the app when it finishes (or cancel the task).",
    "Odinstalować {app}?": "Uninstall {app}?",
    "Zaznacz, co usunąć. Usuwamy tylko to, co zainstalowała aplikacja – programy i modele, które były na komputerze "
    "wcześniej, zostają.":
        "Choose what to remove. Only things the app installed are removed – programs and models that were on this "
        "computer before stay.",
    "Tryb próbny: nic nie zostanie usunięte, lista trafi do logu.":
        "Dry run: nothing will be removed, the list goes to the log.",
    "liczę…": "counting…",
    "Nic nie zaznaczono": "Nothing selected",
    "Liczę rozmiar…": "Counting the size…",
    "Zwolnisz ok. {x}": "You will free about {x}",
    "Zwolnisz ok. {x} – liczę dalej…": "You will free about {x} – still counting…",
    "Twoje notatki, nagrania i fiszki zostają w folderze {path}.":
        "Your notes, recordings and flashcards stay in {path}.",
    "Razem z notatkami, nagraniami i fiszkami.": "Including your notes, recordings and flashcards.",
    "Sam pakiet SlideScribe usuniesz na końcu w Ustawieniach Windows.":
        "You will remove the SlideScribe package itself at the end, in Windows Settings.",
    "Tego nie da się cofnąć.": "This cannot be undone.",
    "Usuwa się razem z plikami programu.": "Removed together with the program files.",
    "Usunąć notatki i nagrania?": "Delete notes and recordings?",
    "Usunąć na zawsze {lectures} z folderu {path}? Razem z nagraniami, slajdami, notatkami i fiszkami. Tego nie da "
    "się cofnąć.":
        "Permanently delete {lectures} from {path}? Including recordings, slides, notes and flashcards. This cannot "
        "be undone.",
    "Usunąć na zawsze folder {path} z notatkami i fiszkami? Tego nie da się cofnąć.":
        "Permanently delete the folder {path} with your notes and flashcards? This cannot be undone.",
    "Usuń na zawsze": "Delete permanently",
    "Biblioteki aplikacji i Python": "App libraries and Python",
    "Pobrane przy pierwszym uruchomieniu (folder runtime).": "Downloaded on first launch (the runtime folder).",
    "Modele rozpoznawania mowy (Whisper)": "Speech recognition models (Whisper)",
    "Modele AI pobrane przez aplikację (Ollama)": "AI models downloaded by the app (Ollama)",
    "Ollama": "Ollama",
    "Zainstalowana przez aplikację.": "Installed by the app.",
    "Była na komputerze przed aplikacją albo zainstalowano ją osobno – zostaje.":
        "It was on this computer before the app or was installed separately – it stays.",
    "Ustawienia, log, pamięć podręczna": "Settings, log, cache",
    "Ustawienia aplikacji, dziennik zdarzeń i pliki tymczasowe.": "App settings, event log and temporary files.",
    "Skróty na pulpicie i w menu Start": "Desktop and Start menu shortcuts",
    "Pliki programu": "Program files",
    "Wykłady.app trafi do Kosza.": "Wykłady.app will be moved to the Trash.",
    "Moje notatki, nagrania i fiszki": "My notes, recordings and flashcards",
    "{app} – odinstalowywanie": "{app} – uninstalling",
    "Usuwam to, co zainstalowała aplikacja": "Removing what the app installed",
    "tryb próbny – nic nie jest usuwane": "dry run – nothing is removed",
    "Odinstalowywanie": "Uninstalling",
    "Nie wyłączaj komputera – to potrwa chwilę.": "Don't turn off the computer – this will take a moment.",
    "Gotowe – zwolniono {x}": "Done – {x} freed",
    "Nie wszystko się udało – {title}: {note}": "Not everything worked – {title}: {note}",
    "Python i biblioteki": "Python and libraries",
    "Modele mowy (Whisper)": "Speech models (Whisper)",
    "Modele AI (Ollama)": "AI models (Ollama)",
    "Ustawienia i log": "Settings and log",
    "Skróty": "Shortcuts",
    "Notatki i nagrania": "Notes and recordings",
    "szczegóły w logu": "details in the log",
    "Reszta plików usunie się sama zaraz po zamknięciu aplikacji.":
        "The remaining files will be removed automatically right after the app closes.",
    "Na koniec usuń sam pakiet: po kliknięciu „Zamknij” otworzą się Ustawienia Windows – kliknij SlideScribe → "
    "Odinstaluj.":
        "Finally, remove the package itself: after you click “Close”, Windows Settings will open – click "
        "SlideScribe → Uninstall.",
    "Wszystko usunięte.": "Everything removed.",
    "Sprzątanie po zamknięciu": "Cleanup after closing",
    "Zatrzymuję Ollamę i zwalniam modele…": "Stopping Ollama and unloading models…",
    "Usuwam modele AI…": "Removing AI models…",
    "Przenoszę Ollamę do Kosza…": "Moving Ollama to the Trash…",
    "Usuwam pozostałości Ollamy…": "Removing Ollama leftovers…",
    "Odinstalowuję Ollamę…": "Uninstalling Ollama…",
    "Deinstalator Ollamy nie skończył – usuń Ollamę w Ustawieniach Windows → Aplikacje.":
        "The Ollama uninstaller didn't finish – remove Ollama in Windows Settings → Apps.",
    "Usuwam model mowy {x}…": "Removing speech model {x}…",
    "Usuwam wykład: {x}": "Deleting lecture: {x}",
    "Usuwam notatki…": "Deleting notes…",
    "Usuwam skróty…": "Removing shortcuts…",
    "Usuwam ustawienia i log…": "Removing settings and log…",
    "Python i biblioteki usuną się po zamknięciu aplikacji": "Python and libraries will be removed after the app closes",
    "To folder z kodem źródłowym (git) – pliki programu zostają.":
        "This is a source code folder (git) – program files stay.",
    "Przenoszę Wykłady.app do Kosza…": "Moving Wykłady.app to the Trash…",
    "Pliki programu usuną się po zamknięciu aplikacji": "Program files will be removed after the app closes",
    # 2.3 – źródło dźwięku i szybki start nagrywania
    "czeka na dźwięk": "waiting for sound",
    "Szukaj…": "Search…",
    "Szukaj źródła dźwięku": "Search audio sources",
    "ostatnio używane": "last used",
    "Programy do spotkań i przeglądarki": "Meeting apps and browsers",
    "URUCHAMIAM NAGRYWANIE…": "STARTING RECORDING…",
    "Uruchamiam nagrywanie…": "Starting recording…",
    "Przerwij uruchamianie – nic nie zostanie nagrane": "Stop starting – nothing will be recorded",
    "Nagrywanie anulowane.": "Recording cancelled.",
    "Kończę poprzednie uruchamianie – spróbuj za chwilę.": "Finishing the previous start – try again in a moment.",
    "Wybierz ekran albo okno ze slajdami.": "Choose the screen or window with the slides.",
    "Nie udało się rozpocząć nagrywania": "Could not start recording",
    "Wybierz źródło dźwięku.": "Choose an audio source.",
    "Pierwszy fragment tekstu pojawi się po około 20–30 sekundach mowy.":
        "The first piece of text will appear after about 20–30 seconds of speech.",
    # --- sprawdzenie przed nagrywaniem (2.3)
    "folderu Aplikacje": "the Applications folder",
    "menu Start": "the Start menu",
    "Ollama nie jest uruchomiona": "Ollama is not running",
    "Bez niej nie powstaną notatki ani odpowiedzi na pytania.": "Without it there will be no notes and no answers to questions.",
    "Uruchom Ollamę": "Start Ollama",
    "Brakuje modelu {name}": "Model {name} is missing",
    "Pobierz model": "Download model",
    "Aplikacja „{name}” jest zamknięta": "“{name}” is closed",
    "Źródło dźwięku nie działa": "The audio source is not working",
    "Wybierz inne źródło": "Choose another source",
    "Nie da się złapać slajdów": "Slides can’t be captured",
    "Ollama nie jest zainstalowana": "Ollama is not installed",
    "Bez Ollamy nie powstaną notatki ani odpowiedzi na pytania.":
        "Without Ollama there will be no notes and no answers to questions.",
    "Pobierz Ollamę": "Get Ollama",
    "Kliknij „Uruchom Ollamę” – to potrwa kilka sekund.": "Click “Start Ollama” – it takes a few seconds.",
    "Albo otwórz Ollamę z {where}.": "Or open Ollama from {where}.",
    "Kliknij „Pobierz model” – to ok. {gb} GB, potrzebny jest internet.":
        "Click “Download model” – about {gb} GB, an internet connection is needed.",
    "Pobieranie może trwać w tle, także w trakcie nagrywania.": "It can download in the background, even while recording.",
    "Nie ma skąd nagrać dźwięku wykładu.": "There’s nothing to record the lecture audio from.",
    "Otwórz „{name}” i włącz wykład.": "Open “{name}” and start the lecture.",
    "Kliknij „Wybierz inne źródło” i wskaż ją na liście (albo inną aplikację lub mikrofon).":
        "Click “Choose another source” and pick it from the list (or another app or a microphone).",
    "Wybrane urządzenie ({name}) jest odłączone albo niedostępne.":
        "The selected device ({name}) is disconnected or unavailable.",
    "Podłącz urządzenie ponownie albo wybierz inne.": "Plug the device back in or choose another one.",
    "Kliknij „Wybierz inne źródło” i wskaż źródło na liście.": "Click “Choose another source” and pick one from the list.",
    "Kliknij „Wybierz inne źródło”, żeby wskazać inny ekran albo okno.":
        "Click “Choose another source” to pick a different screen or window.",
    "„Nagrywaj mimo to” nagra sam dźwięk – slajdy możesz dodać później z plików.":
        "“Record anyway” records audio only – you can add slides from files later.",
    "Mało miejsca na dysku": "Low disk space",
    "Zostało tylko {gb} GB w folderze biblioteki. Godzina wykładu to zwykle 50–200 MB, ale notatki, slajdy i modele "
    "też potrzebują miejsca.":
        "Only {gb} GB left in the library folder. An hour of lecture is usually 50–200 MB, but notes, slides and "
        "models need space too.",
    "Kliknij „Pobierz Ollamę” – otworzy się strona ollama.com.": "Click “Get Ollama” – the ollama.com page will open.",
    "Zainstaluj Ollamę i uruchom ją.": "Install Ollama and start it.",
    "Wróć tutaj – brakujące modele pobierzesz jednym kliknięciem.":
        "Come back here – you can download the missing models with one click.",
    "Bez niego nie powstaną notatki po wykładzie.": "Without it, no notes will be made after the lecture.",
    "Bez niego nie będzie notatek na żywo – notatki powstaną po zakończeniu.":
        "Without it there will be no live notes – notes will be made after recording.",
    "Bez niego slajdy nie dostaną opisów obrazów i wykresów.":
        "Without it, slides won’t get descriptions of images and charts.",
    "Bez niego nie powstaną odpowiedzi na pytania.": "Without it, questions can’t be answered.",
    "Brakuje modelu rozpoznawania mowy": "The speech recognition model is missing",
    "Model {name} nie jest jeszcze pobrany. Pobierze się sam przy pierwszej transkrypcji (ok. {gb} GB) – bez "
    "internetu transkrypcja nie zadziała.":
        "Model {name} isn’t downloaded yet. It will download by itself at the first transcription (about {gb} GB) – "
        "without internet, transcription won’t work.",
    "Okno „{name}” jest zamknięte albo zminimalizowane.": "The “{name}” window is closed or minimized.",
    "Nie udało się zrobić zrzutu ekranu.": "Could not take a screenshot.",
    "Otwórz okno ze slajdami i nie minimalizuj go (może być zasłonięte).":
        "Open the window with the slides and don’t minimize it (it can be covered).",
    "Sprawdź, czy ekran jest podłączony i włączony.": "Check that the screen is connected and turned on.",
    "Usuń niepotrzebne pliki albo opróżnij Kosz.": "Delete files you don’t need or empty the Recycle Bin.",
    "Albo przenieś bibliotekę na inny dysk: Ustawienia → Biblioteka.":
        "Or move the library to another drive: Settings → Library.",
    "Transkrypcja nie działa": "Transcription is not working",
    "Brakuje bibliotek do rozpoznawania mowy ({x}).": "Speech recognition libraries are missing ({x}).",
    "Transkrypcja pójdzie na procesorze (wolniej)": "Transcription will run on the processor (slower)",
    "Karta graficzna NVIDIA nie dała się uruchomić do rozpoznawania mowy. Wszystko zadziała, tylko tekst będzie się "
    "pojawiał wolniej.":
        "The NVIDIA graphics card couldn’t be used for speech recognition. Everything will work, text will just "
        "appear more slowly.",
    "Przełącz na CPU": "Switch to CPU",
    "Kliknij „Pobierz model” – pobieranie idzie w tle, także w trakcie nagrywania.":
        "Click “Download model” – it downloads in the background, even while recording.",
    "Potrzebny jest internet.": "An internet connection is needed.",
    "Okno „{name}” jest zminimalizowane – zminimalizowanego okna nie da się nagrać.":
        "The “{name}” window is minimized – a minimized window can’t be recorded.",
    "Zamknij aplikację i uruchom ją ponownie.": "Close the app and open it again.",
    "Jeśli to nie pomoże: Ustawienia → Aktualizacje → „Sprawdź aktualizacje” albo pobierz aplikację jeszcze raz ze "
    "strony.":
        "If that doesn’t help: Settings → Updates → “Check for updates”, or download the app again from the website.",
    "Kliknij „Przełącz na CPU”, żeby aplikacja nie próbowała już karty graficznej (dobierze lżejszy model).":
        "Click “Switch to CPU” so the app stops trying the graphics card (it will pick a lighter model).",
    "Jeśli chcesz używać karty: zaktualizuj sterownik NVIDIA i uruchom komputer ponownie.":
        "To use the graphics card: update the NVIDIA driver and restart the computer.",
    "Pobieram model {name}…": "Downloading model {name}…",
    "Pobieram model {name}": "Downloading model {name}",
    "Nagrywaj mimo to": "Record anyway",
    "Nagrywanie się nie rozpoczęło. Napraw problem i spróbuj jeszcze raz.":
        "Recording didn’t start. Fix the problem and try again.",
    "To potrwa kilka sekund.": "This takes a few seconds.",
    "Bez naprawy nagranie może być niepełne. Napraw problem albo nagrywaj mimo to.":
        "Without a fix the recording may be incomplete. Fix the problem or record anyway.",
    "Dźwięk już się nagrywa w tle – nic nie tracisz, gdy czytasz ten komunikat.":
        "Audio is already being recorded in the background – you lose nothing while reading this.",
    "Wróć": "Back",
    "Przerwij – nic nie zostanie zapisane": "Stop – nothing will be saved",
    "Nie udało się uruchomić Ollamy.": "Could not start Ollama.",
    "Ollama nie jest zainstalowana – notatki i odpowiedzi na pytania nie powstaną":
        "Ollama is not installed – no notes and no answers to questions",
    "Pobierz ją ze strony ollama.com, zainstaluj i uruchom.": "Get it from ollama.com, install it and start it.",
    "Nie udało się pobrać modelu {name}. Sprawdź internet i spróbuj ponownie.":
        "Could not download model {name}. Check your internet connection and try again.",
    "Ollama nie działa – odpowiedzi na pytania nie powstaną": "Ollama isn’t running – questions can’t be answered",
    "Ollama nie działa – notatki i odpowiedzi na pytania nie powstaną":
        "Ollama isn’t running – no notes and no answers to questions",
    "Kliknij „Uruchom Ollamę” albo otwórz ją z {where}.": "Click “Start Ollama” or open it from {where}.",
    "Bez nich część notatek nie powstanie.": "Without them, some notes won’t be made.",
    "Do pobrania ok. {gb} GB.": "About {gb} GB to download.",
    "NIE UDAŁO SIĘ ROZPOCZĄĆ": "COULD NOT START",
    "Wybierz źródło dźwięku, które teraz działa.": "Choose an audio source that works right now.",
    "Wybierz ekran albo okno, które jest teraz widoczne.": "Choose a screen or window that is visible right now.",
    "Nie udało się uruchomić Ollamy – otwórz ją z {where}.": "Could not start Ollama – open it from {where}.",
    "Nie udało się pobrać modelu. Sprawdź internet i spróbuj ponownie.":
        "Could not download the model. Check your internet connection and try again.",
    "Powód: {err}": "Reason: {err}",
    "Nie udało się pobrać modelu.": "Could not download the model.",
    "Naprawione – wszystko działa.": "Fixed – everything works.",
    "Sprawdź, czy wybrane źródło dźwięku i ekran są wciąż dostępne.":
        "Check that the selected audio source and screen are still available.",
    "Kliknij „Wybierz inne źródło” albo spróbuj jeszcze raz.": "Click “Choose another source” or try again.",
    "Pobieram model rozpoznawania mowy…": "Downloading the speech recognition model…",
    "Pobieram model rozpoznawania mowy · {x}%": "Downloading the speech recognition model · {x}%",
    # 2.3 – zmiana źródeł w trakcie nagrywania, „Wstrzymaj slajdy”
    "To nagranie jest bez dźwięku.": "This recording has no audio.",
    "To nagranie jest bez slajdów.": "This recording has no slides.",
    "Nie da się nagrywać tego źródła.": "This source can't be recorded.",
    "Nie udało się zrobić zrzutu z „{label}”. {err}": "Could not capture “{label}”. {err}",
    "zmiana źródła: {a} → {b}": "source changed: {a} → {b}",
    "slajdy: {a} → {b}": "slides: {a} → {b}",
    "Slajdy wstrzymane": "Slides paused",
    "Źródła i slajdy": "Sources and slides",
    "Wstrzymaj slajdy": "Pause slides",
    "Wznów slajdy": "Resume slides",
    "Nagrywasz dźwięk z: {name}. Kliknij, żeby przełączyć na inne źródło (np. z Teams na mikrofon) – nagranie się "
    "nie przerwie.":
        "Recording audio from: {name}. Click to switch to another source (e.g. from Teams to the microphone) – "
        "the recording won't stop.",
    "Slajdy z: {name}. Kliknij, żeby wybrać inny ekran albo okno – złapane slajdy zostają.":
        "Slides from: {name}. Click to pick another screen or window – captured slides stay.",
    "wznów: {keys}": "resume: {keys}",
    "Przełączam dźwięk na „{name}”… Nagrywanie trwa.": "Switching audio to “{name}”… Recording continues.",
    "Przełączam slajdy na „{name}”…": "Switching slides to “{name}”…",
    "Wznów zrzuty slajdów ({keys}). Bieżący ekran porówna się z ostatnim slajdem – nic się nie zdubluje.":
        "Resume slide capture ({keys}). The current screen is compared with the last slide – nothing gets duplicated.",
    "Wstrzymaj zrzuty slajdów ({keys}) – np. gdy prowadzący pokazuje coś, czego nie chcesz w notatkach, albo gdy "
    "przełączasz okna. Dźwięk i transkrypcja nagrywają się dalej.":
        "Pause slide capture ({keys}) – e.g. when the lecturer shows something you don't want in your notes, or "
        "while you switch windows. Audio and transcription keep recording.",
    "Przełączam dźwięk…": "Switching audio…",
    "Dźwięk: {name}": "Audio: {name}",
    "Przełączam slajdy…": "Switching slides…",
    "Slajdy: {name}": "Slides: {name}",
    "Dźwięk: {name}…": "Audio: {name}…",
    "Slajdy: {name}…": "Slides: {name}…",
    "Slajdy wstrzymane – dźwięk i transkrypcja nagrywają się dalej. Wznów przyciskiem „Wznów slajdy” ({keys}).":
        "Slides paused – audio and transcription keep recording. Resume with “Resume slides” ({keys}).",
    "Slajdy wznowione – jeśli na ekranie jest ten sam slajd co przed przerwą, nie zapisze się drugi raz.":
        "Slides resumed – if the screen shows the same slide as before the pause, it won't be saved twice.",
    "Dźwięk nagrywa się teraz z „{name}”.": "Audio is now recorded from “{name}”.",
    "Nie udało się przełączyć dźwięku – nagrywanie trwa dalej z „{name}”.":
        "Could not switch audio – recording continues from “{name}”.",
    "Zmiana źródła dźwięku": "Change audio source",
    "Nie udało się otworzyć „{name}”:\n{e}\n\nNagrywanie trwa dalej z „{prev}”.":
        "Could not open “{name}”:\n{e}\n\nRecording continues from “{prev}”.",
    "Zmiana ekranu ze slajdami": "Change slide screen",
    "Nie udało się przełączyć na „{name}”:\n{e}\n\nSlajdy dalej wykrywają się z poprzedniego źródła.":
        "Could not switch to “{name}”:\n{e}\n\nSlides are still detected from the previous source.",
    "Slajdy wykrywają się teraz z „{name}”. Wcześniejsze slajdy zostały.":
        "Slides are now detected from “{name}”. Earlier slides were kept.",
    "Zrzuty są wstrzymane – wznów je, gdy będziesz gotowy.": "Capture is paused – resume it when you're ready.",
    "Zmień źródło dźwięku": "Change audio source",
    "Skąd nagrywać dźwięk?": "Where should audio come from?",
    "Nagrywanie trwa dalej – nowe źródło włączy się, zanim wyłączy się obecne, więc nic nie przepadnie. W "
    "transkrypcji pojawi się notka o zmianie.":
        "Recording continues – the new source starts before the current one stops, so nothing is lost. A note about "
        "the change will appear in the transcript.",
    "Przełącz": "Switch",
    "Zmień ekran ze slajdami": "Change slide screen",
    "Skąd brać slajdy?": "Where should slides come from?",
    "Złapane slajdy, ich numeracja i czas zostają – kolejne slajdy będą wykrywane w nowym źródle.":
        "Captured slides, their numbering and timing stay – new slides will be detected in the new source.",
    "Odśwież listę okien": "Refresh the window list",
    "To źródło już jest nagrywane.": "This source is already being recorded.",
    "Wczytuję podgląd…": "Loading preview…",
    "Nie ma żadnego ekranu ani okna.": "No screens or windows found.",
    "Slajdy już są nagrywane z tego źródła – obszar zmienisz przyciskiem „Zmień obszar slajdu”.":
        "Slides are already recorded from this source – change the area with “Change slide area”.",
    "Slajdy już są nagrywane z tego źródła.": "Slides are already recorded from this source.",
    # ------------------------------------------------------------------ zaplanowane nagrywanie (2.3)
    "Teraz": "Now",
    "O godzinie": "At a time",
    "Rozpocznij:": "Start:",
    "Zaplanuj nagrywanie": "Schedule recording",
    "Godzina startu nagrywania": "Recording start time",
    "dziś, za {left}": "today, in {left}",
    "o {time}": "at {time}",
    "jutro o {time}": "tomorrow at {time}",
    "{day} o {time}": "{day} at {time}",
    "jutro {time}": "tomorrow {time}",
    "{n} s": "{n} s",
    "{n} min": "{n} min",
    "{h} godz. {m} min": "{h} h {m} min",
    "{h} godz.": "{h} h",
    "Nagrywanie rozpocznie się za {left}": "Recording starts in {left}",
    "ZAPLANOWANE NAGRYWANIE": "SCHEDULED RECORDING",
    "Zaplanowane nagrywanie": "Scheduled recording",
    "Czas do startu nagrywania": "Time until recording starts",
    "Zacznij teraz": "Start now",
    "Zmień godzinę": "Change time",
    "Nagrywanie rozpocznie się o godzinie:": "Recording will start at:",
    "Anuluj zaplanowane nagrywanie – nic nie zostanie nagrane": "Cancel the scheduled recording – nothing will be recorded",
    "Anuluj nagrywanie": "Cancel recording",
    "Czekaj mimo to": "Wait anyway",
    "Do startu jest jeszcze czas – napraw to teraz, żeby nagrywanie ruszyło bez kłopotów. Zaplanowany start i tak "
    "nastąpi o czasie.":
        "There is still time before the start – fix this now so recording starts without trouble. The scheduled "
        "start will happen on time either way.",
    "dźwięk": "audio",
    "slajdy: {name}": "slides: {name}",
    "Wszystko gotowe – nagrywanie ruszy samo.": "All set – recording will start on its own.",
    "Komputer nie zaśnie do startu – zostaw aplikację otwartą. Ekran może się wygasić.":
        "The computer won't go to sleep before the start – keep the app open. The screen may turn off.",
    "wybrana aplikacja": "the selected app",
    "Czekam na „{name}” – uruchom ją przed startem, nagrywanie zacznie się samo.":
        "Waiting for “{name}” – open it before the start and recording will begin on its own.",
    "Źródło dźwięku „{name}” jest teraz niedostępne – podłącz je przed startem.":
        "Audio source “{name}” isn't available right now – connect it before the start.",
    "Okno „{name}” jest teraz niedostępne – otwórz je przed startem.":
        "Window “{name}” isn't available right now – open it before the start.",
    "Ekran „{name}” jest teraz niedostępny – podłącz go przed startem.":
        "Screen “{name}” isn't available right now – connect it before the start.",
    "Czekam na źródło…": "Waiting for the source…",
    "Nagrywanie się nie rozpoczęło": "Recording hasn't started",
    "Zaplanowany start ({time}) minął {n} min temu": "The scheduled start ({time}) was {n} min ago",
    "Komputer był chyba uśpiony. Zacząć nagrywanie teraz?": "The computer was probably asleep. Start recording now?",
    "Start minął {n} min temu – zacząć teraz?": "The start was {n} min ago – start now?",
    "Pora nagrywania, ale „{name}” nadal nie działa": "It's time to record, but “{name}” still isn't running",
    "Pora nagrywania, ale „{name}” jest niedostępne": "It's time to record, but “{name}” isn't available",
    "Bez źródła nagrywanie się nie zacznie. Uruchom aplikację – nagrywanie ruszy samo, gdy się pojawi – albo wybierz "
    "inne źródło.":
        "Recording won't start without a source. Open the app – recording will start on its own once it appears – or "
        "choose another source.",
    "Czekaj dalej": "Keep waiting",
    "Wybierz inne źródło i zaplanuj nagrywanie jeszcze raz.": "Choose another source and schedule the recording again.",
    "Zaplanowane nagrywanie anulowane.": "Scheduled recording cancelled.",
    "Nagrywanie rozpoczęte": "Recording started",
    "{title} · start spóźniony o {n} min": "{title} · started {n} min late",
    "start spóźniony o {n} min": "started {n} min late",
    "zaplanowane {time}": "scheduled {time}",
    "Zaplanowane nagrywanie: {time} – kliknij, żeby zobaczyć": "Scheduled recording: {time} – click to view",
    "Masz zaplanowane nagrywanie {when}. Anuluj je albo poczekaj na start.":
        "You have a recording scheduled {when}. Cancel it or wait for it to start.",
    "Masz zaplanowane nagrywanie – zaktualizuj po nim albo je anuluj.":
        "You have a scheduled recording – update after it, or cancel it.",
    "Masz zaplanowane nagrywanie {when}. Zamknąć i anulować?": "You have a recording scheduled {when}. Close and cancel it?",
    # ------------------------------------------------------------------ Egzamin › Rozwiąż test (2.3)
    "Sprawdź się": "Test yourself",
    "Rozwiąż test": "Solve a test",
    "Wklej gotowy test albo wczytaj go z pliku. Aplikacja odpowie na pytania wyłącznie na podstawie Twoich notatek – gdy odpowiedzi w nich nie ma, napisze „nie wiem”.":
        "Paste a ready-made test or load it from a file. The app answers the questions using only your notes – when the answer isn't in them, it says “don't know”.",
    "Wklej pytania…\n\n1. Które organellum odpowiada za oddychanie komórkowe?\na) rybosom\nb) mitochondrium\nc) lizosom\nd) jądro":
        "Paste the questions…\n\n1. Which organelle is responsible for cellular respiration?\na) ribosome\nb) mitochondrion\nc) lysosome\nd) nucleus",
    "Wczytaj z pliku": "Load from file",
    "Rozpoznaję numerację „1.”, „1)”, „Pytanie 1”, „Zad. 1” i odpowiedzi „a)”, „A.”, „(a)” – także wklejki z Moodle i MS Forms. Pliki: .txt, .docx, .pdf z tekstem.":
        "Recognises numbering like “1.”, “1)”, “Question 1” and answers like “a)”, “A.”, “(a)” – also text pasted from Moodle and MS Forms. Files: .txt, .docx, .pdf with a text layer.",
    "Zakres i ustawienia": "Scope and settings",
    "Szybciej – mniejszy model AI. Dokładniej – staranniej, ale dłużej. Najwyżej 25 min.":
        "Faster – a smaller AI model. More accurate – more careful, but slower. 25 min at most.",
    "Gdy brak w notatkach – zgadnij z wiedzy ogólnej": "If it's not in the notes – guess from general knowledge",
    "Zgadnięte odpowiedzi są oznaczone znakiem zapytania, np. „4 = a?”.": "Guessed answers are marked with a question mark, e.g. “4 = a?”.",
    "Rozpoznaj pytania": "Recognise questions",
    "Rozwiązane testy": "Solved tests",
    " · z notatek: {n}": " · from notes: {n}",
    " · niedokończony": " · unfinished",
    "Wczytaj test": "Load test",
    "Test (*.txt *.docx *.pdf *.md);;Wszystkie pliki (*)": "Test (*.txt *.docx *.pdf *.md);;All files (*)",
    "Wklej pytania albo wczytaj test z pliku.": "Paste the questions or load a test from a file.",
    "Rozpoznawanie pytań": "Recognising questions",
    "Tekst jest nieregularny – pytania rozpoznaje AI…": "The text is irregular – AI is recognising the questions…",
    "Sprawdź pytania": "Check the questions",
    "Rozpoznaj przez AI": "Recognise with AI",
    "Gdy pytania są źle podzielone – AI podzieli tekst jeszcze raz.": "If the questions are split wrongly – AI will split the text again.",
    "Nie rozpoznano żadnego pytania.": "No questions recognised.",
    "Pytania podzieliło AI – sprawdź, czy niczego nie pominęło.": "The questions were split by AI – check that nothing is missing.",
    "Część odpowiedzi nie miała liter – nadałem im kolejno a, b, c…": "Some answers had no letters – they were labelled a, b, c… in order.",
    "Niektóre numery pytań się powtarzają – sprawdź, czy pytanie nie jest rozdzielone.":
        "Some question numbers repeat – check that no question was split in two.",
    "Popraw": "Edit",
    "Scal z następnym": "Merge with next",
    "Test – {scope}": "Test – {scope}",
    "Rozwiązywanie testu": "Solving the test",
    "Przygotowuję model AI…": "Preparing the AI model…",
    "AI nie podzieliło tekstu lepiej ({msg}) – pokazuję wynik zwykłego rozpoznawania.":
        "AI didn't split the text any better ({msg}) – showing the regular recognition.",
    "Nowy test": "New test",
    "Dokończ pozostałe": "Finish the rest",
    "Odpowiedzi": "Answers",
    "Eksportuj .txt": "Export .txt",
    "Popraw pytania": "Edit questions",
    "Wróć do listy pytań i rozwiąż test jeszcze raz.": "Go back to the question list and solve the test again.",
    "Z notatek": "From notes",
    "Zgadnięte": "Guessed",
    "Nie wiem": "Don't know",
    "Z notatek: {a} · zgadnięte: {g} · nie wiem: {u}": "From notes: {a} · guessed: {g} · don't know: {u}",
    " · bez odpowiedzi: {n}": " · unanswered: {n}",
    "Notatki: {scope}": "Notes: {scope}",
    "czas: {m} min": "time: {m} min",
    "Nie zdążyłem odpowiedzieć na {n} z {n2} pytań w wyznaczonym czasie.": "{n} of {n2} questions weren't answered in the time limit.",
    "Rozwiązywanie przerwane – zostało {n} z {n2} pytań.": "Solving stopped – {n} of {n2} questions left.",
    "z notatek · pewność: {c}": "from notes · confidence: {c}",
    "zgadnięte z wiedzy ogólnej – brak w notatkach": "guessed from general knowledge – not in the notes",
    "czeka…": "waiting…",
    "bez odpowiedzi – zabrakło czasu": "unanswered – ran out of time",
    "brak w notatkach": "not in the notes",
    "Brak pytań w tym widoku.": "No questions in this view.",
    "Skopiowano": "Copied",
    "odpowiedzi": "answers",
    "Eksportuj odpowiedzi": "Export answers",
    "Popraw pytanie": "Edit question",
    "Numer, treść i odpowiedzi – każda odpowiedź w osobnej linii (a), b), c)…).":
        "Number, question and answers – each answer on its own line (a), b), c)…).",
    "Wielokrotny wybór": "Multiple choice",
    "Rodzaj pytania": "Question type",
    "Wpisz treść pytania.": "Enter the question.",
    "Pytanie zamknięte potrzebuje co najmniej dwóch odpowiedzi.": "A closed question needs at least two answers.",
    "{n} abcd": "{n} abcd",
    "{n} prawda/fałsz": "{n} true/false",
    "AI rozpoznaje pytania… część {k} z {n}": "AI is recognising questions… part {k} of {n}",
    "Rozwiązuję test… {n}/{n2} · szacuję czas…": "Solving the test… {n}/{n2} · estimating time…",
    "Rozwiązuję test… {n}/{n2} · zostało mniej niż minuta": "Solving the test… {n}/{n2} · less than a minute left",
    "Rozwiązuję test… {n}/{n2} · zostało około {m} min": "Solving the test… {n}/{n2} · about {m} min left",
    "Szukam w notatkach fragmentów do pytań…": "Looking for matching passages in the notes…",
    "W notatkach z tego zakresu nie ma nic na ten temat.": "The notes in this scope don't cover this.",
    "Model nie podał odpowiedzi na to pytanie.": "The model gave no answer to this question.",
    "Odpowiedź nie ma potwierdzenia w notatkach.": "The answer isn't confirmed by the notes.",
    "Fragmenty notatek nie rozstrzygają tego pytania.": "The notes don't settle this question.",
    "nie wiem": "don't know",
    "prawda": "true",
    "fałsz": "false",
    "wysoka": "high",
    "średnia": "medium",
    "niska": "low",
    "Odpowiedzi z notatek: {a} · zgadnięte: {g} · nie wiem: {u}": "Answers from notes: {a} · guessed: {g} · don't know: {u}",
    "   Odpowiedź: {a}": "   Answer: {a}",
    " (pewność: {c})": " (confidence: {c})",
    "   Nie zdążyłem odpowiedzieć (koniec czasu).": "   Not answered (out of time).",
    "Nie umiem odczytać plików {ext}. Wybierz .txt, .docx albo .pdf.": "Can't read {ext} files. Choose .txt, .docx or .pdf.",
    "Nie udało się odczytać pliku Word: {e}": "Couldn't read the Word file: {e}",
    "Odczyt PDF nie jest jeszcze dostępny. Otwórz PDF, zaznacz cały tekst (Ctrl+A), skopiuj i wklej go w pole „Wklej pytania”.":
        "Reading PDF isn't available yet. Open the PDF, select all text (Ctrl+A), copy it and paste it into the questions box.",
    "Nie udało się odczytać pliku PDF: {e}": "Couldn't read the PDF file: {e}",
    "Ten PDF nie ma warstwy tekstu (to skan). Wklej pytania jako tekst.": "This PDF has no text layer (it's a scan). Paste the questions as text.",

    # ------------------------------------------------------------------ AI: wbudowane / chmura / Ollama (2.4)
    "AI: Ollama": "AI: Ollama",
    "AI: na tym komputerze": "AI: on this computer",
    "AI: chmura ({name})": "AI: cloud ({name})",
    "własny adres": "custom address",
    "AI w chmurze nie jest jeszcze dostępne w tej wersji.": "Cloud AI is not available in this version yet.",
    "Notatki na żywo wyłączone: {why} Notatki powstaną po zakończeniu.":
        "Live notes are off: {why} Notes will be made after recording.",

    # ------------------------------------------------------------------ AI w chmurze: logowanie, klucze, błędy (2.4)
    "AI w chmurze: {total} tokenów (wysłane {inp}, odpowiedzi {out})":
        "Cloud AI: {total} tokens ({inp} sent, {out} in replies)",
    "poniżej 0,01 $": "under $0.01",
    "ok. {x}": "about {x}",
    "w ramach planu ChatGPT": "covered by your ChatGPT plan",
    "Działa: {name}, model {model}.": "It works: {name}, model {model}.",
    "Nieznany dostawca AI w ustawieniach. Wybierz go ponownie.": "Unknown AI provider in the settings. Choose it again.",
    "Logujesz się swoim kontem ChatGPT, a aplikacja korzysta z Twojego planu.":
        "Sign in with your ChatGPT account and the app uses your plan.",
    "Wymaga planu ChatGPT Plus albo Pro. Bez dodatkowych opłat, w ramach limitów planu.":
        "Requires ChatGPT Plus or Pro. No extra charge, within your plan’s limits.",
    "Zaloguj przez OpenRouter": "Sign in with OpenRouter",
    "Jedno konto i wiele modeli: GPT, Claude, Gemini i inne.": "One account, many models: GPT, Claude, Gemini and more.",
    "Płatne za użycie – doładowujesz konto dowolną kwotą.": "Pay as you go – top up your account with any amount.",
    "Klucz z Google AI Studio, gotowy w minutę.": "A key from Google AI Studio, ready in a minute.",
    "Klucz API OpenAI (osobny od planu ChatGPT).": "An OpenAI API key (separate from a ChatGPT plan).",
    "Klucz API Anthropic (osobny od planu Claude).": "An Anthropic API key (separate from a Claude plan).",
    "Płatne za użycie.": "Pay as you go.",
    "Własny adres": "Custom address",
    "Dowolny serwer zgodny z API OpenAI, na przykład w sieci uczelni. Klucz jest opcjonalny.":
        "Any server compatible with the OpenAI API, for example on your university network. The key is optional.",
    "Zależy od serwera.": "Depends on the server.",
    "Zapytania na koszt planu ChatGPT": "Using ChatGPT plan",
    "Zalogowano, ale bez zgody na użycie planu ChatGPT": "Signed in, but use of your ChatGPT plan isn’t allowed",
    "Pozostało {x}": "{x} left",
    "Zużyto {x} (klucz bez limitu)": "{x} used (key has no limit)",
    "Klucz API zapisany": "API key saved",
    "To nie wygląda na klucz API. Skopiuj go jeszcze raz ze strony dostawcy.":
        "That doesn’t look like an API key. Copy it again from the provider’s website.",
    "ChatGPT nie dokończył logowania ({code}). Spróbuj ponownie.": "ChatGPT didn’t finish signing in ({code}). Try again.",
    "ChatGPT nie dokończył rejestracji aplikacji. Spróbuj zalogować się ponownie.":
        "ChatGPT didn’t finish registering the app. Try signing in again.",
    "Nie udało się potwierdzić konta ChatGPT. Sprawdź, czy data i godzina w komputerze są poprawne, i zaloguj się "
    "ponownie.": "Couldn’t verify your ChatGPT account. Check your computer’s date and time, then sign in again.",
    "Nie udało się sprawdzić strony logowania ChatGPT. Spróbuj ponownie później.":
        "Couldn’t verify the ChatGPT sign-in page. Try again later.",
    "Serwer logowania ChatGPT jest teraz niedostępny. Spróbuj ponownie za kilka minut.":
        "The ChatGPT sign-in server is unavailable right now. Try again in a few minutes.",
    "Sesja ChatGPT wygasła. Zaloguj się ponownie w Ustawieniach.":
        "Your ChatGPT session has expired. Sign in again in Settings.",
    "Zalogowano w ChatGPT, ale bez zgody na użycie planu. Zaloguj się jeszcze raz i zaznacz zgodę albo wybierz innego "
    "dostawcę AI.": "You’re signed in to ChatGPT, but use of your plan isn’t allowed. Sign in again and allow it, or "
                    "choose another AI provider.",
    "To inne konto ChatGPT niż poprzednio. Zaloguj się na poprzednie albo wybierz „Użyj innego konta”.":
        "This is a different ChatGPT account than before. Sign in to the previous one or choose “Use another account”.",
    "Zaloguj się na konto ChatGPT w Ustawieniach.": "Sign in to your ChatGPT account in Settings.",
    "Zaloguj się na konto OpenRouter w Ustawieniach.": "Sign in to your OpenRouter account in Settings.",
    "OpenRouter nie dokończył logowania (kod {code}). Spróbuj ponownie.":
        "OpenRouter didn’t finish signing in (code {code}). Try again.",
    "Logowanie przerwane – konto nie zostało połączone.": "Sign-in cancelled – the account wasn’t connected.",
    "Limit planu ChatGPT dla tej aplikacji został wykorzystany. Sprawdź go w ustawieniach ChatGPT (Usage), odczekaj albo "
    "wybierz innego dostawcę AI.": "The ChatGPT plan limit for this app has been reached. Check it in ChatGPT settings "
                                   "(Usage), wait, or choose another AI provider.",
    "To konto ChatGPT nie może używać planu w innych aplikacjach (potrzebny jest plan Plus albo Pro). Wybierz innego "
    "dostawcę AI.": "This ChatGPT account can’t use its plan in other apps (Plus or Pro is required). Choose another AI "
                    "provider.",
    "ChatGPT nie przyjął logowania. Wyloguj się w Ustawieniach i zaloguj ponownie.":
        "ChatGPT didn’t accept the sign-in. Sign out in Settings and sign in again.",
    "Połączenie z AI w chmurze zostało przerwane. Spróbuj ponownie.": "The connection to cloud AI was lost. Try again.",
    "Nie udało się bezpiecznie połączyć z dostawcą AI. Sprawdź datę w komputerze, program antywirusowy i sieć.":
        "Couldn’t connect securely to the AI provider. Check your computer’s date, antivirus software and network.",
    "Brak klucza API {name}. Dodaj go w Ustawieniach.": "The {name} API key is missing. Add it in Settings.",
    "{name} zwróciło błąd {code}: {detail}": "{name} returned error {code}: {detail}",
    "bez opisu": "no description",
    "Adres serwera AI jest nieprawidłowy. Popraw go w Ustawieniach.": "The AI server address is invalid. Fix it in Settings.",
    "Klucz API albo adres zawiera niedozwolone znaki. Wklej go jeszcze raz.":
        "The API key or address contains characters that aren’t allowed. Paste it again.",
    "Najpierw zaakceptuj wysyłanie danych do chmury w Ustawieniach.": "First agree to sending data to the cloud in Settings.",
    "Wybierz model AI w Ustawieniach.": "Choose an AI model in Settings.",
    "{name} nie przyjmuje klucza API – jest błędny albo został wycofany. Wklej nowy klucz w Ustawieniach.":
        "{name} doesn’t accept the API key – it’s wrong or has been revoked. Paste a new key in Settings.",
    "Na koncie {name} skończyły się środki albo limit wydatków. Doładuj konto lub zmień limit i spróbuj ponownie.":
        "Your {name} account has run out of credit or reached its spending limit. Top it up or change the limit, then "
        "try again.",
    "{name} chwilowo nie przyjmuje więcej zapytań (limit). Odczekaj kilka minut i spróbuj ponownie.":
        "{name} isn’t accepting more requests right now (rate limit). Wait a few minutes and try again.",
    "{name} jest teraz przeciążone albo ma awarię. Spróbuj ponownie za kilka minut.":
        "{name} is overloaded or down right now. Try again in a few minutes.",
    "Tekst jest za długi dla tego modelu. Wybierz inny model albo podziel materiał.":
        "The text is too long for this model. Choose another model or split the material.",
    "Model {model} nie jest dostępny na tym koncie {name}. Wybierz inny w Ustawieniach.":
        "Model {model} isn’t available on this {name} account. Choose another one in Settings.",
    "Model odmówił odpowiedzi – zadziałał filtr treści dostawcy. Spróbuj z innym fragmentem albo innym modelem.":
        "The model refused to answer – the provider’s content filter was triggered. Try another passage or another model.",
    "Ten model nie przyjmuje obrazów. Wybierz inny model albo wyłącz wysyłanie slajdów.":
        "This model doesn’t accept images. Choose another model or turn off sending slides.",
    "{name} nie działa w tym kraju albo regionie.": "{name} isn’t available in this country or region.",
    "Model zużył cały limit odpowiedzi na „myślenie”. Spróbuj ponownie albo wybierz inny model.":
        "The model used its whole reply limit on “thinking”. Try again or choose another model.",
    "własny serwer AI": "custom AI server",
    "Wpisz adres serwera AI w Ustawieniach.": "Enter the AI server address in Settings.",
    "Adres serwera AI musi zaczynać się od https:// albo http://.": "The AI server address must start with https:// or http://.",
    "To nie jest odpowiedź na to logowanie": "This isn’t a response to this sign-in",
    "Wróć do karty, w której zaczęło się logowanie, albo zacznij od nowa w aplikacji.":
        "Go back to the tab where the sign-in started, or start again in the app.",
    "Logowanie przerwane": "Sign-in cancelled",
    "Możesz wrócić do aplikacji i spróbować ponownie.": "You can return to the app and try again.",
    "Gotowe – możesz wrócić do aplikacji": "Done – you can return to the app",
    "Aplikacja kończy logowanie. Tę kartę można zamknąć.": "The app is finishing the sign-in. You can close this tab.",
    "Logowanie już trwa – dokończ je w przeglądarce albo anuluj.":
        "A sign-in is already in progress – finish it in the browser or cancel it.",
    "Nie udało się przygotować logowania – port jest zajęty. Zamknij inne programy i spróbuj ponownie.":
        "Couldn’t start the sign-in – the port is in use. Close other programs and try again.",
    "Minął czas na zalogowanie. Spróbuj ponownie.": "Sign-in timed out. Try again.",
    "Nie udało się użyć magazynu haseł systemu. Odblokuj go i spróbuj ponownie.":
        "Couldn’t use the system password store. Unlock it and try again.",

    # --- AI wbudowane (ai/builtin.py, engine.py, download.py)
    "Silnik AI": "AI engine",
    "Model {name}": "Model {name}",
    "{what}: {done} z {total}": "{what}: {done} of {total}",
    "nieznany": "unknown",
    "Silnik AI zgłosił błąd: {x}": "The AI engine reported an error: {x}",
    "Nieznany model AI: {name}. Wybierz inny w Ustawieniach.": "Unknown AI model: {name}. Choose another one in Settings.",
    "Nie udało się usunąć pliku {name}.": "Couldn’t delete the file {name}.",
    "Tekst jest za długi dla tego modelu AI.": "The text is too long for this AI model.",
    "AI zostało zatrzymane.": "AI was stopped.",
    "Silnik AI przerwał pracę. Spróbuj ponownie.": "The AI engine stopped unexpectedly. Try again.",
    "Za mało miejsca na dysku: potrzeba {need}, wolne jest {free}.":
        "Not enough disk space: {need} needed, {free} free.",
    "Zabrakło miejsca na dysku.": "The disk is full.",
    "Pobrany plik {name} jest uszkodzony. Spróbuj ponownie później.":
        "The downloaded file {name} is damaged. Try again later.",
    "Pobieranie przerwane – sprawdź internet i spróbuj ponownie. Zacznie się od miejsca, w którym stanęło.":
        "Download interrupted – check your internet connection and try again. It will resume where it stopped.",
    "Serwer odmówił pobrania pliku {name} (błąd {code}).":
        "The server refused to provide the file {name} (error {code}).",
    "Silnik AI nie uruchomił się. Spróbuj ponownie albo wybierz mniejszy model w Ustawieniach.":
        "The AI engine didn’t start. Try again or choose a smaller model in Settings.",
    "Pobrana paczka silnika AI jest nieprawidłowa.": "The downloaded AI engine package is invalid.",
    "Nie udało się rozpakować silnika AI.": "Couldn’t unpack the AI engine.",
    "Wylogowuję z AI w chmurze…": "Signing out of cloud AI…",
    "Nie udało się bezpiecznie pobrać pliku – serwer nie pozwolił go sprawdzić. Spróbuj ponownie później.":
        "Couldn’t download the file safely – the server didn’t let the app verify it. Try again later.",
    "Za mało pamięci, żeby uruchomić ten model AI. Zamknij inne programy albo wybierz mniejszy model w Ustawieniach.":
        "Not enough memory to run this AI model. Close other programs or choose a smaller model in Settings.",
    "Plik modelu AI jest uszkodzony. Usuń go w Ustawieniach i pobierz ponownie.":
        "The AI model file is damaged. Delete it in Settings and download it again.",
    "Silnik AI nie uruchamia się na tym komputerze. Pobierz go ponownie w Ustawieniach albo wybierz AI w chmurze.":
        "The AI engine doesn’t run on this computer. Download it again in Settings or choose cloud AI.",
    "Model AI nie wczytał się na czas. Spróbuj ponownie albo wybierz mniejszy model.":
        "The AI model didn’t load in time. Try again or choose a smaller model.",
    # ------------------------------------------------------------------ AI: praca w chmurze (notatki, egzamin, testy)
    "Szacowane zużycie AI w chmurze: ok. {n} tys. tokenów.": "Estimated cloud AI usage: about {n}k tokens.",
    "brak internetu": "no internet",
    "limit planu": "plan limit",
    "limit zapytań": "request limit",
    "brak środków": "no credit left",
    "brak logowania": "not signed in",
    "brak dostępu w planie": "not included in plan",
    "brak zgody": "no consent",
    "awaria dostawcy": "provider outage",
    "Notatki na żywo: wznowione.": "Live notes: resumed.",
    "Fiszki: {i}/{n}": "Flashcards: {i}/{n}",
    "Notatki: {i} z {n} fragmentów": "Notes: {i} of {n} parts",
    "Zaznaczone fragmenty i informacje o egzaminie…": "Marked parts and exam information…",
    "Pytanie zostało w polu – kliknij „Zapytaj”, żeby spróbować ponownie.":
        "Your question is still in the box – click “Ask” to try again.",
    "Otwórz ustawienia konta": "Open account settings",
    "Udało się ułożyć {n} z {n2} pytań. {why}": "{n} of {n2} questions were created. {why}",
    "Czeka na AI": "Waiting for AI",
    "Gotowe części notatek nie przepadły – AI dokończy tylko resztę.":
        "The finished parts are saved – AI will only do the rest.",
    "Transkrypcja jest gotowa, a notatki czekają na AI. {why}":
        "The transcript is ready and the notes are waiting for AI. {why}",
    "AI w chmurze przygotuje podsumowanie i notatki według slajdów (fiszki – na życzenie). Dostawca AI "
    "dostanie tekst wykładu, a jeśli na to pozwalasz, także obrazy slajdów. Nagranie nie opuszcza komputera.":
        "Cloud AI will prepare a summary and notes organised by slides (flashcards on request). The AI provider "
        "receives the lecture text and, if you allow it, the slide images. The recording never leaves your "
        "computer.",
    # ------------------------------------------------------------------ 2.4: wybór AI, instalator, chmura (ekrany)
    "Brakuje modelu AI. Pobierz go w Ustawieniach → AI.": "An AI model is missing. Download it in Settings → AI.",
    "Model {name} nie jest pobrany. Pobierz go w Ustawieniach → AI.":
        "Model {name} isn't downloaded. Download it in Settings → AI.",
    "Silnik AI nie jest pobrany. Pobierz go w Ustawieniach → AI.":
        "The AI engine isn't downloaded. Download it in Settings → AI.",
    "AI na tym komputerze nie jest jeszcze pobrane. Pobierz je w Ustawieniach → AI.":
        "AI on this computer isn't downloaded yet. Download it in Settings → AI.",
    "Otwórz ustawienia AI": "Open AI settings",
    "AI w chmurze nie działa": "Cloud AI isn't working",
    "AI na tym komputerze nie jest jeszcze pobrane": "AI on this computer isn't downloaded yet",
    "Bez niego nie powstaną notatki ani odpowiedzi na pytania. Do pobrania ok. {gb} GB.":
        "Without it there will be no notes or answers. Download size: about {gb} GB.",
    "Przełącz na chmurę": "Switch to cloud",
    "Silnik AI się nie uruchomił": "The AI engine didn't start",
    "AI w chmurze czeka na Twoją zgodę": "Cloud AI is waiting for your consent",
    "Nic nie zostanie wysłane, dopóki nie dokończysz ustawień.": "Nothing is sent until you finish the setup.",
    "Limit planu ChatGPT został wykorzystany": "ChatGPT usage limit reached",
    "Zmień AI": "Change AI",
    "Skończyły się środki na koncie {name}": "Your {name} account is out of credit",
    "{name} chwilowo nie odpowiada": "{name} isn't responding right now",
    "ChatGPT nie pozwala jeszcze użyć Twojego planu": "ChatGPT doesn't allow using your plan yet",
    "AI w chmurze nie jest połączone z kontem": "Cloud AI isn't connected to an account",
    "Sprawdź ustawienia AI.": "Check the AI settings.",
    "Model {name} nie jest dostępny": "Model {name} isn't available",
    "Dostawca nie udostępnia tego modelu na Twoim koncie.": "The provider doesn't offer this model on your account.",
    "Kliknij „Pobierz” – pobieranie idzie w tle, także w trakcie nagrywania.":
        "Click “Download” – it runs in the background, also while recording.",
    "Zamknij inne duże programy i kliknij „Spróbuj ponownie”.": "Close other large programs and click “Try again”.",
    "Jeśli to nie pomoże, przełącz się na AI w chmurze.": "If that doesn't help, switch to cloud AI.",
    "Otwórz ustawienia AI, zaloguj się i przeczytaj, co jest wysyłane.":
        "Open the AI settings, sign in and read what is sent.",
    "Sprawdź w ustawieniach ChatGPT, kiedy limit się odnowi (Manage usage).":
        "Check in ChatGPT settings when the limit resets (Manage usage).",
    "Doładuj konto albo zmień limit na stronie dostawcy.": "Top up or change the limit on the provider's website.",
    "Otwórz stronę konta": "Open account page",
    "Otwórz ustawienia AI i kliknij „Pozwól na użycie planu”.": "Open the AI settings and click “Allow plan use”.",
    "Otwórz ustawienia AI i zaloguj się albo wklej klucz.": "Open the AI settings and sign in or paste a key.",
    "Otwórz ustawienia AI i wybierz model „Zalecany” albo inny z listy.":
        "Open the AI settings and choose the “Recommended” model or another one.",
    "Przygotowuję pobieranie…": "Preparing the download…",
    "Nie udało się przygotować logowania. Sprawdź internet albo zaloguj się później.":
        "Couldn't prepare sign-in. Check your internet or sign in later.",
    "AI na tym komputerze": "AI on this computer",
    "Pobieranie odłożone na później.": "Download postponed.",
    "Silnik i modele AI się nie pobiorą: oszczędzasz ok. {gb} na dysku i ok. {min} min pobierania (łącze 50 Mb/s).":
        "The AI engine and models won't be downloaded: you save about {gb} of disk space and about {min} min of "
        "downloading (at 50 Mbps).",
    "Aplikacja jest gotowa, brakuje tylko modeli AI.": "The app is ready, only the AI models are missing.",
    "Wstecz": "Back",
    "Jak ma działać AI?": "How should AI work?",
    "AI pisze notatki, fiszki i odpowiada na pytania. Wybór zmienisz później w Ustawieniach.":
        "AI writes notes and flashcards and answers questions. You can change this later in Settings.",
    "Przygotowuję logowanie…": "Preparing sign-in…",
    "Zaloguję się później": "I'll sign in later",
    "Dokończ później": "Finish later",
    "Otwórz aplikację już teraz. Modele AI pobierzesz jednym kliknięciem w aplikacji.":
        "Open the app now. You can download the AI models in the app with one click.",
    "Otwórz aplikację": "Open the app",
    "Pobieranie może potrwać od kilkunastu minut do godziny. Możesz w tym czasie korzystać z komputera.":
        "Downloading can take from about 15 minutes to an hour. You can use the computer in the meantime.",
    "Pobiera się ok. {fmt_gb} (biblioteki i model mowy) – zwykle kilka–kilkanaście minut. Możesz w tym czasie korzystać "
    "z komputera.":
        "Downloading about {fmt_gb} (libraries and the speech model) – usually 5–15 minutes. You can use the computer in "
        "the meantime.",
    "Możesz już nagrywać. Modele AI pobierzesz jednym kliknięciem na ekranie „Nowa notatka” albo w Ustawieniach → AI.":
        "You can already record. Download the AI models with one click on the “New note” screen or in Settings → AI.",
    "Na tym komputerze notatki z wykładu mogą powstawać nawet godzinę albo dłużej.":
        "On this computer, notes from one lecture may take an hour or more.",
    "Ten profil może być za ciężki dla tego komputera – tekst może nie nadążać za wykładem.":
        "This profile may be too heavy for this computer – the text may not keep up with the lecture.",
    "Lżejszy niż polecany – szybciej, ale tekst może mieć trochę więcej pomyłek.":
        "Lighter than recommended – faster, but the text may have a few more mistakes.",
    "{chip}, {gb} pamięci": "{chip}, {gb} memory",
    "bez karty graficznej": "no graphics card",
    "Zatrzymuję…": "Stopping…",
    "Mam już Ollamę – użyj jej": "I already have Ollama – use it",
    "Modele na tym komputerze": "Models on this computer",
    "Usuń…": "Delete…",
    "Usuń pobrane modele": "Delete downloaded models",
    "Pobierz · {size}": "Download · {size}",
    "Uruchamiam silnik AI…": "Starting the AI engine…",
    "Wszystko (silnik i modele) · {size}": "Everything (engine and models) · {size}",
    "silnik AI i wszystkie pobrane modele": "the AI engine and all downloaded models",
    "Dostawca AI": "AI provider",
    "Zmień dostawcę": "Change provider",
    "Wysyłaj obrazy slajdów": "Send slide images",
    "Dzięki temu notatki opisują schematy, wykresy i wzory. Wyłączone – wysyłany jest tylko tekst.":
        "Lets the notes describe diagrams, charts and formulas. When off, only text is sent.",
    "Sprawdź połączenie": "Check connection",
    "Zaloguj się kontem ChatGPT. Strona logowania otworzy się w przeglądarce.":
        "Sign in with your ChatGPT account. The sign-in page opens in your browser.",
    "Strona logowania otworzy się w przeglądarce.": "The sign-in page opens in your browser.",
    "Strona logowania otworzy się w przeglądarce. Zobaczysz tam nazwę {name}.":
        "The sign-in page opens in your browser. It will show the name {name}.",
    "W przeglądarce aplikacja przedstawi się jako {name}.": "In the browser, the app will appear as {name}.",
    "Klucz na stronie OpenRouter będzie się nazywał {name}.": "On the OpenRouter page, the key will be named {name}.",
    "Otwórz ponownie": "Open again",
    "Skopiuj adres": "Copy address",
    "Wklej adres z przeglądarki": "Paste the address from the browser",
    "Wklej klucz API": "Paste the API key",
    "Pokaż": "Show",
    "Na tym komputerze": "On this computer",
    "Prywatnie, bez internetu i za darmo. Notatki i slajdy nie opuszczają komputera.":
        "Private, offline and free. Notes and slides never leave the computer.",
    "W chmurze": "In the cloud",
    "Szybko na każdym komputerze. Wymaga internetu i konta u dostawcy AI.":
        "Fast on any computer. Needs the internet and an account with an AI provider.",
    "Nagranie dźwięku zostaje na komputerze.": "The audio recording stays on your computer.",
    "Nie udało się pobrać AI. Sprawdź internet i spróbuj ponownie.":
        "Couldn't download the AI. Check your internet and try again.",
    "Pełna notatka, podsumowanie, fiszki, pytania i egzaminy.": "Full note, summary, flashcards, questions and exams.",
    "Lżejszy – pisze notatki podczas nagrywania.": "Lighter – writes notes while recording.",
    "Opisuje zdjęcia, schematy i wykresy.": "Describes photos, diagrams and charts.",
    "Zalecany: {name}": "Recommended: {name}",
    "Zwolnisz {size}. Notatki i nagrania zostają.": "Frees {size}. Notes and recordings stay.",
    "Nic nie jest pobrane.": "Nothing is downloaded.",
    "Usunąć: {name}? Zwolnisz {size}. W każdej chwili można pobrać je ponownie.":
        "Delete {name}? This frees {size}. You can download it again at any time.",
    "Model dokładny": "Accurate model",
    "Notatki, pytania, egzaminy i opisy slajdów.": "Notes, questions, exams and slide descriptions.",
    "Model szybki": "Fast model",
    "Notatki na żywo i szybkie egzaminy.": "Live notes and quick exams.",
    "AI w chmurze": "Cloud AI",
    "Nie udało się otworzyć przeglądarki. Skopiuj adres i otwórz go samodzielnie.":
        "Couldn't open the browser. Copy the address and open it yourself.",
    "Kończę logowanie…": "Finishing sign-in…",
    "To nie jest adres z tego logowania. Skopiuj cały adres z paska przeglądarki.":
        "That address isn't from this sign-in. Copy the whole address from the browser's address bar.",
    "Wysyła jedno krótkie zapytanie „OK”, bez Twoich danych.": "Sends one short “OK” request, without your data.",
    "Otwieram przeglądarkę… dokończ logowanie w przeglądarce.": "Opening the browser… finish signing in there.",
    "Po zalogowaniu strona się nie otwiera? Skopiuj jej adres z paska przeglądarki i wklej tutaj:":
        "Page won't load after signing in? Copy its address from the browser and paste it here:",
    "Skąd wziąć klucz?": "Where do I get a key?",
    "Opłaty za użycie nalicza dostawca, nie ta aplikacja. Klucz trafia tylko do magazynu haseł systemu.":
        "Usage is billed by the provider, not by this app. The key is stored only in the system password store.",
    "Twój komputer: {pc} – da radę.": "Your computer: {pc} – good enough.",
    "Twój komputer: {pc} – da radę, ale wolno.": "Your computer: {pc} – it will work, but slowly.",
    "Nie udało się zalogować. Spróbuj ponownie.": "Couldn't sign in. Try again.",
    "Adres musi zaczynać się od https:// albo http://.": "The address must start with https:// or http://.",
    "Wklej klucz API.": "Paste the API key.",
    "Zalecany": "Recommended",
    "Użyj innego konta": "Use another account",
    "Klucz: ••••": "Key: ••••",
    "Bez klucza": "No key",
    "Zapisany w magazynie haseł systemu.": "Saved in the system password store.",
    "Zmień": "Change",
    "Wyloguj": "Sign out",
    "Adres serwera": "Server address",
    "Klucz API (jeśli serwer go wymaga)": "API key (if the server needs one)",
    "Ukryj": "Hide",
    "Modele AI są pobrane.": "The AI models are downloaded.",
    "Część plików jest zajęta. Zamknij aplikację i spróbuj ponownie.":
        "Some files are in use. Close the app and try again.",
    "Wylogowano na tym komputerze. Żeby całkiem odłączyć aplikację, usuń ją też na stronie {name}.":
        "Signed out on this computer. To disconnect the app completely, also remove it on the {name} website.",
    "Chwileczkę…": "One moment…",
    "Zalogowano, ale nie pozwolono na użycie planu.": "Signed in, but plan use wasn't allowed.",
    "Używaj: {name}": "Use {name}",
    "pobrany": "downloaded",
    "Pozwól na użycie planu": "Allow plan use",
    "Zużycie i opłaty": "Usage and billing",
    "Pobieranie idzie w tle i można je przerwać.": "It downloads in the background and can be stopped.",
    "Gotowe – silnik i modele są pobrane.": "Ready – the engine and models are downloaded.",
    "Do pobrania: {items}.": "To download: {items}.",
    "serwer pod Twoim adresem": "the server at your address",
    "Tekst transkrypcji, notatki, Twoje pytania oraz obrazy slajdów (wysyłanie obrazów możesz wyłączyć).":
        "Transcript text, notes, your questions and slide images (you can turn images off).",
    "Tekst transkrypcji, notatki i Twoje pytania. Wysyłanie obrazów slajdów jest wyłączone.":
        "Transcript text, notes and your questions. Sending slide images is turned off.",
    "Polityka prywatności": "Privacy policy",
    "Rozumiem, włącz": "I understand, turn on",
    "Włączyć AI w chmurze?": "Turn on cloud AI?",
    "Notatki będzie pisać AI firmy zewnętrznej, a nie Twój komputer. Zanim włączysz, sprawdź, co to oznacza.":
        "Another company's AI will write your notes, not your computer. Check what this means before you turn it on.",
    "Co jest wysyłane": "What is sent",
    "Do kogo: {name}": "To whom: {name}",
    "Czego nie wysyłamy": "What is not sent",
    "Nagranie dźwięku zostaje na komputerze. Mowę zamienia na tekst Twój komputer.":
        "The audio recording stays on your computer. Your computer turns speech into text.",
    "Praca w tle": "Working in the background",
    "Notatki, fiszki i odpowiedzi na pytania korzystają teraz z Twojego planu ChatGPT i z jego limitów. Zużycie "
    "sprawdzisz w ustawieniach ChatGPT – link „Manage usage” jest też w Ustawieniach aplikacji.":
        "Notes, flashcards and answers now use your ChatGPT plan and its limits. You can check usage in ChatGPT settings "
        "– the “Manage usage” link is also in this app's Settings.",
    "OpenRouter (i firma, której model wybierzesz)": "OpenRouter (and the company whose model you choose)",
    "Obowiązuje regulamin i polityka prywatności tej firmy.": "This company's terms and privacy policy apply.",
    "Aplikacja wysyła dane także wtedy, gdy nic nie klikasz: notatki na żywo podczas nagrywania i automatyczne notatki "
    "po nagraniu.":
        "The app also sends data when you aren't clicking anything: live notes while recording and automatic notes after "
        "a recording.",
    "Zużywają one limit Twojego planu ChatGPT.": "They count towards your ChatGPT plan limit.",
    "Zobacz opcje": "See options",
    "Zostaję przy obecnym": "Keep current setup",
    "Trwa nagrywanie – zmień AI po jego zakończeniu. Nagranie jest bezpieczne.":
        "Recording in progress – change AI when it's finished. The recording is safe.",
    "Trwa: {name}. Zmień AI, gdy się skończy.": "In progress: {name}. Change AI when it's done.",
    "Nowość: AI wbudowane w aplikację albo w chmurze": "New: AI built into the app or in the cloud",
    "Jak działa AI – kliknij, żeby zmienić": "How AI works – click to change",
    "Notatki powstają w trakcie nagrywania, a pytania można zadawać od razu.":
        "Notes are written while you record, and you can ask questions right away.",
    "Zdjęcia, schematy, wykresy i tabele ze slajdów dostają opis w notatkach („Na slajdzie”), a model dokładniej "
    "odczytuje tekst i wzory.":
        "Photos, diagrams, charts and tables from slides get a description in the notes (“On the slide”), and the model "
        "reads text and formulas more accurately.",
    "Aplikacja stworzona przez <b>{author}</b> wyłącznie w celach osobistych – do własnej nauki. Udostępniana bez "
    "gwarancji. {where} Pamiętaj o zasadach uczelni dotyczących nagrywania zajęć.":
        "Created by <b>{author}</b> for personal use only – for their own studies. Provided without warranty. {where} "
        "Remember your university's rules on recording classes.",
    "Przełącz teraz": "Switch now",
    "AI pisze notatki, fiszki i egzaminy i odpowiada na pytania. Mowę zamienia na tekst zawsze Twój komputer.":
        "AI writes notes, flashcards and exams and answers questions. Speech is always turned into text on your computer.",
    "Wszystko działa lokalnie: nagrania, notatki i fiszki nie opuszczają Twojego komputera.":
        "Everything runs locally: recordings, notes and flashcards never leave your computer.",
    "Zmiana AI": "Change AI",
    "W trybie chmury profil dotyczy tylko rozpoznawania mowy.": "In cloud mode the profile only affects speech recognition.",
    "Zmiany zapisują się od razu.": "Changes are saved right away.",
    "Notatki pisze AI w chmurze, reszta działa na tym komputerze.":
        "Cloud AI writes the notes, everything else runs on this computer.",
    "Wszystko działa na tym komputerze.": "Everything runs on this computer.",
    "Whisper działa wtedy w oszczędniejszym trybie, żeby oba modele zmieściły się w pamięci karty graficznej.":
        "Whisper then uses a lighter mode so that both models fit in the graphics card's memory.",
    "Obrazy slajdów są wtedy wysyłane do wybranej firmy.": "Slide images are then sent to the company you chose.",
    "Dodaje ok. 5 s na slajd po wykładzie.": "Adds about 5 s per slide after the lecture.",
    "Przełączy się samo, gdy modele będą pobrane.": "It switches by itself once the models are downloaded.",
    "Przełączy się samo, gdy zalogujesz się albo dodasz klucz.": "It switches by itself once you sign in or add a key.",
    "Usuwam AI z tego komputera…": "Removing AI from this computer…",
    "Logowania i klucze AI": "AI sign-ins and keys",
    "AI na tym komputerze (silnik i modele)": "AI on this computer (engine and models)",
    "Pobrane przez aplikację do jej własnego folderu.": "Downloaded by the app to its own folder.",
    "Logowania i klucze do AI w chmurze": "Cloud AI sign-ins and keys",
    "Zapisane w magazynie haseł systemu. Samego konta u dostawcy to nie usuwa.":
        "Stored in the system password store. This doesn't delete your account with the provider.",
    "Ollama – wybrana": "Ollama – selected",
    "Szczegóły w logu (Ustawienia → Otwórz log).": "Details in the log (Settings → Open log).",
    # --- poprawki po przeglądzie 2.4
    "Logowanie kontem ChatGPT nie jest dostępne w tej wersji aplikacji. Wybierz innego dostawcę AI w "
    "Ustawieniach.":
        "Signing in with ChatGPT is not available in this version of the app. Choose another AI provider "
        "in Settings.",
    "Ma darmową wersję. W darmowej wersji Google może używać wysłanych treści do ulepszania usług.":
        "Has a free version. In the free version, Google may use what you send to improve its services.",
    "W darmowej wersji Google może używać wysłanych treści do ulepszania usług.":
        "In the free version, Google may use what you send to improve its services.",
    "Połączenie z tym adresem jest nieszyfrowane, więc nic nie zostało wysłane. Potwierdź adres w "
    "Ustawieniach → AI albo użyj https://.":
        "The connection to this address is not encrypted, so nothing was sent. Confirm the address in "
        "Settings → AI or use https://.",
    "AI na tym komputerze działa tylko na Macach z układem Apple (M1 lub nowszy). Wybierz AI w chmurze.":
        "AI on this computer only works on Macs with Apple silicon (M1 or later). Choose cloud AI.",
    "AI na tym komputerze nie jest jeszcze dostępne w tej wersji.":
        "AI on this computer is not available in this version yet.",
    "AI nie odpowiada": "AI is not responding",
    "Nieznany błąd ({x}). Szczegóły są w logu.": "Unknown error ({x}). See the log for details.",
    "Nagrywać możesz i bez AI – notatki zrobisz później w bibliotece.":
        "You can record without AI – make the notes later in the library.",
    "Brak internetu – nagrywać możesz, notatki zrobisz później":
        "No internet – you can record now and make the notes later",
    "Nagranie i transkrypcja działają bez internetu. Czekają tylko notatki i inne funkcje AI: gdy internet "
    "wróci, otwórz wykład w bibliotece i kliknij „Spróbuj ponownie”.":
        "Recording and transcription work without internet. Only notes and other AI features have to wait: "
        "when you are back online, open the lecture in the library and click “Try again”.",
    "Gdy limit się odnowi albo wybierzesz inne AI, otwórz wykład i kliknij „Spróbuj ponownie”.":
        "When the limit resets or you choose another AI, open the lecture and click “Try again”.",
    "Spróbuj ponownie za kilka minut.": "Try again in a few minutes.",
    "Notatki na żywo wstrzymane do końca nagrania: {why} Nagranie i transkrypcja trwają dalej, a notatki "
    "zrobisz po wykładzie.":
        "Live notes are off until the end of this recording: {why} Recording and transcription continue; "
        "make the notes after the lecture.",
    "Notatki na żywo: AI nie odpowiada, próbuję ponownie. Nagranie trwa dalej.":
        "Live notes: AI is not responding, trying again. Recording continues.",
    "Notatki na żywo wstrzymane: {why} Nagranie trwa dalej, a notatki na żywo wrócą, gdy AI znów odpowie.":
        "Live notes paused: {why} Recording continues, and live notes will resume when AI responds again.",
    "Program Ollama": "The Ollama program",
    "Pokaż więcej": "Show more",
    "{app} – przygotowanie": "{app} – setup",
    "Bez konta też nagrasz wykład i zrobisz transkrypcję – notatki zrobisz po zalogowaniu.":
        "You can record and transcribe without an account – make notes once you sign in.",
    "Wybierz firmę i zaloguj się": "Choose a company and sign in",
    "AI w chmurze jest połączone": "Cloud AI is connected",
    "Możesz przejść dalej. Konto i opcje zmienisz też później w Ustawieniach → AI.":
        "You can continue. You can change the account and options later in Settings → AI.",
    "Jak dokładnie zapisywać mowę?": "How accurate should speech recognition be?",
    "Najpierw wybierz, jak ma działać AI": "First, choose how AI should work",
    "Pobiera się ok. {fmt_gb} (biblioteki i modele AI) – to może potrwać od kilkunastu minut do godziny. "
    "Możesz w tym czasie korzystać z komputera.":
        "Downloading about {fmt_gb} (libraries and AI models) – this can take from 15 minutes to an hour. "
        "You can keep using your computer.",
    "Notatki pisze AI w chmurze. Mowę zamienia na tekst Twój komputer – profil dotyczy tylko tego.":
        "Cloud AI writes the notes. Your computer turns speech into text – the profile only affects that.",
    "Konto AI jest gotowe": "Your AI account is ready",
    "Teraz połącz konto AI": "Now connect your AI account",
    "Na koniec wybierz dokładność rozpoznawania mowy": "Finally, choose how accurate speech recognition should be",
    "Na koniec dopasuj aplikację do komputera": "Finally, match the app to your computer",
    "Połączenie nieszyfrowane": "Unencrypted connection",
    "Każdy po drodze (np. w tej samej sieci Wi-Fi) może odczytać wysyłane notatki i klucz. Jeśli serwer to "
    "obsługuje, użyj adresu https://.":
        "Anyone along the way (for example on the same Wi-Fi) can read the notes and the key you send. If "
        "the server supports it, use an https:// address.",
    "Zapisz mimo to": "Save anyway",
    "Połączenie nieszyfrowane – klucz i tekst mogą zostać podejrzane.":
        "Unencrypted connection – the key and text can be seen by others.",
    "Najszybszy tekst": "Fastest text",
    "Dokładniej i nadal na bieżąco": "More accurate and still keeps up",
    "Najdokładniejszy tekst": "Most accurate text",
    "Nie obciąża komputera podczas wykładu. Może być trochę więcej pomyłek w tekście.":
        "Light on your computer during the lecture. The text may have a few more mistakes.",
    "Do wybranej firmy trafiają: transkrypcja, notatki, pytania i – jeśli pozwolisz – obrazy slajdów.":
        "The company you choose receives the transcript, notes, questions and – if you allow it – slide images.",
    "Twój komputer: {pc} – za słaby, wybierz AI w chmurze.": "Your computer: {pc} – too weak, choose cloud AI.",
    "AI na tym komputerze potrzebuje Maca z układem Apple M1 lub nowszym – wybierz chmurę.":
        "AI on this computer needs a Mac with an Apple M1 chip or newer – choose the cloud.",
    "Ten sam model mowy co „Lekki”, ale sprawdza każde zdanie dokładniej.":
        "The same speech model as “Light”, but it checks each sentence more carefully.",
    "Większy model mowy: mniej pomyłek w tekście. Dobry na nowszy komputer.":
        "A larger speech model: fewer mistakes in the text. Good for a newer computer.",
    "Ten sam model mowy co „Zrównoważony”, ale sprawdza każde zdanie najdokładniej – pracuje dłużej, więc "
    "potrzebuje mocnego komputera.":
        "The same speech model as “Balanced”, but it checks each sentence most carefully – it takes "
        "longer, so it needs a powerful computer.",
    "Największy model mowy i najmniej pomyłek. Potrzebuje mocnej karty NVIDIA.":
        "The largest speech model and the fewest mistakes. Needs a powerful NVIDIA card.",
    "Nie udało się uruchomić silnika AI. Spróbuj ponownie albo zobacz szczegóły w logu.":
        "The AI engine couldn't be started. Try again or see the log for details.",
    "W każdej chwili możesz wrócić do AI na tym komputerze: Ustawienia → AI.":
        "You can go back to AI on this computer at any time: Settings → AI.",
    "Nagranie wykładu jest najważniejsze – „Nagrywaj mimo to” nagra dźwięk i slajdy. Transkrypcję i "
    "notatki zrobisz później w bibliotece.":
        "The recording matters most – “Record anyway” records sound and slides. Make the transcript and "
        "notes later in the library.",
    "Nagranie wykładu jest najważniejsze – „Nagrywaj mimo to” nagra dźwięk i slajdy i zrobi transkrypcję. "
    "Notatki zrobisz później w bibliotece.":
        "The recording matters most – “Record anyway” records sound and slides and makes the transcript. "
        "Make the notes later in the library.",
    "Możesz nagrywać od razu – dźwięk, slajdy i transkrypcja działają.":
        "You can record right away – sound, slides and transcription work.",
    "Nagrywać możesz i bez niej – notatki zrobisz później w bibliotece.":
        "You can record without it – make the notes later in the library.",
    "AI pracuje": "AI is working",
    "Ten wykład nie ma jeszcze transkrypcji. Użyj „Więcej → Transkrybuj ponownie z nagrania”.":
        "This lecture has no transcript yet. Use “More → Re-transcribe from the recording”.",
    "Nie udało się": "That didn't work",
    "Notatki mogą powstawać bez programu Ollama – na tym komputerze albo przez Twoje konto, np. {name}. "
    "Obecne ustawienia dalej działają.":
        "Notes can be made without the Ollama program – on this computer or through your account, e.g. "
        "{name}. Your current settings still work.",
    "Przerwane nagranie": "Interrupted recording",
    "Nagranie „{title}” zostało przerwane i nie udało się go w pełni odczytać.\n\n{message}":
        "The recording “{title}” was interrupted and could not be read completely.\n\n{message}",
    "Podgląd": "Preview",
    "Nie udało się zrobić zrzutu tego źródła.": "Couldn't capture this source.",
    "Nagrywanie trwa. Transkrypcję i notatki zrobisz później w bibliotece.":
        "Recording. Make the transcript and notes later in the library.",
    "Nagrywanie trwa. Jeśli AI nie zadziała do końca wykładu, notatki zrobisz później w bibliotece.":
        "Recording. If AI isn't working by the end of the lecture, make the notes later in the library.",
    "Nagrania zostają na Twoim komputerze. Do wybranej firmy AI trafiają: transkrypcja, notatki, pytania i "
    "– jeśli pozwalasz – obrazy slajdów.":
        "Recordings stay on your computer. The AI company you chose receives the transcript, notes, "
        "questions and – if you allow it – slide images.",
    "Ollama nie działa. Uruchom ją (np. przyciskiem „Uruchom Ollamę” na ekranie „Nowa notatka”) albo "
    "zainstaluj ze strony <a href='https://ollama.com/download'>ollama.com</a>.":
        "Ollama isn't running. Start it (e.g. with “Start Ollama” on the “New note” screen) or install it "
        "from <a href='https://ollama.com/download'>ollama.com</a>.",
    "Pobieranie modelu": "Model download",
    "Notatki tworzy model w programie Ollama na tym komputerze – bez internetu i bez opłat. Polecane: ":
        "Notes are made by a model in the Ollama program on this computer – no internet, no fees. Recommended: ",
    "AI na tym komputerze trzeba najpierw pobrać ({size}). Pobrać teraz w tle? Do tego czasu nowe notatki "
    "nie powstaną.":
        "AI on this computer has to be downloaded first ({size}). Download now in the background? New "
        "notes can't be made until then.",
    "Teraz notatki pisze AI na tym komputerze.": "For now, AI on this computer writes your notes.",
    "Teraz notatki pisze Ollama.": "For now, Ollama writes your notes.",
    "Teraz notatki pisze AI w chmurze ({name}).": "For now, cloud AI ({name}) writes your notes.",
    "Brakuje bibliotek karty graficznej (CUDA). Odinstaluj aplikację i zainstaluj ją ponownie z Microsoft "
    "Store.":
        "Graphics card libraries (CUDA) are missing. Uninstall the app and install it again from the "
        "Microsoft Store.",
    "Brakuje bibliotek karty graficznej (CUDA). Zamknij aplikację i uruchom „Wykłady.exe --setup” – "
    "instalator je dogra.":
        "Graphics card libraries (CUDA) are missing. Close the app and run “Wykłady.exe --setup” – the "
        "installer will add them.",
    "Tekst slajdów pojawi się tutaj, gdy zostanie odczytany.": "Slide text will appear here once it has been read.",
    "biblioteka": "library",
    "motyw, modele, aktualizacje": "theme, models, updates",
    "{name}: anulowano": "{name}: cancelled",
    "— fragment {i}/{n} —": "— part {i}/{n} —",
    "aplikacji": "the app",
    "systemu": "the system",
    "filtr: do nauki": "filter: to study",
    "filtr: w toku": "filter: in progress",
    "Definicja": "Definition",
    "Wzór": "Formula",
    "Przykład": "Example",
    "pokaż w notatce": "show in note",
    "umiem": "known",
    "Pozostałe": "Other",
    " Wybierz rodzaj notatki.": " Choose the type of note.",
    "Transkrypcja zrobi się w tle, a notatki zrobisz później w bibliotece.":
        "The transcript is made in the background; make the notes later in the library.",
    "Nie udało się zaktualizować:\n\n{err}": "The update didn't work:\n\n{err}",
}

# liczba mnoga: pierwsza polska forma z tn(...) → (1 sztuka, wiele)
EN_PLURAL: dict[str, tuple[str, str]] = {
    "{n} dzień nauki z rzędu": ("{n}-day study streak", "{n}-day study streak"),
    "Seria: {n} dzień z rzędu · dziś ocenione fiszki: {today}": ("Streak: {n} day · cards reviewed today: {today}",
                                                                 "Streak: {n} days · cards reviewed today: {today}"),
    "{n} wykład": ("{n} lecture", "{n} lectures"),
    "za {n} dzień": ("in {n} day", "in {n} days"),
    "{n} fiszka": ("{n} card", "{n} cards"),
    "{n} slajd": ("{n} slide", "{n} slides"),
    "{n} temat": ("{n} topic", "{n} topics"),
    "{n} kategoria": ("{n} category", "{n} categories"),
    "Ucz się · {n} fiszka": ("Study · {n} card", "Study · {n} cards"),
    "Plik: {name} ({n} slajd)": ("File: {name} ({n} slide)", "File: {name} ({n} slides)"),
    "dzień": ("day", "days"),
    "{n} pytanie": ("{n} question", "{n} questions"),
    "rekord: {n} dzień": ("best: {n} day", "best: {n} days"),
    "{n} dzień z rzędu": ("{n} day in a row", "{n} days in a row"),
    "{n} opanowana": ("{n} mastered", "{n} mastered"),
    "Brakuje modelu {names}": ("Model {names} is missing", "Models missing: {names}"),
    "Przed nagrywaniem: {n} problem": ("Before recording: {n} problem", "Before recording: {n} problems"),
    "Rozpoznano {n} pytanie": ("Recognised {n} question", "Recognised {n} questions"),
    "{n} wielokrotnego wyboru": ("{n} multiple choice", "{n} multiple choice"),
    "{n} otwarte": ("{n} open", "{n} open"),
}
