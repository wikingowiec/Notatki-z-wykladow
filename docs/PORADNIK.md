# Poradnik

## Instalacja
1. **Windows:** zainstaluj **SlideScribe** z Microsoft Store (wtedy pomiń resztę tego punktu) albo pobierz plik `.zip` ze [strony pobierania](https://wikingowiec.github.io/Notatki-z-wykladow/), rozpakuj go w stałym miejscu (np. `C:\Wykłady`) i uruchom **`Wykłady.exe`**. Przy komunikacie „System Windows ochronił ten komputer” kliknij **Więcej informacji → Uruchom mimo to**.
   **Mac (M1 lub nowszy):** otwórz plik `.dmg`, przeciągnij **Wykłady** do **Aplikacji**, a za pierwszym razem otwórz prawym przyciskiem → **Otwórz** (na macOS 15+: Ustawienia systemowe → Prywatność i ochrona → **Otwórz mimo to**).
2. Na ekranie **„Jak ma działać AI?”** wybierz **Na tym komputerze** albo **W chmurze**. Aplikacja sprawdza sprzęt i oznacza polecaną opcję; przy każdej widać, ile się pobierze. Opis obu opcji jest [niżej](#ai-na-tym-komputerze-albo-w-chmurze).
3. Przy **chmurze**: wybierz dostawcę i zaloguj się albo wklej klucz. Możesz też kliknąć **„Zaloguję się później”** – aplikacja będzie nagrywać i robić transkrypcję, a notatki zrobisz po zalogowaniu.
4. Wybierz **profil** (Lekki / Zrównoważony / Pełna moc) – polecany jest zaznaczony – i kliknij **Zainstaluj**.
5. **Ekran z notesem** pobiera biblioteki, model mowy i (przy AI na tym komputerze) silnik i modele AI. To może potrwać od kilkunastu minut do godziny; w tym czasie możesz korzystać z komputera. Jeśli zabraknie miejsca albo internetu, kliknij **„Dokończ później”** / **„Otwórz aplikację”** – nagrywać możesz od razu, a modele AI pobierzesz jednym kliknięciem na ekranie „Nowa notatka” albo w Ustawienia → AI.

Niczego więcej nie instalujesz – osobny program Ollama nie jest już potrzebny.

## AI na tym komputerze albo w chmurze
AI pisze notatki, fiszki i egzaminy i odpowiada na pytania. **Mowę na tekst zawsze zamienia Twój komputer**, a nagranie dźwięku nigdy go nie opuszcza. Wybór zmienisz w każdej chwili: **Ustawienia → AI** (albo kliknij plakietkę „AI: …” na ekranie „Nowa notatka”).

### Na tym komputerze
- Aplikacja sama pobiera silnik AI i modele do własnego folderu: **Bielik 11B** (notatki po wykładzie), **Bielik 4.5B** (lżejszy – notatki na żywo, profil Lekki) i **Qwen3-VL** (opisy slajdów).
- Prywatnie, bez internetu i za darmo – notatki i slajdy nie opuszczają komputera. Internet jest potrzebny tylko do pobrania.
- Najlepiej działa z kartą NVIDIA (8 GB pamięci lub więcej) albo na Macu z 16 GB pamięci. Na słabszym komputerze notatki z wykładu mogą powstawać godzinę albo dłużej – wtedy lepsza będzie chmura.
- **Ustawienia → AI → Modele na tym komputerze:** przycisk **Pobierz** (pobieranie idzie w tle, można je przerwać i wznowić), wybór modelu notatek, modelu na żywo i modelu do slajdów oraz **Usuń pobrane modele**.

### W chmurze
Notatki pisze AI firmy, którą wybierzesz. Dostawcy:

| Dostawca | Jak się łączysz | Koszt |
|---|---|---|
| **ChatGPT** | Przycisk „Continue with ChatGPT” otwiera stronę logowania w przeglądarce. | Wymaga planu ChatGPT Plus albo Pro; bez dodatkowych opłat, w ramach limitów planu. |
| **OpenRouter** | Logowanie kontem OpenRouter w przeglądarce. Jedno konto, wiele modeli (GPT, Claude, Gemini i inne). | Płatne za użycie – doładowujesz konto dowolną kwotą. |
| **Google Gemini** | Klucz z Google AI Studio. | Ma darmową wersję. W darmowej wersji Google może używać wysłanych treści do ulepszania usług. |
| **OpenAI** | Klucz API OpenAI (osobny od planu ChatGPT). | Płatne za użycie. |
| **Claude (Anthropic)** | Klucz API Anthropic (osobny od planu Claude). | Płatne za użycie. |
| **Własny adres** | Dowolny serwer zgodny z API OpenAI, np. w sieci uczelni. Klucz jest opcjonalny. | Zależy od serwera. |

- **Logowanie** odbywa się w przeglądarce. Jeśli po zalogowaniu strona się nie otwiera, skopiuj jej adres z paska przeglądarki i wklej w aplikacji (pole „Wklej adres z przeglądarki”).
- **Zgoda.** Zanim cokolwiek zostanie wysłane, zobaczysz okno **„Włączyć AI w chmurze?”**: co jest wysyłane (tekst transkrypcji, notatki, Twoje pytania i obrazy slajdów), do kogo i czego aplikacja nie wysyła (nagrania dźwięku). Bez „Rozumiem, włącz” nic nie wychodzi z komputera.
- **Praca w tle.** W chmurze aplikacja wysyła dane także wtedy, gdy nic nie klikasz: przy notatkach na żywo i automatycznych notatkach po nagraniu. Przy ChatGPT zużywa to limit Twojego planu.
- **Opcje** (Ustawienia → AI): **Model dokładny** (notatki, pytania, egzaminy, opisy slajdów), **Model szybki** (notatki na żywo, szybkie egzaminy) – zostaw „Zalecany”, jeśli nie masz powodu zmieniać; **Wysyłaj obrazy slajdów** (wyłączone = wysyłany jest tylko tekst); **Sprawdź połączenie** (jedno krótkie zapytanie bez Twoich danych).
- **Zużycie i koszty** nalicza dostawca. Przy wykładzie zobaczysz, ile tokenów poszło na notatki; link do strony konta („Manage usage” przy ChatGPT) jest w Ustawienia → AI.
- **Wylogowanie:** Ustawienia → AI → **Wyloguj** (przy kluczu: **Usuń**). Logowania i klucze są zapisane w magazynie haseł systemu, nie w plikach aplikacji.

**Gdy nie ma internetu albo skończył się limit:** nagrywanie i transkrypcja działają normalnie. Na ekranie „Nowa notatka” pojawia się baner (np. „Brak internetu – nagrywać możesz, notatki zrobisz później”), a wykład w bibliotece dostaje stan **„Czeka na AI”** z powodem. Gdy przeszkoda zniknie, otwórz wykład i kliknij **Spróbuj ponownie** – gotowe części nie robią się drugi raz. Notatki nie zrobią się same. Tylko notatki na żywo w trwającym nagraniu wracają bez Twojego udziału, gdy wróci internet; przy innym powtarzającym się błędzie wyłączają się do końca nagrania.

### Ollama (dla zaawansowanych)
Jeśli używasz aplikacji od wersji 2.3 lub starszej, po aktualizacji nic się nie zmienia – notatki dalej pisze Twoja Ollama, a u góry pojawi się karta **„Nowość: AI wbudowane w aplikację albo w chmurze”** z przyciskami „Zobacz opcje” i „Zostaję przy obecnym”. Przy nowej instalacji Ollamę wybierzesz przyciskiem **„Mam już Ollamę – użyj jej”** (w instalatorze widać go, gdy aplikacja wykryje Ollamę; jest też w Ustawienia → AI). Ollamę instalujesz i aktualizujesz wtedy samodzielnie ze strony ollama.com.

### Przełączanie
W Ustawienia → AI kliknij drugą kartę. Dopóki nowy wybór nie jest gotowy (modele niepobrane albo brak logowania), aplikacja pracuje po staremu i pokazuje pasek „Teraz notatki pisze …”; przełączy się sama, gdy wszystko będzie gotowe. Notatki zrobione wcześniej zostają bez zmian; **Generuj ponownie** tworzy je od nowa aktualnym AI.

## Okno aplikacji
Po lewej jest pasek boczny:

| Pasek boczny | Co tam jest |
|---|---|
| **Nowa notatka** | Nowe nagranie albo notatka z plików. W trakcie nagrywania obok pozycji widać czerwoną kropkę i czas. |
| **Biblioteka → Wszystkie wykłady / przedmioty** | Lista wykładów, a po prawej notatki, slajdy, transkrypcja i fiszki wybranego wykładu. |
| **Nauka → Fiszki** | Nauka z fiszek: ze wszystkich, z jednego przedmiotu albo z jednego wykładu. Liczba obok to fiszki do opanowania. |
| **Ustawienia** (na dole) | Zmiany zapisują się od razu. |

Gdy AI pracuje w tle, na dole paska bocznego pojawia się karta postępu. Kliknięcie jej przenosi do tego wykładu.

## Jak wyglądają notatki
Każdy temat wykładu ma ten sam, czytelny układ:
- **W skrócie**: jedno–dwa zdania, o czym jest fragment,
- punkty z **pogrubionymi pojęciami**; 1–3 najważniejsze fakty są podświetlone jak zakreślaczem,
- kolorowe ramki: **Definicja**, **Wzór**, **Przykład**, **Ważne** (to, co prowadzący podkreślał),
- pod każdym slajdem podpis, a gdy na slajdzie jest zdjęcie, schemat, wykres albo tabela, ramka **Na slajdzie** z opisem, co przedstawia.

Opisy slajdów robi model, który „widzi” obrazy. Przy AI na tym komputerze to Qwen3-VL (4B – ok. 3 GB, albo 8B – ok. 6 GB w profilu Pełna moc; pobiera się przy instalacji albo przyciskiem „Pobierz”). Przy AI w chmurze slajdy opisuje model dostawcy – tylko gdy włączona jest opcja „Wysyłaj obrazy slajdów”. Przy okazji model dokładniej odczytuje tekst i wzory ze slajdów. Lokalnie dodaje to kilka sekund na slajd po wykładzie. Wyłączysz to w Ustawienia → Notatki AI → „Opisuj obrazy na slajdach”.

Starsze notatki dostaną nowy układ po kliknięciu **Generuj ponownie**. Eksport do HTML i PDF ma ten sam wygląd (HTML także w trybie ciemnym). W edycji notatki zakreślenie to `==tekst==`, a ramka to akapit zaczynający się od `> **Definicja:**` (albo Wzór, Przykład, Ważne).

## Wygląd i układ okna
- W Ustawienia → Wygląd wybierasz **motyw** – Zeszyt (domyślny), Atrament albo Akademia – i **tryb**: Jasny, Ciemny albo „Jak system”. Każdy przedmiot ma własny kolor: kropkę w pasku bocznym, pasek na liście wykładów i górny pasek fiszki.
- Układ sam dopasowuje się do okna:
  - **szeroki monitor (21:9)**: formularz „Nowa notatka” w dwóch kolumnach; w trakcie nagrywania transkrypcja, notatki i slajdy obok siebie; obok notatki w bibliotece spis treści,
  - **zwykły (16:9)**: układ jak dotąd,
  - **pionowy (9:16) albo wąskie okno**: pasek boczny zwija się do samych ikon (przedmioty jako kolorowe literki), biblioteka pokazuje najpierw listę, a po kliknięciu notatkę z przyciskiem „‹ Wykłady”; slajdy w trakcie nagrywania są w pasku pod notatkami.
- **Rozmiar interfejsu** (Ustawienia → Ogólne): 90–150%, np. większy na dużym monitorze. Zmiana działa po ponownym uruchomieniu.

## Nowa notatka: rodzaje
Na górze karty wybierasz rodzaj notatki:

| Rodzaj | Co robi |
|---|---|
| **Dźwięk + slajdy** | Nagrywa dźwięk wykładu i łapie slajdy z ekranu (jak dotąd). |
| **Tylko dźwięk** | Tylko nagranie z aplikacji albo mikrofonu. Notatki powstają z tego, co mówi prowadzący. |
| **Tylko slajdy** | Bez dźwięku. Aplikacja robi zrzuty kolejnych slajdów, odczytuje z nich tekst i robi notatki z treści slajdów. |
| **Z pliku** | Wgrywasz własne nagranie i opcjonalnie zdjęcia slajdów. |

## Z pliku (Dyktafon z iPhone'a, mp3, wideo)
1. Wybierz **Z pliku** i kliknij **„Dodaj nagranie…”** albo przeciągnij pliki do okna. Działa m.in. `.m4a` (Dyktafon z iPhone'a), `.mp3`, `.wav`, `.mp4`, `.mov`. Kilka plików to kolejne części jednego wykładu, w podanej kolejności.
2. Opcjonalnie dodaj **zdjęcia slajdów** z telefonu (JPG, PNG albo **HEIC** z iPhone'a).
   - **„Wyprostuj zdjęcia”** wycina slajd ze zdjęcia robionego pod kątem i prostuje perspektywę. Gdy nie jest pewne, gdzie jest slajd, zostawia zdjęcie bez zmian.
   - Aplikacja sama ustala, do którego momentu nagrania pasuje zdjęcie. Najpierw porównuje **godzinę zrobienia zdjęcia** z godziną nagrania. Gdy plik nie ma metadanych, dopasowuje zdjęcia **po treści**: porównuje tekst ze slajdu z tym, co w danej chwili mówi prowadzący, zachowując kolejność zdjęć. Zdjęcia bez tekstu trafiają między sąsiadów.
   - Najlepiej przerzucaj pliki z iPhone'a tak, żeby zachowały datę, np. AirDrop, iCloud albo kabel.
3. Kliknij **„Utwórz notatkę”**. Transkrypcja i notatki robią się w tle, a postęp widać w bibliotece.

Same zdjęcia bez nagrania też działają: powstanie notatka z treści slajdów.
Zdjęcia możesz też dołożyć do istniejącego wykładu: **więcej (…) → „Dodaj zdjęcia slajdów…”**. Notatki odświeżą się same.

## Nagrywanie
1. Włącz wykład, żeby **dźwięk już leciał**. Aplikacja pojawi się wtedy na liście z dopiskiem „gra teraz”.
2. **Dźwięk**: wybierz aplikację z wykładem (np. Teams albo Chrome). Na wykładzie stacjonarnym wybierz mikrofon.
   - Chrome nagrywa się w całości, ze wszystkimi kartami. To, co chcesz oglądać w tle, puszczaj w innej przeglądarce lub aplikacji.
3. **Slajdy**: wybierz monitor albo okno. Pod spodem zobaczysz podgląd. Kliknij **„Zaznacz obszar slajdu”** i obrysuj sam slajd, bez kamerki i czatu.
   - Wybrane okno może być zasłonięte, ale **nie zminimalizowane**.
4. Kliknij przycisk nagrywania na dole. Pasek poziomu dźwięku powinien się ruszać, gdy prowadzący mówi.
5. W trakcie nagrywania:
   - kliknięcie miniatury slajdu po prawej **powiększa** go,
   - **„×”** w rogu miniatury **usuwa** niechciany zrzut (np. kamerkę prowadzącego). Jeśli ten sam obraz wróci, aplikacja go pominie,
   - w karcie **Transkrypcja** obok mowy widać na żywo **tekst ze slajdów**.
   
   Aplikacja rozpoznaje **powroty do wcześniejszego slajdu** (nie robi drugiej kopii) i **slajdy z animacją**, na których punkty pojawiają się po kolei: zostaje jeden slajd w pełnej wersji.
6. Kliknij **Zakończ**. Aplikacja przejdzie do wykładu w bibliotece i sama zrobi notatki (a także fiszki, jeśli przed nagraniem włączysz w Opcjach **„Zrób fiszki z tego wykładu”**).

**Start o wybranej godzinie:** w polu „Rozpocznij” wybierz **O godzinie** i ustaw czas – nagrywanie zacznie się samo. Aplikacja musi być wtedy uruchomiona, a komputer włączony.

## Biblioteka
- U góry wykładu możesz przełączać między: **Notatki | Ściąga | Zapytaj | Slajdy | Transkrypcja | Fiszki | Egzamin**.
- **Ściąga** zbiera z notatki wszystkie **definicje, wzory, przykłady i ważne rzeczy**, pogrupowane po tematach. Przyciski u góry filtrują rodzaj, a **„pokaż w notatce”** przenosi do miejsca, z którego pochodzi dany fragment.
- **Slajdy**: kliknięcie miniatury powiększa slajd (strzałki ← → przełączają, Delete usuwa). **Tekst** pokazuje cały tekst odczytany ze slajdów w jednym miejscu, z przyciskiem **Kopiuj wszystko**.
- **Generuj notatki / Generuj ponownie** tworzy notatki od nowa, np. po zmianie modelu AI.
- Ikony obok przycisku: folder wykładu, **eksport** (HTML w przeglądarce, PDF, fiszki do Anki, kopiowanie notatki jako Markdown) i **więcej** (zmiana nazwy, ponowna transkrypcja, usunięcie).
- **Notatka z pliku…** (na dole listy) otwiera „Nowa notatka → Z pliku”. Z pliku wideo aplikacja też wyciągnie slajdy.

## Odzyskiwanie po awarii
Jeśli aplikacja albo komputer wyłączą się w trakcie nagrywania, po ponownym uruchomieniu nagranie zostanie naprawione, a aplikacja zaproponuje dokończenie transkrypcji i notatek.

## Autostop
Gdy przez 10 minut nic nie słychać (czas zmienisz w Ustawieniach) albo zamkniesz aplikację z wykładem, pojawi się komunikat i po 60 s nagrywanie się zakończy. Możesz to anulować przyciskiem „Nagrywaj dalej”.

## Notatki i pytania na żywo
Gdy włączona jest opcja **„Notatki i pytania na żywo”** (w Opcjach przed nagraniem albo w Ustawieniach), AI pisze notatki **w trakcie wykładu**. Każdy zakończony fragment trafia do notatki po zmianie slajdu albo po kilku minutach mowy.
- W widoku nagrywania przełączasz się między **Transkrypcja | Notatki AI | Zapytaj**.
- **Zapytaj** działa już w trakcie wykładu. Źródłem są gotowe fragmenty notatek i transkrypcja ostatnich minut, a obowiązują te same zabezpieczenia przed zgadywaniem.
- W trakcie wykładu pracuje **lżejszy, szybszy model** (lokalnie Bielik 4.5B, w chmurze „Model szybki”), a po wykładzie **mocniejszy** (lokalnie Bielik 11B, w chmurze „Model dokładny”). Co dokładnie dzieje się po kliknięciu „Zakończ” – dopisanie reszty czy cała notatka od nowa – zależy od profilu (opis jest przy profilach w Ustawienia → Wydajność). Modele wybierzesz w Ustawienia → AI.
- Przy AI w chmurze notatki na żywo wymagają internetu. Gdy go zabraknie, wstrzymują się i wracają razem z internetem, a nagranie i transkrypcja idą dalej.
- Jeśli transkrypcja zacznie nie nadążać, wyłącz tę opcję albo wybierz Whisper `large-v3-turbo`.

## Przerwa w wykładzie: kontynuacja
W wykładzie w bibliotece kliknij ikonę **⊕ Kontynuuj nagrywanie** (albo „⋯ → Kontynuuj nagrywanie”). Druga część (i każda następna) dopisuje się do **tej samej notatki**, a czas biegnie dalej. Ta funkcja przydaje się też, gdy nagrywanie zostało przez przypadek przerwane.

## Zaznaczanie ważnych fragmentów
Podczas nagrywania kliknij **Zaznacz ważne** (Ctrl+M), gdy zaczyna się coś ważnego, i **Zakończ zaznaczanie**, gdy fragment się skończy. Zaznaczenie obejmuje też ~20 s wstecz. Rodzaje: *Ważne, Na egzamin, Ciekawe, Niejasne*. W notatce pojawi się sekcja **Zaznaczone fragmenty** z osobnym omówieniem każdego z nich. Te fragmenty dostają więcej fiszek i są częściej wybierane do egzaminu próbnego.

## Informacje o egzaminie
Aplikacja sama wyszukuje w wykładzie wzmianki typu „to będzie na egzaminie”, „na kolokwium”, „warto zapamiętać” i zbiera je w sekcji **Informacje o egzaminie i zaliczeniu** (każda z godziną).

## Odsłuchiwanie fragmentów
Przy punktach notatki i przy czasie każdej sekcji jest **ikona głośnika**. Kliknięcie odtwarza miejsce w nagraniu, w którym o tym mówiono. Jeśli temat pojawiał się w kilku miejscach, wyskoczy lista fragmentów z krótkimi opisami. W transkrypcji kliknięcie godziny odtwarza nagranie od tego momentu.

## Edycja notatek
Ikona **ołówka** otwiera edytor notatki. Przy ponownym generowaniu Twoja wersja zostaje zachowana jako kopia.

## Wzory
Wzory matematyczne są zapisywane w LaTeX i wyświetlane jako prawdziwe wzory w aplikacji, w eksporcie HTML i w PDF.

## Język wykładu
Domyślnie notatki, fiszki i podsumowanie powstają w języku wykładu: wykład po angielsku da notatki po angielsku. Język wykładu jest wykrywany automatycznie; możesz go też wybrać przed nagraniem. W polu **Język notatek** (Opcje przed nagraniem albo Ustawienia → Notatki AI) wybierzesz inny język – np. wykład po angielsku, notatki po polsku. Gotową notatkę przepiszesz na inny język przez **więcej (…) → Generuj ponownie w języku**.

## Słownik terminów przedmiotu
W bibliotece wybierz przedmiot w pasku bocznym i kliknij **Słownik terminów przedmiotu**. Wpisz nazwiska i terminy, które mają być dobrze rozpoznawane, np. „Lagrange, Jacobian, całka Riemanna”. Terminy ze slajdów dodają się same w trakcie wykładu.

## Zapytaj notatkę
W wykładzie otwórz kartę **Zapytaj** i wpisz pytanie, np. z zadania domowego. AI odpowiada **wyłącznie na podstawie tej notatki**:
- każda odpowiedź ma **dosłowny cytat** z notatki i odnośnik do fragmentu. Kliknięcie odnośnika przenosi do tego miejsca w notatce,
- aplikacja **sprawdza, czy cytat naprawdę jest w notatce**. Jeśli nie ma potwierdzenia, zamiast odpowiedzi zobaczysz „Nie potwierdzono w notatce”,
- jeśli w notatce czegoś nie ma, zobaczysz **„Brak w notatce”** i podpowiedź, które tematy są najbliżej,
- jeśli w odpowiedzi pojawią się liczby albo sformułowania spoza notatki, dostanie ona znacznik **„Częściowo”** z ostrzeżeniem.

## Spis treści i kategorie
AI łączy podobne tematy wykładu w **kategorie** (np. „Sumy całkowe”, „Twierdzenia”). Każda kategoria ma swój kolor: w spisie treści obok notatki, przy numerach tematów, w ściądze i w fiszkach. Spis pokazuje pełne tytuły tematów i godzinę; kliknięcie przewija notatkę. W starszych notatkach kategorie wyliczają się z tytułów.

## Zapytaj (Nauka)
Pytania do notatek **całego przedmiotu** albo wszystkich wykładów naraz, z tymi samymi zabezpieczeniami przed zgadywaniem. Każda odpowiedź ma cytat z odnośnikiem do konkretnego wykładu.

## Egzamin próbny (Nauka)
Wybierz zakres (cały przedmiot albo jeden wykład), liczbę i rodzaj pytań (A–D, prawda/fałsz, otwarte) oraz poziom. W polu **Twoje wskazówki** możesz napisać, jak ma wyglądać egzamin, np. „obejmuje wykłady 3–6”. Aplikacja uwzględnia też informacje o egzaminie z wykładów. Każde pytanie jest sprawdzane w notatkach, a pytania bez potwierdzenia są odrzucane. Pytania otwarte ocenia AI. Po teście zobaczysz wynik, listę błędów z odnośnikami do notatek i przycisk „Powtórz błędne”.

## Rozwiąż test (Nauka)
W zakładce Egzamin przełącz **Sprawdź się → Rozwiąż test**, wklej gotowy test (np. z poprzednich lat) albo wczytaj go z pliku i wybierz zakres notatek. Aplikacja pokaże rozpoznane pytania do poprawienia, a potem odpowie **wyłącznie na podstawie Twoich notatek**, z cytatem. Gdy odpowiedzi w notatkach nie ma, napisze **„nie wiem”**. Zgadywanie z wiedzy ogólnej jest domyślnie wyłączone; po włączeniu zgadnięte odpowiedzi mają znak zapytania (np. „4 = a?”). To narzędzie do powtórki, nie do użycia na egzaminie.

## Fiszki
Fiszki powstają **na życzenie**: włącz **„Zrób fiszki z tego wykładu”** przy nowej notatce albo kliknij **„Wygeneruj fiszki”** w widoku wykładu – AI zrobi je z gotowych notatek, bez ponownej transkrypcji.

Ekran fiszek ma dwa tryby:
- **Ucz się**: nauka z powtórkami,
- **Przeglądaj**: fiszki pogrupowane w **kategorie**.

Liczba fiszek zależy od długości wykładu (zamiast stu kilkudziesięciu przypadkowych), podobne pytania są usuwane, a każda fiszka należy do tematu i kategorii.

Fiszki działają jak powtórki w Anki. Gdy klikniesz „Umiem”, fiszka wróci za 1, potem 3, 7, 16… dni. Gdy klikniesz „Jeszcze nie”, wróci jeszcze dziś. Liczba przy „Fiszki” w pasku bocznym to fiszki **do powtórki dziś**.

Spacja pokazuje odpowiedź, **1** oznacza „Jeszcze nie”, **2** oznacza „Umiem” (tak jak na przyciskach), a **E** otwiera edycję karty. Fiszki, których jeszcze nie umiesz, wracają w tej samej rundzie.

---

## Ustawienia, które warto znać
| Ustawienie | Co robi |
|---|---|
| Model Whisper | `large-v3` jest najdokładniejszy. `large-v3-turbo` jest szybszy i prawie tak samo dobry. |
| Próg zmiany slajdu | Ile procent slajdu musi się zmienić, żeby był to nowy slajd. Gdy łapie za dużo, zwiększ wartość. Gdy gubi slajdy, zmniejsz ją. |
| Wygląd | Motyw (Zeszyt, Atrament, Akademia) i tryb: „Jak system”, Jasny albo Ciemny. |
| Autostop po ciszy | Po ilu minutach ciszy nagrywanie ma się samo zakończyć (0 = wyłączony). |
| Notatki na telefonie | Po każdej gotowej notatce zapisuje PDF w formacie telefonu w folderze Dysku Google, OneDrive albo iCloud. |
| Aktualizacje | Wersja z GitHuba: przycisk „Sprawdź aktualizacje”. Wersję ze Sklepu aktualizuje Microsoft Store. |
| Odinstaluj | Usuwa to, co aplikacja pobrała (modele, biblioteki, zapisane logowania). Notatki zostają. |
| AI | **Na tym komputerze** (domyślnie Bielik 11B – polski model; pobierzesz go przyciskiem „Pobierz”), **W chmurze** (dostawca, model dokładny i szybki, wysyłanie obrazów slajdów) albo **Ollama** (własne modele, np. `gemma3:12b`, `qwen3:14b`). Zobacz [AI na tym komputerze albo w chmurze](#ai-na-tym-komputerze-albo-w-chmurze). |
| Notatki po nagraniu | Wyłącz, jeśli wolisz generować notatki ręcznie, np. wieczorem. |

Gdzie są pliki: `Dokumenty\Wykłady\<data> <tytuł>\`, w folderze każdego wykładu: `audio.opus`, `transcript.jsonl`, `slides\`, `notes.md`, `notes.html`, `flashcards.json`.

---

## Gdy coś nie działa
- **Brak dźwięku z aplikacji (pasek stoi):** w *Ustawienia → Dźwięk* zmień „Przechwytywanie aplikacji” na inną opcję albo jako źródło dźwięku wybierz „Cały dźwięk systemowy”.
- **Transkrypcja jest wolna, „nie nadąża”:** w *Ustawienia → Transkrypcja* zobacz wiersz „Karta graficzna”. Jeśli karta nie działa, uruchom `Wykłady.exe --setup` (ponowne sprawdzenie i doinstalowanie bibliotek). Możesz też wybrać `large-v3-turbo`.
- **Okno daje czarne slajdy:** wybierz cały monitor zamiast okna.
- **Brak notatek:** zobacz baner na ekranie „Nowa notatka” albo stan wykładu w bibliotece – aplikacja pisze, czego brakuje, i daje przycisk naprawy:
  - *„AI na tym komputerze nie jest jeszcze pobrane”* → **Pobierz** (albo „Przełącz na chmurę”),
  - *„Silnik AI się nie uruchomił”* → zamknij inne duże programy i kliknij **Spróbuj ponownie**; jeśli to nie pomaga, przełącz się na chmurę,
  - *„AI w chmurze nie jest połączone z kontem”* / *„czeka na Twoją zgodę”* → **Otwórz ustawienia AI** i zaloguj się albo wklej klucz,
  - *„Brak internetu…”* → nagrywaj dalej; po powrocie sieci otwórz wykład i kliknij **Spróbuj ponownie**,
  - *„Limit planu ChatGPT został wykorzystany”* / *„Skończyły się środki…”* → poczekaj na odnowienie limitu, doładuj konto albo kliknij **Zmień AI**,
  - *Ollama:* sprawdź, czy jest uruchomiona (ikonka lamy w zasobniku systemowym) albo kliknij **Uruchom Ollamę**.
- Uruchom **`Wykłady.exe --debug`** (np. z wiersza poleceń albo skrótu z dopisanym `--debug`), żeby zobaczyć komunikaty w konsoli. Log znajdziesz też w *Ustawienia → Pomoc → Otwórz log*. Błąd zgłoś na GitHubie: [Issues](https://github.com/wikingowiec/Notatki-z-wykladow/issues) – dołącz opis, co robiłeś, i fragment logu (bez danych, których nie chcesz pokazywać).

> Pamiętaj o zasadach uczelni dotyczących nagrywania zajęć. Nagrania i notatki zachowaj do własnej nauki.
