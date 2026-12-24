"""Teksty strony po polsku. Dozwolony prosty HTML (<b>, <a>). Twarde spacje dodaje build_site.py."""
T = {
    "lang": "pl", "locale": "pl_PL", "locale_alt": "en_GB",
    "title": "SlideScribe – darmowa aplikacja do notatek z wykładów",
    "description": "Nagrywa wykład i slajdy, robi transkrypcję na Twoim komputerze, a z niej notatki, ściągę, fiszki i egzamin próbny. Za darmo, Windows i Mac.",
    "og_title": "SlideScribe – notatki z wykładów robią się same",
    "og_description": "Darmowa aplikacja dla studentów: nagrywa wykład i slajdy, a z nagrania robi notatki, ściągę, fiszki i egzamin próbny. Windows i Mac.",
    "og_alt": "SlideScribe: notatka z wykładu i napis „Nagrywasz wykład, a notatki robią się same”.",
    "og_kicker": "Darmowa aplikacja dla studentów", "og_l1": "Nagrywasz wykład,", "og_l2": "a", "og_mark": ["notatki robią", "się same"],
    "og_sub": "Notatki, ściąga, fiszki, egzamin próbny", "og_foot": "Windows i Mac",

    # pasek górny i mikroteksty
    "skip": "Przejdź do treści", "nav_label": "Główna",
    "nav": [("funkcje", "Funkcje"), ("ai", "AI"), ("prywatnosc", "Prywatność"), ("wymagania", "Wymagania"), ("faq", "FAQ")],
    "download": "Pobierz", "other_lang": "English", "other_short": "EN", "other_code": "en",
    "suggest": "This page is also available in English", "to_dark": "Włącz tryb ciemny", "to_light": "Włącz tryb jasny",
    "zoom": "Otwórz zrzut w pełnym rozmiarze", "top": "Wróć na górę",

    # hero
    "kicker": "SlideScribe – darmowa aplikacja do notatek z wykładów",
    "h1": "Nagrywasz wykład,<br>a <mark>notatki robią się&nbsp;same</mark>",
    "lead": "SlideScribe nagrywa dźwięk wykładu i slajdy z ekranu, zamienia mowę na tekst na Twoim komputerze",
    "lead2": " i układa z tego notatki, ściągę, fiszki i egzamin próbny. Za darmo, po polsku, na Windows i Maca.",
    "said_who": "Prowadzący, 1:02:20", "said": "„To będzie na kolokwium: ostatecznym akceptorem elektronów jest tlen”.",
    "facts_label": "Najważniejsze cechy",
    "facts": ["Bez limitu minut", "Bez konta w aplikacji", "Mowa na tekst zawsze na Twoim komputerze", "Po polsku i po angielsku", "Open source (GPL-3.0)"],

    # pobieranie
    "store_btn": "Pobierz z Microsoft Store", "store_meta": "Za darmo, Windows 10 i 11",
    "store_alt": 'Wolisz bez Sklepu? {zip} – tam aplikacja nazywa się „Wykłady”.', "zip_link": "Pobierz plik .zip z GitHuba",
    "zip_btn": "Pobierz na Windows (.zip)", "zip_meta": "Za darmo, Windows 10 i 11",
    "zip_alt": 'Na GitHubie aplikacja nazywa się „Wykłady”. Jest też w {store}.', "store_link": "Microsoft Store",
    "mac_btn": "Pobierz na Maca (.dmg)", "mac_meta": "Za darmo, Mac z procesorem Apple (M1 lub nowszy)",
    "mac_alt": "Plik z GitHuba – tam aplikacja nazywa się „Wykłady”.",
    "phone_btn": "Wyślij sobie link na komputer", "phone_meta": "SlideScribe działa na komputerze: Windows 10/11 albo Mac z procesorem Apple.",
    "others": "Inne systemy:", "all_versions": "wszystkie wersje", "linux": "Na Linuksie aplikacja nie działa.",
    "phone_links": "Na komputer:", "noscript": 'Pliki do pobrania znajdziesz też na <a href="{releases}">stronie wydań na GitHubie</a>.',
    "js": {"ver": "wersja {v}, {mb} MB", "meta": "Wersja {v}, {d}, {mb} MB. ", "mac": "Mac z procesorem Apple (M1 lub nowszy)", "win": "Windows 10 i 11",
           "soon": "Mac – wkrótce", "soonMeta": "Wersja na Maca z procesorem Apple jest w przygotowaniu.",
           "copied": "Skopiowano link. Otwórz go na komputerze.", "copy": "Skopiuj ten adres i otwórz go na komputerze: "},

    # trzy kroki
    "how_h": "Od nagrania wykładu do notatek w trzech krokach",
    "how": [
        ("Nagraj", "Wybierz aplikację, w której leci wykład – Teams, Zoom albo przeglądarkę – albo mikrofon na sali. Zaznacz, gdzie są slajdy. Masz już nagranie z dyktafonu? Wrzuć plik."),
        ("Poczekaj", "Twój komputer zamienia mowę na tekst. AI układa z niego notatkę: podsumowanie, tematy, ramki Definicja, Wzór, Przykład i Ważne, a slajdy trafiają tam, gdzie o nich mówiono."),
        ("Ucz się", "Ściąga, fiszki z powtórkami, egzamin próbny i pytania do notatek – wszystko z Twojego wykładu, z odnośnikiem do miejsca, z którego pochodzi."),
    ],
    "how_note": 'Ile to trwa? Zależy od komputera i od tego, czy AI działa u Ciebie, czy w chmurze – <a href="#ai">szczegóły niżej</a>.',

    # funkcje
    "feat_h": "Co dostajesz po wykładzie",
    "feat_lead": "Zrzuty pokazują prawdziwą aplikację. Treść to jeden przygotowany przykład: wykład z biologii komórki.",
    "hero_alt": "Notatka z wykładu w SlideScribe: slajd z opisem, zakreślone zdanie, ramki Definicja i Wzór, a obok spis treści z tematami w kolorach",
    "features": [
        {"id": "nagrywanie", "h": "Nagrywanie wykładu: dźwięk z Teams albo mikrofonu i slajdy z ekranu",
         "p": ["Aplikacja nagrywa dźwięk tylko z programu, który wskażesz, więc muzyka czy film w innym oknie nie trafią do nagrania. Sama zauważa zmianę slajdu, zapisuje zrzut i czyta z niego tekst."],
         "li": ["Transkrypcja i notatki mogą pojawiać się już w trakcie wykładu.", "„Zaznacz ważne” jednym kliknięciem, pauza i start o wybranej godzinie.", "Gdy komputer się zawiesi, nagranie da się odzyskać."],
         "shots": [("nagrywanie", "Nagrywanie wykładu na żywo: transkrypcja po lewej, notatki pośrodku, a po prawej bieżący slajd i miniatury", "Transkrypcja, notatki na żywo i złapane slajdy – jeszcze w trakcie wykładu.")]},
        {"id": "notatki", "h": "Notatki z wykładu, które da się czytać",
         "p": ["Zamiast ściany tekstu dostajesz podsumowanie, tematy z krótkim „W skrócie”, zakreślone najważniejsze zdania i kolorowe ramki: Definicja, Wzór, Przykład, Ważne. Slajdy są w notatce, a przy każdym fragmencie możesz odsłuchać, co dokładnie powiedział prowadzący."],
         "li": ["Notatki w języku wykładu albo w innym – np. wykład po angielsku, notatki po polsku.", "Wzory matematyczne wyglądają jak wzory, nie jak kod.", "Eksport do PDF (także w formacie na telefon) i HTML; notatkę skopiujesz też jako Markdown."],
         "shots": [("ramki", "Zbliżenie notatki: „W skrócie”, zakreślone zdanie oraz ramki Definicja, Wzór, Przykład i Ważne", "Każda ramka ma swój kolor i podpis, więc wiesz, czego szukać.")]},
        {"id": "sciaga", "h": "Ściąga: wszystkie definicje i wzory z wykładu",
         "p": ["Jedna strona do powtórki przed kolokwium. Aplikacja zbiera z notatki definicje, wzory, przykłady i rzeczy, które prowadzący podkreślał – pogrupowane tematami."],
         "li": ["Filtry: tylko definicje, tylko wzory, tylko „Ważne”.", "„Pokaż w notatce” przenosi do miejsca, z którego pochodzi fragment.", "Osobno zebrane to, co prowadzący mówił o egzaminie."],
         "shots": [("sciaga", "Ściąga z wykładu: definicje, przykłady i ważne zdania zebrane według tematów, z odnośnikami do notatki", "Ściąga: definicje, przykłady i ważne rzeczy z odnośnikami do notatki.")]},
        {"id": "fiszki", "h": "Fiszki z wykładu, z powtórkami",
         "p": ["Fiszki robi AI z gotowych notatek, gdy o to poprosisz – przełącznikiem „Zrób fiszki z tego wykładu” albo przyciskiem „Wygeneruj fiszki”. Gdy klikniesz „Umiem”, karta wróci po 1, 3, 7, 16… dniach; gdy „Jeszcze nie” – jeszcze dziś. Tak jak w Anki, tylko bez przepisywania."],
         "li": ["Fiszki podzielone na kategorie, cel dzienny i seria dni nauki.", "Nauka z jednego wykładu, przedmiotu albo wszystkiego naraz.", "Eksport do Anki, jeśli wolisz uczyć się tam."],
         "shots": [("fiszki", "Nauka z fiszek w SlideScribe: pytanie o łańcuch oddechowy, odpowiedź i przyciski „Jeszcze nie” oraz „Umiem”", "Pod odpowiedzią widać, z którego miejsca w notatce pochodzi.")]},
        {"id": "egzamin", "h": "Egzamin próbny i test z własnych notatek",
         "p": ["Wybierasz zakres – jeden wykład albo cały przedmiot – liczbę pytań i poziom. Dostajesz pytania A–D, prawda/fałsz i otwarte, a po każdym widzisz, skąd w notatkach jest odpowiedź.",
               "Masz zestaw pytań z poprzednich lat? Wklej go do „Rozwiąż test”: aplikacja odpowiada wyłącznie na podstawie Twoich notatek, a gdy odpowiedzi w nich nie ma, pisze „nie wiem”, zamiast zgadywać."],
         "li": ["Pytania bez potwierdzenia w notatkach są odrzucane, zanim je zobaczysz.", "Po egzaminie: wynik, lista błędów i „Powtórz błędne”.", "Zgadywanie z wiedzy ogólnej możesz włączyć – takie odpowiedzi mają znak zapytania."],
         "shots": [("egzamin", "Pytanie egzaminu próbnego z zaznaczoną dobrą odpowiedzią, cytatem i odnośnikiem do notatki", "Egzamin próbny: pytanie A–D z odnośnikiem do notatki."),
                   ("test", "Rozwiązany test powtórkowy: lista odpowiedzi z cytatami z notatek, a przy pytaniu spoza wykładu „nie wiem”", "„Rozwiąż test”: przy pytaniu spoza wykładu – „nie wiem”.")]},
        {"id": "zapytaj", "h": "Zapytaj notatkę – odpowiedź zawsze z cytatem",
         "p": ["Wpisz pytanie z zadania domowego albo coś, co było niejasne na wykładzie. Odpowiedź powstaje tylko z Twoich notatek i ma dosłowny cytat z odnośnikiem, a aplikacja sprawdza, czy ten cytat naprawdę jest w notatce. Gdy czegoś w niej nie ma, zobaczysz „Brak w notatce”."],
         "li": ["Pytania do jednego wykładu, całego przedmiotu albo wszystkich notatek.", "Działa też w trakcie nagrywania: „co prowadzący mówił przed chwilą?”."],
         "shots": [("zapytaj", "Pytania do notatki: odpowiedzi z cytatem i odnośnikiem do tematu, a przy jednym pytaniu „Brak w notatce”", "Wzoru, którego nie było na wykładzie, aplikacja nie zmyśla.")]},
    ],
    "more_h": "I jeszcze",
    "more": ["Notatka z pliku: nagranie z dyktafonu (m4a, mp3, wav), wideo (mp4, mov) i zdjęcia slajdów z telefonu.",
             "Słownik terminów przedmiotu – żeby nazwiska i pojęcia były dobrze rozpoznawane.",
             "Przerwa w wykładzie? Druga część dopisuje się do tej samej notatki.",
             "Notatki na telefonie: PDF-y same trafiają do folderu Dysku Google, OneDrive albo iCloud.",
             "Trzy motywy – Zeszyt, Atrament, Akademia – każdy jasny i ciemny.",
             'Pełny opis funkcji: <a href="{root}poradnik.html">poradnik</a>.'],

    # AI
    "ai_h": "AI na Twoim komputerze albo w chmurze – Ty wybierasz",
    "ai_lead": "AI pisze notatki, fiszki i egzaminy i odpowiada na pytania. Przy pierwszym uruchomieniu aplikacja sprawdza Twój komputer i podpowiada, co do niego pasuje. Wybór zmienisz w każdej chwili w Ustawieniach.",
    "ai_lead2": "Jedno się nie zmienia: mowę na tekst zawsze zamienia Twój komputer, a nagranie dźwięku nigdy go nie opuszcza.",
    "ai_alt": "Ustawienia AI: wybór między AI na tym komputerze a AI w chmurze", "ai_cap": "Ten sam wybór w Ustawieniach aplikacji.",
    "cmp_caption": "Porównanie: AI na tym komputerze i AI w chmurze", "cmp_head": ["Na tym komputerze", "W chmurze"], "cmp_corner": "Pytanie",
    "cmp": [
        ("Kto pisze notatki", "AI wbudowane w aplikację: polski model Bielik (notatki) i Qwen3-VL (opisy slajdów). Niczego nie instalujesz osobno.", "AI firmy, którą wybierzesz: logowanie kontem ChatGPT albo OpenRouter, albo własny klucz API (Google Gemini, OpenAI, Claude)."),
        ("Co opuszcza komputer", "Nic. Notatki, slajdy i nagrania zostają u Ciebie.", "Po Twojej zgodzie: tekst transkrypcji, notatek i pytań oraz – jeśli nie wyłączysz – obrazy slajdów. Nagranie dźwięku nigdy."),
        ("Koszt", "Za darmo.", "Zależy od dostawcy: ChatGPT wymaga planu Plus albo Pro (w ramach jego limitów), OpenRouter i klucze API są płatne za użycie, Gemini ma darmową wersję."),
        ("Komputer", "Najlepiej karta NVIDIA z 8 GB pamięci albo Mac z 16 GB. Na słabszym działa, ale notatki z wykładu mogą powstawać godzinę lub dłużej.", "Wystarczy słabszy laptop."),
        ("Do pobrania", "Ok. 7–24 GB, zależnie od profilu (Mac: ok. 7–15 GB).", "Ok. 2–6 GB (biblioteki i model mowy)."),
        ("Internet", "Tylko do instalacji i aktualizacji.", "Potrzebny do notatek. Bez niego nagrywanie i transkrypcja działają, a notatki dokończysz później jednym kliknięciem."),
        ("Dla kogo", "Masz mocniejszy komputer, nagrywasz rzeczy, których nie chcesz nikomu wysyłać, albo nie chcesz za nic płacić.", "Masz słabszy laptop albo mało miejsca na dysku i zgadzasz się, że tekst wykładu trafi do wybranej firmy."),
    ],
    "ai_small": ['Opłaty i limity nalicza dostawca AI, nie aplikacja; obowiązują jego regulamin i polityka prywatności. W darmowej wersji Gemini Google może używać wysłanych treści do ulepszania swoich usług. SlideScribe to niezależna aplikacja – nie jest powiązana z OpenAI, OpenRouter, Anthropic ani Google i nie jest przez te firmy wspierana. Co dokładnie jest wysyłane i jak to wyłączyć: <a href="{root}prywatnosc.html">polityka prywatności</a>.',
                 "<b>Dla zaawansowanych:</b> masz już program Ollama albo własny serwer zgodny z API OpenAI (np. w sieci uczelni)? Aplikacja potrafi z nich korzystać."],

    # prywatność
    "priv_h": "Prywatność: co zostaje na komputerze, a co może go opuścić",
    "priv": [("Nagranie zostaje u Ciebie.", "Transkrypcja wykładu zawsze powstaje lokalnie – nagranie dźwięku nie jest wysyłane nigdzie, w żadnym trybie."),
             ("Chmura tylko za zgodą.", "Zanim cokolwiek trafi do AI w chmurze, aplikacja pokazuje, co i do kogo wyśle, i czeka na „Rozumiem, włącz”. Wysyłanie obrazów slajdów możesz wyłączyć."),
             ("Autor niczego nie zbiera.", "Nie ma serwera, kont, reklam, analityki ani telemetrii. Ta strona też nie używa cookies ani skryptów śledzących."),
             ("Hasła nie leżą w plikach.", "Logowania i klucze API są w Menedżerze poświadczeń Windows albo w Pęku kluczy macOS."),
             ("Wszystko da się usunąć.", "„Odinstaluj” w Ustawieniach kasuje modele, biblioteki i zapisane logowania; notatki zostają, dopóki sam ich nie usuniesz.")],
    "priv_link": "Przeczytaj politykę prywatności",

    # wymagania
    "req_h": "Wymagania: Windows 10/11 albo Mac z procesorem Apple",
    "req_lead": "Aplikacja sama sprawdza komputer i proponuje jeden z trzech profili. Przy AI w chmurze wystarczy słabszy sprzęt – profil dotyczy wtedy tylko rozpoznawania mowy.",
    "req": [("Windows", ["Windows 10 (wersja 1803 lub nowsza) albo Windows 11.", "AI na tym komputerze: ok. 30 GB wolnego miejsca; najlepiej karta NVIDIA z 8 GB pamięci.", "AI w chmurze: kilka GB miejsca, internet i konto albo klucz u dostawcy AI."]),
            ("Mac", ["Mac z procesorem Apple (M1 lub nowszy). Maki z procesorem Intel nie są obsługiwane.", "macOS 12 lub nowszy; nagrywanie na żywo od macOS 14.4 (na starszym – wykład z pliku).", "Ok. 20 GB wolnego miejsca przy AI na tym komputerze."])],
    "req_none": "Nie ma wersji na telefon, tablet ani Linuksa.",
    "prof_caption": "Profile przy AI na tym komputerze",
    "prof_head": ["Profil", "Dla jakiego komputera", "Co dostajesz", "Pobieranie (Windows / Mac)"],
    "prof": [("Lekki", "Laptop bez mocnej karty, od 8 GB RAM (lepiej 16 GB). Mac z 8 GB.", "Mniejsze modele i notatki po wykładzie. Bez notatek na żywo i bez opisów obrazów ze slajdów.", "ok. 7–10 GB / ok. 7 GB"),
             ("Zrównoważony", "Karta NVIDIA z 8 GB, 16 GB RAM. Mac z 16–24 GB.", "Szybszy model mowy i notatki na żywo.", "ok. 18–20 GB / ok. 12 GB"),
             ("Pełna moc", "Karta NVIDIA z 12 GB lub więcej. Mac z 32 GB lub więcej.", "Najdokładniejsze rozpoznawanie mowy i opisy slajdów.", "ok. 20–24 GB / ok. 15 GB")],

    # instalacja
    "inst_h": "Pobierz i zainstaluj",
    "inst_lead": "Kilka kliknięć, a potem aplikacja sama pobiera to, czego potrzebuje. To może potrwać od kilkunastu minut do godziny – w tym czasie możesz normalnie korzystać z komputera.",
    "inst": {
        "store": ("Windows – z Microsoft Store", ["Otwórz SlideScribe w Microsoft Store i zainstaluj aplikację.", "Przy pierwszym uruchomieniu wybierz, jak ma działać AI: na tym komputerze albo w chmurze.", "Wybierz profil – polecany jest już zaznaczony – i poczekaj, aż aplikacja pobierze resztę."], ""),
        "zip": ("Windows – plik .zip z GitHuba", ["Rozpakuj plik w stałym miejscu, np. C:\\Wykłady (nie w „Pobranych”).", "Uruchom Wykłady.exe i wybierz, jak ma działać AI.", "Wybierz profil i poczekaj na pobranie reszty."], "<b>„System Windows ochronił ten komputer”</b> – plik z GitHuba nie ma płatnego podpisu. Kliknij „Więcej informacji”, a potem „Uruchom mimo to”. Tylko za pierwszym razem."),
        "mac": ("Mac", ["Otwórz plik .dmg i przeciągnij aplikację do folderu Aplikacje.", "Za pierwszym razem: Ustawienia systemowe → Prywatność i ochrona → „Otwórz mimo to” (na starszym macOS: prawy przycisk na aplikacji → Otwórz).", "Wybierz, jak ma działać AI, i poczekaj na pobranie."], "<b>Aplikacja nie ma podpisu Apple</b>, dlatego macOS pyta o zgodę. Przy pierwszym nagrywaniu zapyta też o mikrofon, dźwięk systemu i nagrywanie ekranu – aplikacja pokaże, gdzie to włączyć."),
    },
    "important": "Ważne",
    "inst_small": "Aktualizacje: wersję ze Sklepu aktualizuje Microsoft Store; wersja z GitHuba ma przycisk „Sprawdź aktualizacje” w Ustawieniach. Notatki i nagrania zostają bez zmian.",

    # FAQ (ten sam tekst trafia do JSON-LD)
    "faq_h": "Pytania i odpowiedzi",
    "faq": [
        ("Czy SlideScribe jest naprawdę darmowy?", "Tak. SlideScribe to darmowa aplikacja do wykładów dla studentów: nie ma płatnej wersji, reklam, limitu minut ani własnych kont, a jej kod jest otwarty (licencja GPL-3.0). Z AI działającym na Twoim komputerze nie płacisz nikomu nic. Koszt może pojawić się tylko wtedy, gdy sam wybierzesz AI w chmurze u płatnego dostawcy – wtedy płacisz jemu, nie autorowi aplikacji."),
        ("Czy moje nagrania są gdzieś wysyłane?", "Nagranie dźwięku nie jest wysyłane nigdy – mowę na tekst zamienia Twój komputer. W trybie „Na tym komputerze” notatki, slajdy i nagrania nie opuszczają komputera. W trybie „W chmurze”, po Twojej zgodzie, do wybranej firmy trafia tekst transkrypcji, notatek i pytań oraz, jeśli tego nie wyłączysz, obrazy slajdów."),
        ("Czy aplikacja działa bez internetu?", "Z AI na tym komputerze – tak. Internet jest potrzebny tylko do instalacji i aktualizacji. Z AI w chmurze bez internetu działają nagrywanie i transkrypcja, a notatki czekają i dokończysz je jednym kliknięciem, gdy wróci połączenie."),
        ("Jaki komputer jest potrzebny? Czy jest wersja na telefon?", "Windows 10 lub 11 albo Mac z procesorem Apple (M1 lub nowszy). Żeby AI działało wygodnie na Twoim komputerze, najlepiej mieć kartę NVIDIA z 8 GB pamięci albo Maca z 16 GB i ok. 30 GB wolnego miejsca; na słabszym laptopie lepiej wybrać AI w chmurze. Wersji na telefon, tablet i Linuksa nie ma – na telefonie możesz czytać notatki wyeksportowane do PDF."),
        ("Jak zrobić notatki z wykładu na Teams albo Zoomie?", "Włącz wykład, a w SlideScribe wybierz „Nowa notatka”, wskaż aplikację, w której leci dźwięk, i zaznacz obszar ze slajdami. Aplikacja nie dołącza do spotkania jako dodatkowy uczestnik – nagrywa to, co słychać i widać na Twoim komputerze. Po kliknięciu „Zakończ” notatki i ściąga zrobią się same, a fiszki – gdy o nie poprosisz."),
        ("Czy mogę wgrać nagranie z dyktafonu albo telefonu?", "Tak. W „Nowa notatka → Z pliku” dodajesz nagranie (m4a, mp3, wav) albo wideo (mp4, mov) i, jeśli chcesz, zdjęcia slajdów z telefonu. Aplikacja sama dopasuje zdjęcia do właściwych momentów nagrania – po godzinie zrobienia albo po treści."),
        ("Jak dokładne są transkrypcja i notatki?", "To zależy od jakości dźwięku, tematu i wybranego modelu, dlatego na tej stronie nie ma procentów. Pomaga słownik terminów przedmiotu i nagrywanie dźwięku prosto z aplikacji zamiast przez mikrofon. Notatki pisze AI, więc mogą zawierać błędy – możesz odsłuchać nagranie przy danym fragmencie i poprawić tekst."),
        ("Co znaczy, że „Rozwiąż test” odpowiada tylko z notatek?", "Wklejasz pytania, np. z testu z poprzednich lat, a aplikacja szuka odpowiedzi wyłącznie w Twoich notatkach z wybranego zakresu. Jeśli jej tam nie ma, przy pytaniu pojawia się „nie wiem”. Zgadywanie z wiedzy ogólnej jest domyślnie wyłączone; po włączeniu takie odpowiedzi są oznaczone znakiem zapytania. To narzędzie do powtórki, nie do użycia na egzaminie."),
        ("Czy potrzebuję ChatGPT Plus albo płatnego konta?", "Nie. Z AI na tym komputerze nie potrzebujesz żadnego konta. Jeśli wolisz chmurę, możesz zalogować się kontem ChatGPT (wymaga planu Plus albo Pro), kontem OpenRouter albo wkleić własny klucz API – Google Gemini ma darmową wersję. SlideScribe nie jest powiązany z żadną z tych firm."),
        ("Czy wolno nagrywać wykłady?", "Zanim nagrasz zajęcia, zapytaj prowadzącego o zgodę i sprawdź regulamin swojej uczelni. Nagrania i notatki zostaw do własnej nauki i nie udostępniaj ich dalej bez zgody."),
    ],

    # stopka
    "foot": [("SlideScribe", "Aplikację tworzy Wiktor Wystrychowski. Jest darmowa i open source (GPL-3.0).",
              [("{repo}", "Kod na GitHubie"), ("{repo}/blob/main/LICENSE", "Licencja GPL-3.0"), ("{repo}/issues", "Zgłoś błąd"), ("{repo}/releases", "Wszystkie wersje")]),
             ("Pomoc", "", [("{home}#pobierz", "Pobierz i zainstaluj"), ("{root}poradnik.html", "Poradnik"), ("{root}prywatnosc.html", "Polityka prywatności"), ("{home}#faq", "Pytania i odpowiedzi")]),
             ("Autor", "", [("https://www.wystrychowski.pl/", "wystrychowski.pl"), ("https://github.com/wikingowiec", "GitHub"), ("https://www.linkedin.com/in/wystrychowski/", "LinkedIn")])],
    "foot_small": "Pamiętaj o zasadach uczelni dotyczących nagrywania zajęć. SlideScribe to niezależna aplikacja, niepowiązana z OpenAI, OpenRouter, Anthropic, Google ani Microsoft. ChatGPT, Claude, Gemini, Teams, Zoom, Windows i Mac to znaki towarowe ich właścicieli.",

    # dane strukturalne
    "ld_app_desc": "Darmowa aplikacja dla studentów: nagrywa wykład i slajdy, zamienia mowę na tekst na komputerze użytkownika i robi z tego notatki, ściągę, fiszki i egzamin próbny. AI działa na tym komputerze albo w chmurze – do wyboru.",
    "ld_os": "Windows 10, Windows 11, macOS 12 lub nowszy (procesor Apple)", "ld_storage": "ok. 30 GB przy AI na tym komputerze; kilka GB przy AI w chmurze",
    "ld_features": ["Nagrywanie dźwięku z wybranej aplikacji albo mikrofonu", "Slajdy z ekranu", "Transkrypcja na komputerze użytkownika", "Notatki z ramkami: definicja, wzór, przykład, ważne", "Ściąga", "Fiszki z powtórkami", "Egzamin próbny", "Rozwiązywanie testu na podstawie notatek", "AI na tym komputerze albo w chmurze"],

    # dopiski i wezwania do pobrania (po funkcjach i na końcu strony)
    "prof_note": "Razem: biblioteki, model mowy, silnik i modele AI. Niższa liczba dotyczy komputera bez karty NVIDIA. Dokładną wartość dla Twojego komputera pokazuje instalator, zanim cokolwiek pobierze.",
    "faq_more": 'Nie ma tu Twojego pytania? Zajrzyj do <a href="{root}poradnik.html">poradnika</a> albo <a href="{repo}/issues">napisz na GitHubie</a>.',
    "cta_btn": "Pobierz SlideScribe",
    "cta": ("Wypróbuj na najbliższym wykładzie.", "Za darmo, bez konta i bez limitu minut. Windows 10/11 i Mac z procesorem Apple."),
    "cta_end": ("Zainstaluj przed następnym wykładem.", "Instalacja to kilka kliknięć – resztę aplikacja pobiera sama."),
}
