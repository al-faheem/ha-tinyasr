# TinyASR

## Setup

1. Start the app.
2. Open **Settings → Devices & services** and add the discovered **TinyASR** device.
3. Open **Settings → Voice assistants**, choose an assistant and set **Speech-to-text** to **tinyasr**.

If nothing is discovered, add the **Wyoming Protocol** integration by hand. The host is the **Hostname** shown on the app's information page and the port is `10320`.

## Options

Restart the app after changing an option.

An explicit Wyoming language always takes priority. If a client omits the language,
a single supported preload becomes the default. With no valid selection or multiple
preloads, the server keeps its previous Arabic fallback. This does not detect speech
language automatically.

| Option | Default | Meaning |
|---|---|---|
| `preload` | `en` | Languages downloaded and loaded when the app starts, so the first command is fast. |
| `threads` | `3` | CPU threads used while recognizing (1–4). |
| `beam` | `4` | How many alternatives are compared (1–8). `1` is fastest; higher can be slightly more accurate. |
| `log_text` | `false` | Write the recognized text to the app log. Turn this on only while testing, because the log then contains what was said. |

Languages that are not preloaded still work. The first time one is used, its model (about 35 MB) is downloaded, which takes a second or two on a fast connection.

Loaded models stay in memory until the app restarts, using about 50 MB or more each. Downloaded models are stored in the app's data folder and left out of backups.

## Languages

| Language | Code | Language | Code | Language | Code |
|---|---|---|---|---|---|
| Afrikaans | `af` | Greek | `el` | Odia | `or` |
| Albanian | `sq` | Gujarati | `gu` | Persian | `fa` |
| Amharic | `am` | Hebrew | `he` | Polish | `pl` |
| Arabic | `ar` | Hindi | `hi` | Portuguese | `pt` |
| Armenian | `hy` | Hungarian | `hu` | Punjabi | `pa` |
| Assamese | `as` | Icelandic | `is` | Romanian | `ro` |
| Azerbaijani | `az` | Indonesian | `id` | Russian | `ru` |
| Bashkir | `ba` | Italian | `it` | Serbian | `sr` |
| Belarusian | `be` | Japanese | `ja` | Sinhala | `si` |
| Bengali | `bn` | Kannada | `kn` | Slovak | `sk` |
| Bosnian | `bs` | Kazakh | `kk` | Slovenian | `sl` |
| Bulgarian | `bg` | Khmer | `km` | Spanish | `es` |
| Burmese | `my` | Korean | `ko` | Swedish | `sv` |
| Cantonese | `yue` | Kurdish (Kurmanji) | `ku` | Tajik | `tg` |
| Chinese (Simplified) | `zh-Hans` | Kurdish (Sorani) | `ckb` | Tamil | `ta` |
| Chinese (Traditional) | `zh-Hant` | Kyrgyz | `ky` | Tatar | `tt` |
| Croatian | `hr` | Lao | `lo` | Telugu | `te` |
| Czech | `cs` | Latvian | `lv` | Thai | `th` |
| Danish | `da` | Lithuanian | `lt` | Turkish | `tr` |
| Dutch | `nl` | Macedonian | `mk` | Turkmen | `tk` |
| English | `en` | Malay | `ms` | Ukrainian | `uk` |
| Estonian | `et` | Malayalam | `ml` | Urdu | `ur` |
| Finnish | `fi` | Marathi | `mr` | Uzbek | `uz` |
| French | `fr` | Mongolian | `mn` | Vietnamese | `vi` |
| Georgian | `ka` | Norwegian Bokmål | `nb` |  |  |
| German | `de` | Norwegian Nynorsk | `nn` |  |  |

These languages share a model, so loading one loads the others:

- Afrikaans, Danish, Dutch, Icelandic, Norwegian Bokmål, Norwegian Nynorsk, Swedish
- Albanian, Romanian
- Armenian, Georgian
- Assamese, Gujarati, Odia, Punjabi, Sinhala
- Azerbaijani, Turkish
- Bashkir, Tatar
- Bosnian, Bulgarian, Croatian, Macedonian, Serbian, Slovenian
- Chinese (Simplified), Chinese (Traditional)
- Czech, Polish, Slovak
- English, Russian, Ukrainian
- Estonian, Finnish, Hungarian
- French, German
- Hindi, Marathi, Urdu
- Indonesian, Malay
- Italian, Portuguese, Spanish
- Kannada, Malayalam, Tamil, Telugu
- Kazakh, Kyrgyz
- Kurdish (Kurmanji), Kurdish (Sorani)
- Lao, Thai
- Latvian, Lithuanian

### Variants

- **Arabic:** the region selects a dialect setting. Jordan, Lebanon, Palestine and Syria use Levantine; the Gulf states use Gulf Arabic; Algeria, Egypt, Iraq, Libya, Mauritania, Morocco, Sudan, Tunisia and Yemen each have their own. Plain `ar` is general Arabic.
- **Chinese:** Simplified (`zh-Hans`, `zh-CN`) or Traditional (`zh-Hant`, `zh-TW`) characters.
- **Japanese:** `ja`, or only hiragana (`ja-Hira`) or katakana (`ja-Kana`).
- **Serbian:** `sr` or `sr-Latn`.
- **Uzbek:** `uz` (Latin) or `uz-Cyrl`.

A region without its own setting uses the plain language, so `de-AT` works as `de`.

## Using it from another machine

The Wyoming port is not published by default. To use the app from outside Home Assistant, set a host port for `10320/tcp` in the app's network settings. The protocol has no password, so do this only on a network you trust.

## Troubleshooting

- **A language is missing in Home Assistant after an update:** reload the TinyASR entry under **Settings → Devices & services → Wyoming Protocol**.
- **"Recognition failed" in the log:** the model could not be downloaded or loaded. Check the internet connection and the lines above it; the app tries again on the next request.
- **The first command in a language is slow:** add that language to `preload`.
- **The text is wrong:** turn on `log_text`, repeat the command and compare. Also check that the assistant is set to the language you speak.
