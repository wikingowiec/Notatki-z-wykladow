# Ikony dostawców AI

Tu wgraj oficjalne ikony – aplikacja sama je pokaże na liście dostawców (instalator i Ustawienia → AI).
Bez pliku widać neutralny kafelek z pierwszą literą nazwy, więc żaden plik nie jest obowiązkowy.

| Dostawca | Plik | Wersja na ciemne tło (opcjonalnie) |
|---|---|---|
| ChatGPT | `chatgpt.svg` albo `.png` | `chatgpt-dark.svg` albo `.png` |
| OpenRouter | `openrouter.svg` albo `.png` | `openrouter-dark.svg` albo `.png` |
| OpenAI (klucz API) | `openai.svg` albo `.png` | `openai-dark.svg` albo `.png` |
| Claude (Anthropic) | `anthropic.svg` albo `.png` | `anthropic-dark.svg` albo `.png` |
| Google Gemini | `gemini.svg` albo `.png` | `gemini-dark.svg` albo `.png` |
| Własny adres | `custom.svg` albo `.png` | `custom-dark.svg` albo `.png` |

- **Format:** SVG albo PNG 64×64 z przezroczystym tłem, najlepiej kwadratowy. Gdy są oba, wygrywa SVG. Nazwy małymi literami.
- **`-dark` to jasny znak na ciemne tło.** Gdy go nie ma, aplikacja użyje zwykłego pliku; prawie czarny znak dostanie
  wtedy białą podkładkę.
- **Skąd:** tylko z oficjalnych stron z materiałami marki danej firmy. Stosuj je zgodnie z jej wytycznymi (kolory,
  odstępy, zakaz przeróbek) i sprawdź, czy pozwalają na użycie w aplikacji.
- **Przycisk „Continue with ChatGPT”:** wytyczne OpenAI wymagają przy nim logo OpenAI. Przycisk bierze je z tych samych
  plików, ale jest czarny w jasnym motywie i biały w ciemnym – dlatego wgraj **oba**: `chatgpt.svg` (ciemny znak)
  i `chatgpt-dark.svg` (jasny znak). Starsze nazwy `icons/chatgpt.svg` i `icons/chatgpt-white.svg` też działają.

Po podmianie plików uruchom aplikację ponownie.
