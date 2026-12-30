# Furl

**Small archives in seconds.** Furl compresses as well as 7-Zip Ultra or better, in a fraction of the time. You get a Windows app with a right-click menu, and a command line tool for Windows and Linux. It also opens ZIP, 7z, RAR, TAR and many other archives.

**[Download Furl](https://github.com/rockenrooster/Furl/releases/latest)**: `Furl-Setup.exe` installs it, the ZIP file runs without installing. Linux packages are available for x86-64 and ARM64.

![An archive in Furl](docs/images/archive.png)

## How does it compare?

<!-- evidence: graph-overview -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/overview-dark.svg">
  <img alt="What becomes of 1 GB. Furl Fast: size 257 MB, time to pack 1.55 s, time to unpack 1.52 s; Furl Balanced: size 220 MB, time to pack 3.37 s, time to unpack 2.61 s; Furl Maximum: size 197 MB, time to pack 9.42 s, time to unpack 3.65 s; Furl Ultra: size 172 MB, time to pack 14.4 s, time to unpack 10.5 s; zstd: size 326 MB, time to pack 2.44 s, time to unpack 3.11 s; 7-Zip: size 244 MB, time to pack 103 s, time to unpack 10.6 s; 7-Zip Ultra: size 235 MB, time to pack 145 s, time to unpack 11.6 s" src="docs/images/overview-light.svg">
</picture>
<!-- end -->

<!-- evidence: levels -->
- **Balanced** (default): 7 % smaller than 7-Zip Ultra. Packs 43x faster and unpacks 4x faster.
- **Maximum:** 16 % smaller than 7-Zip Ultra. Packs 15x faster.
- **Fast:** 21 % smaller than zstd, and faster both ways.
- **Ultra** (optional): 27 % smaller than 7-Zip Ultra, but slower, also to unpack.
<!-- end -->

**The savings depend on your files:**

<!-- evidence: graph-kinds -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/kinds-dark.svg">
  <img alt="Smaller or larger than 7-Zip Ultra? Packages, packed files: Balanced −18 %; Office files, PDF, mail: Balanced −11 %; Sound: Balanced −10 %; Photographs and pictures: Balanced −7 %; Other text (JSON, XML, logs): Balanced −6 %; Databases, science, maps: Balanced −6 %; Games and 3D: Balanced −6 %; Source code: Balanced −4 %; Windows and Linux programs: Balanced +1 %; Fonts and translations: Balanced +4 %; Video: Balanced +6 %; Programs for ARM, Java, web: Balanced +7 %" src="docs/images/kinds-light.svg">
</picture>
<!-- end -->

See [all results](docs/BENCHMARKS.md), good and bad, and how to run them yourself.

## Limitations

- **Only Furl opens `.furl` files,** and it's young: version 1.0 came out in December 2026. Keep the originals of anything you can't afford to lose. To share with people who don't have Furl, create a ZIP or a self-extracting archive.
- **It uses more memory than zstd:** a few hundred MB, and several GB for very large folders.
- **It's built for multi-core CPUs.** With one or two cores, zstd is much faster.

## Features

- **Versions:** keep the history of a folder in one archive, like a backup. Only changes take up time and space, and you can open any version.
- **Recompression:** packages, documents and pictures get smaller even though they're already compressed. You get the exact same files back.
- **Self-extracting archives** for people who don't have Furl.
- **Password protection** with AES-256, including file names.
- **Recovery:** if an archive is damaged, Furl extracts as many files as possible and lists the rest.

| | | |
|---|---|---|
| ![A new archive](docs/images/create.png) | ![The versions in an archive](docs/images/versions.png) | ![Unfurling](docs/images/unfurling.png) |

The [user guide](docs/GUIDE.md) covers all of this.

## Command line

```
furl a photos.furl D:\Photos         create an archive
furl x photos.furl -o D:\Restored    extract it
furl l photos.furl                   list what's inside
furl t photos.furl                   test it
furl s work.furl D:\Work             save a new version of a folder
```

`-1` to `-4` set the compression level and `-p` sets a password. Run `furl` to see everything else.

## Requirements

Windows 10 or 11, or Linux, and a CPU with AVX2 and BMI2 (Intel since 2013, AMD since 2015). On Linux, ARM64 works too.

## Learn more

- [User guide](docs/GUIDE.md): the app, the right-click menu, versions, other archive types, limits
- [How Furl works](docs/HOW-IT-WORKS.md), in plain words
- [Benchmarks](docs/BENCHMARKS.md) · [Is it safe?](docs/SAFETY.md) · [Changelog](CHANGELOG.md) · [Roadmap](docs/ROADMAP.md)
- For developers: [development guide](docs/DEVELOPMENT.md) · [file format](docs/FORMAT.md) · [contributing](CONTRIBUTING.md)

Does Furl compress something badly, or did something go wrong? Please [open an issue](https://github.com/rockenrooster/Furl/issues), it really helps.

Furl is free under the [MIT License](LICENSE). See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) for third-party code.
