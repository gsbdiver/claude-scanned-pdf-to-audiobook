# Scanned PDF to audiobook

A Claude skill that turns a scanned book or document into a clean e-book you can listen to, and into a recorded audiobook if you want one. It is made for scans that ordinary converters get wrong: old typescripts, archive files, faint copies, books that exist only as pictures of pages.

What makes it different: every page is checked against its picture, the finished text gets a measured accuracy grade, and a second program listens to the recording and compares it with the text. What is good on a page and bad for the ear is changed for listening. Footnote numbers, stamps and page headers are left out. Tables, maps and charts become a sentence or two.

## What it has done

All 49 volumes of the Pentagon Papers, as released by the National Archives in 2011: 8,292 scanned pages, 2.6 million words, 317 hours of audio. Blind audits of 734 pages (256,762 words) found no word that differed from the page. The first conversions of the same scans, made with text recognition and a spelling check, had a median of 41 wrong words in every 1,000.

The result is free to read and listen to on the Internet Archive: [The Pentagon Papers, proofread text and audiobooks](https://archive.org/details/pentagon-papers-proofread-text-and-audiobooks).

## What to expect

- **It takes time and tokens.** The careful route uses about 23,000 tokens a page, so a 300-page book needs about 7 million. With an Anthropic API key, two independent readings of every page cost 6 to 7 cents a page in December 2026. There is a fast route for rough conversions.
- **The audits were done by a second AI reader, not by a person.** They missed two lost tables and about 40 typing slips, which a later search of the finished texts found.
- **Where it is proven.** The whole way from scan to sound: American typescripts of the 1940s to 1960s. The narration was also tried on the text of twelve ordinary books, and the scan side on two old printed pages. A newspaper has to be cut into its columns first. Handwriting, Fraktur, mathematics and languages other than English have not been tried.
- **When you do not need it.** If you already have an e-book, or a PDF whose text is clean, simpler free tools will do, for example [ebook2audiobook](https://github.com/DrewThomasson/ebook2audiobook), [abogen](https://github.com/denizsafak/abogen) or [audiblez](https://github.com/santinic/audiblez).

## Install

**Claude (web or desktop app):** download [`pdf-to-tts-epub.zip`](https://github.com/gsbdiver/claude-scanned-pdf-to-audiobook/raw/main/pdf-to-tts-epub.zip). In Claude, click Plugins in the sidebar, then Add > Upload plugin, and choose the zip. If your sidebar shows Customize instead: Customize > Skills > + > Create skill > Upload a skill. Make sure the skill is turned on. Skills need code execution turned on; on Team and Enterprise plans an owner controls that setting.

**Claude Code:** copy the `pdf-to-tts-epub` folder into `~/.claude/skills/`.

For a recorded audiobook the skill also needs two free speech models (about 1 GB together). `references/narration.md` says where they come from and how to install them. A recent MacBook speaks nearly five times as fast as real time, a small cloud workspace about twice as fast.

## Start

Use the strongest model your plan offers. Attach the scan, then paste:

> Use the pdf-to-tts-epub skill on this scan. First do three typical pages, show me the result beside the pictures, and tell me what the whole document will take. Wait for my yes before you go on.

## Ground rules

- Convert only what you have the right to copy.
- The picture of the page is the authority. The skill never completes a text from memory, and it flags what it cannot read.
- Ask for the measured grade and the size of the sample, and listen to a few minutes before you trust ten hours.

## Credits

The voice is [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), run with [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) and [misaki](https://github.com/hexgrad/misaki). The listener is NVIDIA's Parakeet, run with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx). The pages are read with [Tesseract](https://github.com/tesseract-ocr/tesseract) and Poppler. The checks lean on spaCy, RapidFuzz and the CMU Pronouncing Dictionary. None of these is part of this repository; each comes under its own license.

## About

Made by Jason Holloway, CFO at Burkland Associates and [Claude Certified Architect - Professional](https://www.credly.com/badges/f3802401-68a9-4f5a-850b-b4cbb4ba4102/public_url). For help bringing Claude into your company's finance and operations work, reach him on [LinkedIn](https://www.linkedin.com/in/jason-s-holloway/).

Shared as it is, without support. Free to use, change and share under the [MIT license](LICENSE); please keep the credit.

Not made or endorsed by Anthropic or the National Archives. Version 5.1, December 2026.
