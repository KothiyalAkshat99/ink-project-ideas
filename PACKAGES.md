# Packages each card needs

Taken from each card's `.card.yaml`. A package is listed under the session that first needs it.

**Nothing listed:** `asof`, `bandwidth`, `cfrwatch`, `chromqc`, `embedded-relational-database`, `faultrep`, `furnaced`, `inkrail`, `labelspool`, `lockstep`, `stationrun`, `tslog`

## `accumulate`

Rust stable (2021 edition)

- **s1:** geo 0.29.3, geojson 0.24.1, csv 1.3.1, serde 1.0.215 (derive), serde_json 1.0.133, clap 4.5.21 (derive)
- **s5:** rstar 0.12.2

## `adjusterdesk`

Go 1.23

- **s1:** github.com/spf13/cobra v1.8.1 (+ github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0), modernc.org/sqlite v1.34.4 (+ modernc.org/libc v1.55.3, modernc.org/mathutil v1.6.0, modernc.org/memory v1.8.0, github.com/dustin/go-humanize v1.0.1, github.com/google/uuid v1.6.0, github.com/mattn/go-isatty v0.0.20, github.com/ncruces/go-strftime v0.1.9, github.com/remyoudompheng/bigfft v0.0.0-20230129092748-24d4a6f8daec, golang.org/x/sys v0.22.0)
- **s2:** gopkg.in/yaml.v3 v3.0.1, github.com/charmbracelet/bubbletea v1.3.4 (+ its go.sum closure: charmbracelet/x/ansi, x/term, muesli/termenv, erikgeiser/coninput, lucasb-eyer/go-colorful, mattn/go-runewidth, rivo/uniseg), github.com/charmbracelet/lipgloss v1.1.0, github.com/charmbracelet/bubbles v0.20.0

## `adtrack`

C# 12 / .NET 8

- **s1:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, coverlet.collector 6.0.2
- **s2:** YamlDotNet 16.2.1
- **s4:** Spectre.Console 0.49.1
- **s9:** Microsoft.Data.Sqlite 8.0.11, Microsoft.Data.Sqlite.Core 8.0.11, SQLitePCLRaw.bundle_e_sqlite3 2.1.10, SQLitePCLRaw.core 2.1.10, SQLitePCLRaw.lib.e_sqlite3 2.1.10, SQLitePCLRaw.provider.e_sqlite3 2.1.10

## `analyzerlink`

TypeScript 5.6 on Node 22

- **s1:** typescript@5.6.3, @types/node@22.10.1

## `articulate`

Rust

- **s1:** cargo: csv 1.3.1, serde 1.0.215 (features derive; serde_derive 1.0.215), serde_json 1.0.133, proptest 1.5.0 (dev-dependency)

## `asrun`

TypeScript 5.6 on Node.js 22

- **s1:** npm: typescript@5.6.3, @types/node@22.10.2 (pulls undici-types@6.20.0)

## `assetbook`

Python 3.12

- **s1:** pip: pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.1

## `audio-dsp-language-and-compiler`

C++

- **s1:** CLI11, doctest, nlohmann-json
- **s3:** system c++ at runtime
- **s5:** SDL2 (system), Dear ImGui

## `bayrelay`

Rust 1.100.1 (edition 2024)

- **s1:** tokio =1.47.1 (features rt-multi-thread, net, io-util, sync, time, signal, fs, macros), tokio-util =0.7.16 (feature codec), bytes =1.10.1, crc32fast =1.5.0, lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)
- **s4:** serde =1.0.219 (feature derive), toml =0.9.5
- **s6:** sha2 =0.10.9

## `bdxintake`

C# 12 / .NET 8 SDK

- **s1:** nuget: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1
- **s2:** nuget: ExcelDataReader 3.7.0, System.Text.Encoding.CodePages 8.0.0
- **s4:** nuget: Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.6), Spectre.Console 0.49.1

## `blockplan`

Java 21

- **s1:** maven: info.picocli:picocli:4.7.6, org.junit.jupiter:junit-jupiter:5.11.3 (test; pulls junit-jupiter-api/-engine/-params 5.11.3, junit-platform-commons/-engine 1.11.3, opentest4j 1.3.0, apiguardian-api 1.1.2); maven_plugins: org.apache.maven.plugins:maven-clean-plugin:3.4.0, org.apache.maven.plugins:maven-resources-plugin:3.3.1, org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.surefire:surefire-junit-platform:3.5.2, org.junit.platform:junit-platform-launcher:1.11.3, org.apache.maven.plugins:maven-jar-plugin:3.4.2, org.apache.maven.plugins:maven-shade-plugin:3.6.0, org.apache.maven.plugins:maven-install-plugin:3.1.3
- **s4:** maven: com.googlecode.lanterna:lanterna:3.1.2
- **s5:** maven: com.fasterxml.jackson.core:jackson-databind:2.18.2, com.fasterxml.jackson.core:jackson-core:2.18.2, com.fasterxml.jackson.core:jackson-annotations:2.18.2
- **s10:** maven: org.ojalgo:ojalgo:54.0.0
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `blueroom`

Rust

- **s1:** cargo: serde 1.0.215 (features derive; serde_derive 1.0.215), serde_json 1.0.133
- **s7:** cargo: ratatui 0.29.0 (default crossterm backend: crossterm 0.28.1)

## `breakdesk`

Java 21

- **s1:** info.picocli:picocli:4.7.6, org.apache.commons:commons-csv:1.12.0, commons-io:commons-io:2.17.0 (commons-csv dependency), commons-codec:commons-codec:1.17.1 (commons-csv dependency), org.junit.jupiter:junit-jupiter:5.11.3 (test; pulls junit-jupiter-api/-params/-engine 5.11.3, junit-platform-commons/-engine 1.11.3, opentest4j 1.3.0, apiguardian-api 1.1.2), org.junit.platform:junit-platform-launcher:1.11.3 (surefire provider), org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.plugins:maven-jar-plugin:3.4.2, org.apache.maven.plugins:maven-shade-plugin:3.6.0, org.apache.maven.plugins:maven-resources-plugin:3.3.1, org.apache.maven.plugins:maven-clean-plugin:3.4.0, org.apache.maven.plugins:maven-install-plugin:3.1.3
- **s5:** com.googlecode.lanterna:lanterna:3.1.2, com.fasterxml.jackson.core:jackson-databind:2.18.2 (+ jackson-core 2.18.2, jackson-annotations 2.18.2)
- **s6:** com.fasterxml.jackson.dataformat:jackson-dataformat-yaml:2.18.2, org.yaml:snakeyaml:2.3
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `caadjust`

Kotlin 2.0.21 on Temurin JDK 21 (Maven 3

- **s1:** maven: org.jetbrains.kotlin:kotlin-stdlib:2.0.21, com.github.ajalt.clikt:clikt-jvm:5.0.1, org.apache.commons:commons-csv:1.12.0, com.h2database:h2:2.3.232, org.jetbrains.kotlin:kotlin-test-junit5:2.0.21 (test), org.junit.jupiter:junit-jupiter:5.11.3 (test), + their transitive dependencies (dependency:go-offline); maven_plugins: org.jetbrains.kotlin:kotlin-maven-plugin:2.0.21, org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-resources-plugin:3.3.1, org.apache.maven.plugins:maven-jar-plugin:3.4.2, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.plugins:maven-shade-plugin:3.6.0, org.apache.maven.plugins:maven-install-plugin:3.1.3, org.apache.maven.plugins:maven-clean-plugin:3.4.0
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `cdledger`

F# 8 on .NET 8 SDK

- **s1:** nuget: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400

## `clicktrack`

Rust 1.100 (stable)

- **s4:** rustfft 6.2.0, num-complex 0.4.6, num-traits 0.2.19, num-integer 0.1.46, primal-check 0.3.4, strength_reduce 0.2.4, transpose 0.2.3, autocfg 1.4.0

## `clockwatch`

Go 1.23 (modules vendored

- **s2:** go: go.etcd.io/bbolt v1.3.11, golang.org/x/sys v0.26.0
- **s5:** go: github.com/BurntSushi/toml v1.4.0

## `collateralloc`

Java 21

- **s1:** maven: info.picocli:picocli:4.7.6, org.apache.commons:commons-csv:1.12.0, org.junit.jupiter:junit-jupiter:5.11.3 (test), + their transitive dependencies (dependency:go-offline); maven_plugins: org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-resources-plugin:3.3.1, org.apache.maven.plugins:maven-jar-plugin:3.4.2, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.plugins:maven-shade-plugin:3.6.0, org.apache.maven.plugins:maven-install-plugin:3.1.3, org.apache.maven.plugins:maven-clean-plugin:3.4.0
- **s3:** maven: com.googlecode.lanterna:lanterna:3.1.2
- **s6:** maven: org.ojalgo:ojalgo:53.3.0
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `cookhouse`

C++20 (g++ 13)

- **s1:** doctest 2.4.11 (single header, third_party/), stb_image 2.30 (single header, public domain / MIT, third_party/), picosha2 1.0.1 (single header, MIT, third_party/)

## `credledger`

C# 12 on .NET 8 SDK

- **s1:** nuget: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1

## `cuelite`

C11 (can run now, see README)

- **s1:** vendored: Lua 5.4.7 source in third_party/lua-5.4.7 (staged as a fixture)

## `dxf2assets`

C# 12

- **s1:** nuget: NetTopologySuite==2.5.0, NetTopologySuite.Features==2.2.0, NetTopologySuite.IO.GeoJSON4STJ==4.0.0, System.Text.Json==6.0.3, System.Memory==4.5.4, xunit==2.9.2, xunit.runner.visualstudio==2.8.2, Microsoft.NET.Test.Sdk==17.11.1, Microsoft.TestPlatform.TestHost==17.11.1, Microsoft.CodeCoverage==17.11.1

## `edigate`

Java 21

- **s1:** info.picocli:picocli:4.7.6, org.junit.jupiter:junit-jupiter:5.11.3, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-jar-plugin:3.4.2
- **s3:** org.yaml:snakeyaml:2.3
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `fatrescue`

C11

- **s1:** greatest (vendored header)
- **s6:** sqlite3 (system, pkg-config)
- **s9:** libjpeg, libpng

## `fieldbook`

Rust 1.100 stable

- **s1:** serde, serde_json
- **s2:** sha2
- **s4:** unicode-normalization

## `fixturegen`

F# 8 on .NET 8 SDK

- **s1:** nuget: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400

## `flamediff`

Rust 1.100

- **s2:** gimli 0.31.1 (default-features = false, features read, std)

## `flipboot`

C11 (can run now, see README)

- **s1:** vendored: Monocypher 4.0.2 source (vendor/monocypher-4.0.2/, staged as a fixture)

## `floodcore`

Rust 1.100 stable


- **System packages:** gcc, python3

## `fwpack`

Rust 1.100

- **s1:** clap, thiserror, anyhow, serde, csv, serde_json
- **s3:** object
- **s5:** rusqlite (bundled), quick-xml
- **s9:** toml

## `gcodels`

Rust 1.100.1 (edition 2024)

- **s1:** lsp-server =0.7.8, lsp-types =0.97.0, serde_json =1.0.140, tempfile =3.21.0 (dev-dependency)
- **s7:** encoding_rs =0.8.35

## `geezeval`

Python 3.12 (venv

- **s1:** pytest==8.3.4 (+ iniconfig 2.0.0, packaging 24.2, pluggy 1.5.0)
- **s7:** Pillow==11.0.0

## `gpreflight`

C++ (can run now, see README)

- **s1:** Catch2 3.7.1 (extras/catch_amalgamated.hpp + .cpp, BSL-1.0; vendored in third_party/catch2/ before s1)
- **s2:** toml++ 3.4.0 (toml.hpp single header, MIT; vendored in third_party/tomlplusplus/ before s2)

## `grainsettle`

Kotlin 2.0.21 on Temurin JDK 21

- **s1:** maven: org.jetbrains.kotlin:kotlin-stdlib:2.0.21, com.github.ajalt.clikt:clikt-jvm:5.0.1, org.apache.commons:commons-csv:1.12.0, org.jetbrains.kotlin:kotlin-test-junit5:2.0.21 (test), org.junit.jupiter:junit-jupiter:5.11.3 (test), + their transitive dependencies (dependency:go-offline); maven_plugins: org.jetbrains.kotlin:kotlin-maven-plugin:2.0.21, org.apache.maven.plugins:maven-surefire-plugin:3.5.2, org.apache.maven.plugins:maven-shade-plugin:3.6.0, org.apache.maven.plugins:maven-jar-plugin:3.4.2, org.apache.maven.plugins:maven-resources-plugin:3.3.1, org.apache.maven.plugins:maven-compiler-plugin:3.13.0, org.apache.maven.plugins:maven-clean-plugin:3.4.0, org.apache.maven.plugins:maven-install-plugin:3.1.3
- **s6:** maven: org.xerial:sqlite-jdbc:3.47.1.0
- **System packages:** temurin-21-jdk (or openjdk-21-jdk-headless; a user-space Temurin 21 tarball is fine), maven 3.9.9 (user-space tarball is fine)

## `harvestsim`

C# 12 / .NET 8

- **s1:** nuget: Spectre.Console@0.49.1, Spectre.Console.Cli@0.49.1, xunit@2.9.2, xunit.runner.visualstudio@2.8.2, Microsoft.NET.Test.Sdk@17.11.1
- **s3:** nuget: CsvHelper@33.0.1
- **s10:** nuget: Spectre.Console.Testing@0.49.1

## `hivecell`

Rust 1.100.1

- **s1:** heapless =0.8.0, lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)

## `i18nmod`

TypeScript 5.6 on Node.js 24

- **s1:** npm: typescript@5.6.3, npm: @types/node@22.10.2 (pulls undici-types@6.20.0)

## `invoicer`

C# 12 / .NET 8

- **s1:** Spectre.Console 0.50, Spectre.Console.Cli 0.50, CsvHelper 33, xunit 2.9 set
- **s7:** Spectre.Console.Testing 0.50
- **s9:** EF Core Sqlite 8.0.34, EF Core Design 8.0.34, dotnet-ef 8.0.34

## `ipdrift`

Rust

- **s1:** clap 4.5.21 (features derive), serde 1.0.215, serde_derive 1.0.215, serde_json 1.0.133, csv 1.3.1, anyhow 1.0.93, chrono 0.4.38 (default-features false, features std)
- **s5:** proptest 1.5.0 (dev-dependency)
- **s6:** toml 0.8.19
- **s7:** rusqlite 0.32.1 (features bundled)

## `kpiforge`

Python 3.12

- **s1:** lxml==5.3.0, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.2, tzdata==2024.2
- **s3:** numpy==2.1.3
- **s8:** pyarrow==18.1.0

## `labelforge`

Go 1.27

- **s1:** cobra, golang.org/x/text, gopkg.in/yaml.v3
- **s7:** go.etcd.io/bbolt

## `ladder`

Rust 1.100.1

- **s1:** lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)
- **s6:** sha2 =0.10.9

## `lexpress`

Rust 1.100.1 (edition 2024)

- **s1:** quick-xml =0.37.5, crc32fast =1.5.0, miniz_oxide =0.8.9, lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)
- **s3:** wasmtime =33.0.0 (default-features = false, features = ["cranelift", "runtime", "cache"])

## `linkpath`

Rust stable (1.100)

- **s1:** clap 4.5.23 (features derive; vendored before s1), csv 1.3.1, serde 1.0.215 (features derive), anyhow 1.0.94
- **s2:** toml 0.8.19 (tester adds to Cargo.toml and re-vendors)
- **s8:** rayon 1.10.0 (tester adds and re-vendors)

## `lottrace`

Go 1.23

- **s1:** github.com/spf13/cobra v1.8.1 (+ github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0), modernc.org/sqlite v1.34.4 (+ its go.sum closure: modernc.org/libc, mathutil, memory, dustin/go-humanize, google/uuid, mattn/go-isatty, ncruces/go-strftime, remyoudompheng/bigfft, golang.org/x/sys)

## `mboxer`

Go 1.27

- **s1:** spf13/cobra 1.9, golang.org/x/text
- **s2:** mattn/go-sqlite3 1.14

## `metervee`

Go 1.23

- **s1:** modernc.org/sqlite v1.34.4 (+ modernc.org/libc v1.55.3, modernc.org/mathutil v1.6.0, modernc.org/memory v1.8.0, github.com/dustin/go-humanize v1.0.1, github.com/google/uuid v1.6.0, github.com/mattn/go-isatty v0.0.20, github.com/ncruces/go-strftime v0.1.9, github.com/remyoudompheng/bigfft v0.0.0-20230129092748-24d4a6f8daec, golang.org/x/sys v0.22.0)
- **s6:** github.com/BurntSushi/toml v1.4.0

## `msqueue`

Python 3.12

- **s1:** pip: pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.1
- **s8:** pip: hypothesis==6.115.0, attrs==24.2.0, sortedcontainers==2.4.0

## `nettingrun`

C# 12 / .NET 8

- **s1:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, coverlet.collector 6.0.2
- **s7:** Microsoft.Data.Sqlite 8.0.11, Microsoft.Data.Sqlite.Core 8.0.11, SQLitePCLRaw.bundle_e_sqlite3 2.1.10, SQLitePCLRaw.core 2.1.10, SQLitePCLRaw.lib.e_sqlite3 2.1.10, SQLitePCLRaw.provider.e_sqlite3 2.1.10

## `ossreturn`

TypeScript 5.6 on Node.js 22

- **s1:** npm: typescript@5.6.3, @types/node@22.10.2 (pulls undici-types@6.20.0), decimal.js@10.4.3

## `otsift`

Rust 1.100 stable

- **s1:** chrono 0.4.38 (default-features = false, features = [std]), num-traits 0.2.19, autocfg 1.3.0 (build)
- **s8:** serde 1.0.210 (derive), serde_derive 1.0.210, serde_json 1.0.128, itoa 1.0.11, ryu 1.0.18, memchr 2.7.4, proc-macro2 1.0.86, quote 1.0.37, syn 2.0.77, unicode-ident 1.0.13

## `overs`

TypeScript 5.8 / Node 24

- **s1:** npm: typescript 5.8.3 (dev), @types/node 24.0.10 (dev; pulls undici-types 7.8.0)

## `pactd`

Python 3.12

- **s1-s10:** PyYAML==6.0.2, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.2

## `passplan`

Rust 1.100 stable

- **s1:** chrono 0.4.38 (default-features = false, features = [std]), num-traits 0.2.19, autocfg 1.3.0 (build)
- **s2:** serde 1.0.210 (derive), serde_derive 1.0.210, serde_json 1.0.128, itoa 1.0.11, ryu 1.0.18, memchr 2.7.4, proc-macro2 1.0.86, quote 1.0.37, syn 2.0.77, unicode-ident 1.0.13
- **s5:** ratatui 0.28.1, crossterm 0.28.1, plus their transitive set as cargo vendor resolves it (about 45 crates, Cargo.lock committed)

## `pciplan`

C++20

- **s1:** vendored: pugixml 1.14 from https://github.com/zeux/pugixml/releases/download/v1.14/pugixml-1.14.tar.gz (sha256 2f10e276870c64b1db6809050a75e11a897a8d7456c4be5c6b2e35a11168a015, MIT), doctest 2.4.11 doctest.h from https://raw.githubusercontent.com/doctest/doctest/v2.4.11/doctest/doctest.h (sha256 44faa038e9c3f9728efbda143748d01124ea0a27f4bf78f35a15d8fab2e039fb, MIT)

## `pixmill`

C# 12 / .NET 8 SDK

- **s1:** Spectre.Console, Spectre.Console.Cli, xunit, Microsoft.NET.Test.Sdk
- **s7:** Microsoft.Data.Sqlite
- **s10:** YamlDotNet

## `pktgen`

Rust 1.100

- **s1:** proc-macro2 1.0.89, quote 1.0.37, syn 2.0.87, unicode-ident 1.0.13

## `playlog-royalty`

TypeScript 5.6 / Node 22

- **s1:** npm: typescript@5.6.3, @types/node@22.9.0, undici-types@6.19.8, csv-parse@5.5.6

## `portcalls`

Rust stable (1.82)

- **s1:** csv 1.3.1, serde 1.0.215 (derive), chrono 0.4.38, clap 4.5.21 (derive)
- **s2:** geo 0.29.3, geojson 0.24.1
- **s6:** zip 2.2.0 (default-features = false, features = ["deflate"])

## `qpcr`

Python

- **s1:** numpy, click, pytest
- **s8:** openpyxl

## `ranked-accessibility-reading-order-editor`

TypeScript

- **s1:** npm: htmlparser2@9.1.0, domhandler@5.0.3, dom-serializer@2.0.0, domutils@3.1.0, domelementtype@2.3.0, entities@4.5.0, typescript@5.6.3, @types/node@20.17.6, undici-types@6.19.8
- **s9:** npm: jszip@3.10.1, lie@3.3.0, immediate@3.0.6, pako@1.0.11, readable-stream@2.3.8, setimmediate@1.0.5, core-util-is@1.0.3, inherits@2.0.4, isarray@1.0.0, process-nextick-args@2.0.1, safe-buffer@5.1.2, string_decoder@1.1.1, util-deprecate@1.0.2

## `ranked-accessible-kerb-survey`

TypeScript / Node.js 22

- **s1:** commander@12.1.0, typescript@5.6.3, @types/node@22.10.2, undici-types@6.20.0, @types/geojson@7946.0.14, vitest@2.1.8, vite@5.4.11, vite-node@2.1.8, esbuild@0.21.5, rollup@4.28.1, postcss@8.4.49, @vitest/expect@2.1.8, @vitest/mocker@2.1.8, @vitest/pretty-format@2.1.8, @vitest/runner@2.1.8, @vitest/snapshot@2.1.8, @vitest/spy@2.1.8, @vitest/utils@2.1.8, chai@5.1.2, tinypool@1.0.2, tinyrainbow@1.2.0, tinybench@2.9.0, tinyexec@0.3.1, magic-string@0.30.17, std-env@3.8.0, pathe@1.1.2, debug@4.4.0, expect-type@1.1.0, why-is-node-running@2.3.0
- **s3:** proj4@2.12.1, mgrs@1.0.0, wkt-parser@1.3.3, @types/proj4@2.5.5
- **s5:** sql.js@1.11.0, @types/sql.js@1.4.9, @types/emscripten@1.39.13
- **s8:** jpeg-js@0.4.4

## `ranked-actuator-backlash-visualization`

C11 (can run now, see README)

- **s1:** vendored_c: ThrowTheSwitch/Unity v2.6.0 (unity.c, unity.h, unity_internals.h)
- **s9:** vendored_c: DaveGamble/cJSON v1.7.18 (cJSON.c, cJSON.h)

## `ranked-boundary-negotiation-layer`

C#

- **s1:** nuget: NetTopologySuite@2.5.0, NetTopologySuite.IO.Esri.Shapefile@1.2.0, NetTopologySuite.IO.GeoJSON4STJ@4.0.0, System.CommandLine@2.0.0-beta4.22272.1, xunit@2.9.2, xunit.runner.visualstudio@2.8.2, Microsoft.NET.Test.Sdk@17.11.1

## `ranked-civic-works-project-evidence-register`

C# 12 / .NET 8

- **s1:** nuget: CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1
- **s4:** nuget: Avalonia 11.2.3, Avalonia.Desktop 11.2.3, Avalonia.Themes.Fluent 11.2.3, Avalonia.Fonts.Inter 11.2.3, Avalonia.Skia 11.2.3, Avalonia.Headless 11.2.3, Avalonia.Headless.XUnit 11.2.3, SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9, HarfBuzzSharp.NativeAssets.Linux 7.3.0.3
- **s5:** nuget: Microsoft.Data.Sqlite 8.0.11, SQLitePCLRaw.bundle_e_sqlite3 2.1.6

## `ranked-code-review-experiment-attachment`

TypeScript 5.6 on Node 20+

- **s1:** typescript 5.6.3, @types/node 20.17.6
- **s3:** diff 8.0.2
- **s7:** tar-stream 3.1.7, @types/tar-stream 3.1.3
- **System packages:** git, tar

## `ranked-community-monitoring-coverage`

Python

- **s1:** pip: pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.1
- **s4:** pip: openpyxl==3.1.5, et_xmlfile==2.0.0
- **s6:** pip: shapely==2.0.6, numpy==2.1.3
- **s10:** pip: matplotlib==3.9.2, contourpy==1.3.0, cycler==0.12.1, fonttools==4.54.1, kiwisolver==1.4.7, pillow==11.0.0, pyparsing==3.2.0, python-dateutil==2.9.0.post0, six==1.16.0

## `ranked-constraint-failure-minimizer`

C++ (can run now, see README)

- **s1:** Catch2 2.13.10, miniz 3.0.2, pugixml 1.14
- **s2:** Eigen 3.4.0

## `ranked-damaged-parcel-photo-sequence`

C# 12 on .NET 8 SDK

- **s1:** nuget: MetadataExtractor@2.8.1, XmpCore@6.1.10.1, xunit@2.9.2, xunit.runner.visualstudio@2.8.2, Microsoft.NET.Test.Sdk@17.11.1
- **s3:** nuget: Avalonia@11.2.3, Avalonia.Desktop@11.2.3, Avalonia.Themes.Fluent@11.2.3, Avalonia.Skia@11.2.3, Avalonia.Headless@11.2.3, SkiaSharp@2.88.9, SkiaSharp.NativeAssets.Linux.NoDependencies@2.88.9

## `ranked-daylight-retrofit-scenario-lab`

C++17

- **s1:** vendored_headers: Catch2 v3.7.1 (catch_amalgamated.hpp/.cpp), nlohmann/json v3.11.3 (json.hpp)
- **s3:** vendored_headers: tinyobjloader v2.0.0rc13 (tiny_obj_loader.h)
- **s4:** vendored_headers: stb_image_write v1.16 (stb_image_write.h)

## `ranked-deterministic-embedded-concurrency-harness`

C++ (can run now, see README)

- **s1:** doctest 2.4.11 (doctest/doctest.h single header, MIT; vendored in third_party/ before s1), nlohmann/json 3.11.3 (single_include/nlohmann/json.hpp, MIT; vendored in third_party/ before s1)

## `ranked-deterministic-fault-scheduler`

C (can run now, see README)

- **s1:** ThrowTheSwitch/Unity@v2.6.0
- **s2:** DaveGamble/cJSON@v1.7.18

## `ranked-editorial-revision-restoration-lab`

TypeScript

- **s1:** commander@12.1.0, typescript@5.6.3, @types/node@22.10.1, vitest@2.1.8
- **s2:** diff@7.0.0, @types/diff@6.0.0
- **s7:** remark-parse@11.0.0, unified@11.0.5

## `ranked-evidence-first-outline-editor`

Python 3.11

- **s1:** PyYAML==6.0.2, pytest==8.3.3
- **s3:** rapidfuzz==3.10.1

## `ranked-exhibit-label-distance-audit`

TypeScript / Node.js

- **s1:** commander@12.1.0, vitest@2.1.8, typescript@5.6.3, @types/node@22.10.2
- **s2:** jpeg-js@0.4.4, pngjs@7.0.0, @types/pngjs@6.0.5
- **s4:** fast-xml-parser@4.5.1
- **s5:** yaml@2.6.1

## `ranked-exhibit-opening-crowd-model`

Go

- **s1:** github.com/spf13/cobra@v1.8.1, github.com/spf13/pflag@v1.0.5, github.com/inconshreveable/mousetrap@v1.1.0, gopkg.in/yaml.v3@v3.0.1
- **s7:** gonum.org/v1/gonum@v0.15.1

## `ranked-exhibition-humidity-exposure-replay`

Python

- **s1:** pandas==2.2.3, numpy==2.1.3, python-dateutil==2.9.0.post0, pytz==2024.2, tzdata==2024.2, six==1.16.0, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.2
- **s3:** PyYAML==6.0.2
- **s9:** matplotlib==3.9.2, contourpy==1.3.0, cycler==0.12.1, fonttools==4.54.1, kiwisolver==1.4.7, pillow==11.0.0, pyparsing==3.2.0

## `ranked-facility-maintenance-window-planner`

C#

- **s1:** CsvHelper==33.0.1, xunit==2.9.2, xunit.runner.visualstudio==2.8.2, Microsoft.NET.Test.Sdk==17.11.1
- **s4:** Avalonia==11.2.1, Avalonia.Desktop==11.2.1, Avalonia.Themes.Fluent==11.2.1, Avalonia.Skia==11.2.1, Avalonia.Headless.XUnit==11.2.1
- **System packages:** libfontconfig1

## `ranked-generated-file-forensic-diff`

Rust

- **s1:** cargo: serde 1.0.215, serde_derive 1.0.215, serde_json 1.0.133, sha2 0.10.8, walkdir 2.5.0
- **s2:** cargo: similar 2.6.0
- **s9:** cargo: rayon 1.10.0

## `ranked-git-history-rehearsal`

Rust

- **s1:** cargo: clap@4.5.23 (features derive), clap_builder@4.5.23, clap_derive@4.5.18, clap_lex@0.7.4, anstream@0.6.18, anstyle@1.0.10, anstyle-parse@0.2.6, anstyle-query@1.1.2, colorchoice@1.0.3, is_terminal_polyfill@1.70.1, utf8parse@0.2.2, strsim@0.11.1, heck@0.5.0, proc-macro2@1.0.92, quote@1.0.37, syn@2.0.90, unicode-ident@1.0.14, mailparse@0.15.0, charset@0.1.5, data-encoding@2.6.0, quoted_printable@0.5.1, base64@0.22.1, encoding_rs@0.8.35, cfg-if@1.0.0
- **s2:** cargo: serde@1.0.215 (features derive), serde_derive@1.0.215, serde_json@1.0.133, itoa@1.0.14, ryu@1.0.18, memchr@2.7.4
- **s3:** cargo: similar@2.6.0
- **s8:** cargo: ratatui@0.29.0, crossterm@0.28.1, cassowary@0.3.0, compact_str@0.8.0, castaway@0.2.3, rustversion@1.0.18, static_assertions@1.1.0, itertools@0.13.0, either@1.13.0, lru@0.12.5, hashbrown@0.15.2, allocator-api2@0.2.21, equivalent@1.0.1, foldhash@0.1.3, paste@1.0.15, strum@0.26.3, strum_macros@0.26.4, unicode-segmentation@1.12.0, unicode-truncate@1.1.0, unicode-width@0.2.0, instability@0.3.3, darling@0.20.10, darling_core@0.20.10, darling_macro@0.20.10, ident_case@1.0.1, fnv@1.0.7, indoc@2.0.5, bitflags@2.6.0, mio@1.0.3, parking_lot@0.12.3, parking_lot_core@0.9.10, lock_api@0.4.12, scopeguard@1.2.0, smallvec@1.13.2, rustix@0.38.42, linux-raw-sys@0.4.14, errno@0.3.10, signal-hook@0.3.17, signal-hook-registry@1.4.2, signal-hook-mio@0.2.4, libc@0.2.168, log@0.4.22
- **note:** pins form one consistent late-2024 set; the dep pack resolves a Cargo.lock offline against them (cargo vendor --versioned-dirs). Windows-only crates (windows-sys, winapi, crossterm_winapi) are not needed on jade.

## `ranked-glacier-stake-uncertainty-mapper`

Python

- **s1:** numpy==2.1.3, pyproj==3.7.0, pytest==8.3.3
- **s10:** matplotlib==3.9.2

## `ranked-grant-restriction-cost-planner`

C# 12 / .NET 8

- **s1:** YamlDotNet 16.1.3, CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1
- **s3:** Spectre.Console 0.49.1
- **s9:** ClosedXML 0.104.1, DocumentFormat.OpenXml 3.0.1, ExcelNumberFormat 1.1.0, RBush 3.2.0, SixLabors.Fonts 1.0.0

## `ranked-halftone-alignment-simulator`

Rust

- **s1:** cargo: clap@4.5.21, image@0.25.5, tiff@0.9.1, serde@1.0.215, serde_json@1.0.133
- **s3:** cargo: rustfft@6.2.0
- **s9:** cargo: rayon@1.10.0
- **s10:** cargo: toml@0.8.19

## `ranked-heat-recovery-design-comparer`

Python 3.11

- **s1:** pandas==2.2.3, numpy==2.1.3, pytest==8.3.3
- **s9:** matplotlib==3.9.2

## `ranked-hermeticity-trace-report`

Go

- **s9:** go: golang.org/x/sync@v0.10.0

## `ranked-inclusive-chart-description-builder`

TypeScript

- **s1:** commander@12.1.0, csv-parse@5.6.0, typescript@5.6.3, @types/node@22.10.2, vitest@2.1.8
- **s7:** vega@5.30.0, vega-lite@5.21.0

## `ranked-incremental-build-drift-watcher`

Go

- **s1:** github.com/spf13/cobra v1.8.1, github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0
- **s5:** gopkg.in/yaml.v3 v3.0.1
- **s6:** go.etcd.io/bbolt v1.4.0, golang.org/x/sys v0.29.0

## `ranked-interchange-pallet-fit-viewer`

C# 12 / .NET 8

- **s1:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, coverlet.collector 6.0.2
- **s5:** Avalonia 11.2.1, Avalonia.Desktop 11.2.1, Avalonia.Themes.Fluent 11.2.1, Avalonia.Fonts.Inter 11.2.1, Avalonia.Headless 11.2.1, Avalonia.Headless.XUnit 11.2.1, Avalonia.Skia 11.2.1, SkiaSharp 2.88.8, SkiaSharp.NativeAssets.Linux 2.88.8, HarfBuzzSharp.NativeAssets.Linux 7.3.0.2
- **System packages:** libfontconfig1

## `ranked-large-file-removal-simulator`

C

- **s1:** Unity v2.6.0
- **s5:** cJSON v1.7.18
- **s8:** crypto-algorithms sha256 master as of 2015 (no tags; pin by file sha256 when packing)

## `ranked-listening-panel-double-blind-tool`

Python 3.11+

- **s1:** pip: numpy==2.1.3, soundfile==0.12.1, cffi==1.17.1, pycparser==2.22, pytest==8.3.4, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.2
- **s4:** pip: cryptography==44.0.0
- **s5:** system: python3-tk, xvfb
- **s6:** pip: pyloudnorm==0.1.1, scipy==1.14.1, future==1.0.0
- **System packages:** python3-tk, xvfb

## `ranked-map-datum-change-preview`

C11

- **s1:** vendored_c_sources: cJSON==1.7.18 (https://github.com/DaveGamble/cJSON/archive/refs/tags/v1.7.18.tar.gz), cmocka==1.1.7 (https://cmocka.org/files/1.1/cmocka-1.1.7.tar.xz)

## `ranked-microcontroller-wake-up-budget-tracer`

C11

- **s1:** unity-2.6.0 source in third_party/unity

## `ranked-microscope-tile-seam-inspector`

C++20

- **s1:** libtiff 4.5 (system), Catch2 3.4 (system)
- **s2:** pocketfft_hdronly.hpp (mreineck/pocketfft cpp branch, BSD-3-Clause) vendored in third_party/pocketfft/
- **s3:** Qt 6 Widgets (system)
- **s5:** Eigen 3.4.0 (system)
- **System packages:** build-essential, cmake, pkg-config, libtiff-dev, qt6-base-dev, libgl-dev, libeigen3-dev, catch2, fonts-dejavu-core, python3

## `ranked-modular-digital-twin-reconciliation`

C# 12 / .NET 8

- **s1:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, coverlet.collector 6.0.2
- **s6:** MathNet.Numerics 5.0.0

## `ranked-multi-team-handoff-change-map`

TypeScript

- **s1:** npm: typescript@5.6.3, @types/node@20.17.6, yaml@2.6.1
- **s2:** npm: unified@11.0.5, remark-parse@11.0.0
- **s3-s10:** none new
- **System packages:** git (>= 2.30, base image)

## `ranked-museum-object-handling-calendar`

Go 1.23

- **s1:** go: github.com/spf13/cobra@v1.8.1, github.com/spf13/pflag@v1.0.5, github.com/inconshreveable/mousetrap@v1.1.0, github.com/BurntSushi/toml@v1.4.0
- **s6:** go: github.com/charmbracelet/bubbletea@v1.2.4, github.com/charmbracelet/lipgloss@v1.0.0, github.com/charmbracelet/x/ansi@v0.4.5, github.com/charmbracelet/x/term@v0.2.1, github.com/muesli/termenv@v0.15.2, github.com/muesli/ansi@v0.0.0-20230316100256-276c6243b2f6, github.com/muesli/cancelreader@v0.2.2, github.com/erikgeiser/coninput@v0.0.0-20211004153227-1c3628e74d0f, github.com/lucasb-eyer/go-colorful@v1.2.0, github.com/mattn/go-isatty@v0.0.20, github.com/mattn/go-localereader@v0.0.1, github.com/mattn/go-runewidth@v0.0.16, github.com/rivo/uniseg@v0.4.7, github.com/aymanbagabas/go-osc52/v2@v2.0.1, golang.org/x/sys@v0.26.0, golang.org/x/sync@v0.8.0

## `ranked-neighborhood-event-rain-relocation`

TypeScript 5.6 on Node 22 LTS

- **s1:** npm: commander@12.1.0, yaml@2.6.1, typescript@5.6.3, @types/node@22.10.2, vitest@2.1.8
- **s2:** npm: csv-parse@5.6.0

## `ranked-neighborhood-walk-catchment`

Rust

- **s1:** clap 4.5.37 (features derive), clap_builder 4.5.37, clap_derive 4.5.32, clap_lex 0.7.4, anstream 0.6.18, anstyle 1.0.10, anstyle-parse 0.2.6, anstyle-query 1.1.2, anstyle-wincon 3.0.7, colorchoice 1.0.3, is_terminal_polyfill 1.70.1, utf8parse 0.2.2, strsim 0.11.1, heck 0.5.0, proc-macro2 1.0.95, quote 1.0.40, syn 2.0.101, unicode-ident 1.0.18, windows-sys 0.59.0 (+ windows-targets 0.52.6 and its per-target crates, vendored for all targets), quick-xml 0.37.5, memchr 2.7.4, serde 1.0.219 (features derive), serde_derive 1.0.219, serde_json 1.0.140, itoa 1.0.15, ryu 1.0.20
- **s2:** csv 1.3.1, csv-core 0.1.12
- **s9:** rayon 1.10.0, rayon-core 1.12.1, crossbeam-deque 0.8.6, crossbeam-epoch 0.9.18, crossbeam-utils 0.8.21, either 1.15.0

## `ranked-notebook-to-sample-link-verifier`

TypeScript / Node.js

- **s1:** commander@12.1.0, csv-parse@5.6.0, typescript@5.7.2 (dev), @types/node@22.10.2 (dev), undici-types@6.20.0 (via @types/node), vitest@2.1.8 (dev), vite@5.4.11 (via vitest), esbuild@0.21.5 (via vite; prebuilt @esbuild/linux-x64@0.21.5), rollup@4.28.1 (via vite; prebuilt @rollup/rollup-linux-x64-gnu@4.28.1), @vitest/expect@2.1.8, @vitest/runner@2.1.8, @vitest/snapshot@2.1.8, @vitest/spy@2.1.8, @vitest/utils@2.1.8 (via vitest), chai@5.1.2, tinypool@1.0.2, magic-string@0.30.14, pathe@1.1.2 (via vitest)
- **s3:** @inquirer/prompts@7.2.1, @inquirer/core@10.1.2, @inquirer/type@3.0.2, @inquirer/select@4.0.4, @inquirer/input@4.1.1, @inquirer/confirm@5.1.1 (via prompts), mute-stream@2.0.0, signal-exit@4.1.0, yoctocolors-cjs@2.1.2, ansi-escapes@4.3.2 (via @inquirer/core)
- **s7:** luxon@3.5.0, @types/luxon@3.4.2 (dev)
- **s8:** csv-stringify@6.5.2

## `ranked-occultation-clock-reconciliation`

Python

- **s1:** pip: numpy==2.1.3, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.1
- **s3:** pip: scipy==1.14.1
- **s5:** pip: astropy==6.1.4, pyerfa==2.0.1.4, astropy-iers-data==0.2024.10.28.0.34.7, PyYAML==6.0.2
- **s8:** pip: matplotlib==3.9.2, contourpy==1.3.0, cycler==0.12.1, fonttools==4.54.1, kiwisolver==1.4.7, pillow==11.0.0, pyparsing==3.2.0, python-dateutil==2.9.0.post0, six==1.16.0

## `ranked-orbit-greenhouse-builder`

Rust 2021

- **s1:** serde 1.0.215, serde_derive 1.0.215, ron 0.8.1, serde_json 1.0.133
- **s4:** petgraph 0.7.1
- **s5:** eframe 0.29.1, egui 0.29.1, egui_kittest 0.29.1, tiny-skia 0.11.4
- **s9:** rand 0.8.5, rand_chacha 0.3.1

## `ranked-paper-folding-clearance-simulator`

C++ (can run now, see README)

- **s1:** googletest-1.15.2 source tree in third_party/
- **s2:** eigen-3.4.0 headers in third_party/

## `ranked-pitch-bend-channel-allocator`

Rust stable

- **s1:** cargo: midly@0.5.3, clap@4.5.23 (features derive), serde@1.0.215 (features derive), serde_json@1.0.133
- **s2:** cargo: insta@1.41.1 (dev-dependency)
- **s5:** cargo: proptest@1.5.0 (dev-dependency)

## `ranked-publication-errata-dependency-map`

TypeScript 5.6 / Node 20+

- **s1:** npm: commander 12.1.0, yaml 2.6.1, vitest 2.1.8, typescript 5.6.3, @types/node 20.17.10
- **s8:** system: git (already on jade)

## `ranked-queue-delay-decomposition`

Go 1.27 (go 1.22 directive)

- **s9:** github.com/klauspost/compress v1.18.0

## `ranked-release-dependency-simulator`

TypeScript 5.6 / Node 22

- **s1:** npm: commander 12.1.0, semver 7.6.3, @types/semver 7.5.8, typescript 5.6.3, @types/node 22.10.2, vitest 2.1.8
- **s2:** npm: yaml 2.6.1, gray-matter 4.0.3

## `ranked-repeat-transect-deviation-guide`

Go

- **s1:** go: github.com/spf13/cobra@v1.9.1, github.com/spf13/pflag@v1.0.6, github.com/inconshreveable/mousetrap@v1.1.0
- **s7:** go: github.com/charmbracelet/bubbletea@v1.3.4, github.com/charmbracelet/lipgloss@v1.1.0, github.com/charmbracelet/bubbles@v0.20.0

## `ranked-repository-time-capsule`

TypeScript 5.6 / Node 22

- **s1:** npm: commander 12.1.0, tar 7.4.3, vitest 2.1.8, typescript 5.6.3, @types/node 22.10.2; system: git (already on jade)
- **s3:** npm: semver 7.6.3, @types/semver 7.5.8

## `ranked-reproducible-archive-lab`

C

- **s1:** c: miniz 3.0.2 (vendored amalgamation)

## `ranked-review-code-change-alignment`

Go

- **s1:** github.com/spf13/cobra v1.8.1, github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0

## `ranked-rig-constraint-causality-mapper`

C++20

- **s1:** eigen==3.4.0 (tarball, headers copied to third_party/eigen), nlohmann_json==3.11.3 (single header json.hpp), doctest==2.4.11 (single header doctest.h)
- **s8:** fmt==11.0.2 (source tarball in third_party/fmt, add_subdirectory)

## `ranked-robot-gripper-test-scene`

C++ (can run now, see README)

- **s1:** eigen==3.4.0, yaml-cpp==0.8.0, Catch2==3.7.1, stb_image_write==1.16 (stb commit 5c205738c191bcb0abc65c4febfa9bd25ff35234)
- **s2:** nlohmann_json==3.11.3

## `ranked-scene-order-consequence-mapper`

C# 12 / .NET 8

- **s1:** nuget: YamlDotNet 16.2.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1
- **s8:** nuget: Avalonia 11.2.3, Avalonia.Desktop 11.2.3, Avalonia.Themes.Fluent 11.2.3, Avalonia.Fonts.Inter 11.2.3, Avalonia.Skia 11.2.3, Avalonia.Headless 11.2.3, Avalonia.Headless.XUnit 11.2.3, SkiaSharp.NativeAssets.Linux.NoDependencies 2.88.9, HarfBuzzSharp.NativeAssets.Linux 7.3.0.3

## `ranked-segmentation-disagreement-navigator`

Python 3.12

- **s1:** numpy==2.1.3, tifffile==2024.9.20, pytest==8.3.3
- **s2:** scipy==1.14.1
- **s6:** PySide6==6.8.1
- **System packages:** libgl1, libegl1, libxkbcommon0, libfontconfig1, libdbus-1-3

## `ranked-sensor-channel-crosswalk-calibrator`

C (can run now, see README)

- **s1:** inih r58 (benhoyt/inih tag r58, ini.c + ini.h, BSD-3-Clause) copied into third_party/inih/

## `ranked-settlement-duration-waterfall`

C# 12 / .NET 8

- **s1:** CsvHelper 33.0.1, xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1, coverlet.collector 6.0.2
- **s2:** Spectre.Console 0.49.1
- **s4:** NodaTime 3.2.0
- **s8:** YamlDotNet 16.1.3

## `ranked-shared-rehearsal-space-broker`

Go 1.22

- **s1:** github.com/BurntSushi/toml@v1.4.0
- **s8:** go.etcd.io/bbolt@v1.3.11

## `ranked-shared-stage-accessibility-scenarios`

C#

- **s1:** nuget: xunit@2.9.2, xunit.runner.visualstudio@2.8.2, Microsoft.NET.Test.Sdk@17.11.1
- **s3:** nuget: SkiaSharp@2.88.9, SkiaSharp.NativeAssets.Linux.NoDependencies@2.88.9
- **s6:** nuget: QuikGraph@2.5.0

## `ranked-shoreline-position-register`

Python 3.12

- **s1:** shapely 2.0.6, numpy 2.1.3, pyshp 2.3.1, pytest 8.3.3

## `ranked-simulation-instruction-playback`

Python 3.12

- **s1:** click==8.1.7, python-dateutil==2.9.0.post0, pytest==8.3.3
- **s6:** PyYAML==6.0.2

## `ranked-smart-plug-standby-diary`

Go 1.27

- **s1:** github.com/spf13/cobra v1.8.1, github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0
- **s5:** gopkg.in/yaml.v3 v3.0.1

## `ranked-stained-glass-piece-planner`

Rust

- **s1:** cargo: clap = "=4.5.23" (derive), usvg = { version = "=0.44.0", default-features = false }, kurbo = "=0.11.1", insta = "=1.41.1" (dev)
- **s2:** cargo: serde = "=1.0.216" (derive), serde_json = "=1.0.133"
- **s4:** cargo: serde_yaml = "=0.9.34" (only if the model asks for it)
- **s6:** cargo: dxf = "=0.5.0"

## `ranked-statistical-recipe-diff`

Python

- **s1:** pandas==2.2.3, numpy==2.1.3, python-dateutil==2.9.0.post0, pytz==2024.2, tzdata==2024.2, six==1.16.0, PyYAML==6.0.2, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.2

## `ranked-stock-reservation-simulator`

TypeScript

- **s1:** npm: typescript@5.6.3, @types/node@20.17.6, undici-types@6.19.8
- **s2:** npm: zod@3.23.8
- **s8:** npm: pure-rand@6.1.0

## `ranked-store-aisle-layout-tradeoff`

Python

- **s1:** ezdxf==1.4.5, shapely==2.2.0, numpy==2.5.5, fonttools==4.69.1, pyparsing==3.3.3, typing_extensions==4.16.0, pytest==8.4.2, iniconfig==2.1.0, pluggy==1.6.0, packaging==26.0, pygments==2.19.2
- **s2:** networkx==3.7
- **s3:** matplotlib==3.11.2, contourpy==1.4.0, cycler==0.12.1, kiwisolver==1.5.1, pillow==12.1.1, python-dateutil==2.9.0.post0, six==1.17.0

## `ranked-structured-document-migration-rehearsal`

TypeScript 5.6 on Node 22 LTS

- **s1:** npm: commander@12.1.0, typescript@5.6.3, @types/node@22.10.2, vitest@2.1.8
- **s2:** npm: yaml@2.6.1
- **s3:** npm: decimal.js@10.4.3

## `ranked-student-proof-branch-explorer`

Rust

- **s1:** cargo: clap@4.5.23 (features derive), serde@1.0.215 (features derive), serde_json@1.0.133
- **s9:** cargo: csv@1.3.1, zip@0.6.6 (default-features=false, features deflate; pulls flate2@1.0.35 rust_backend)

## `ranked-sunroom-geometry-puzzle`

C#

- **nuget:** s1: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1; s4: Avalonia 11.2.3, Avalonia.Desktop 11.2.3, Avalonia.Themes.Fluent 11.2.3, Avalonia.Headless 11.2.3, Avalonia.Headless.XUnit 11.2.3, Avalonia.Skia 11.2.3, SkiaSharp 2.88.8, SkiaSharp.NativeAssets.Linux 2.88.8, HarfBuzzSharp 7.3.0.2, HarfBuzzSharp.NativeAssets.Linux 7.3.0.2
- **note:** transitive packages of these (xunit.core/assert/abstractions, Microsoft.TestPlatform.*, Avalonia.* sub-packages, MicroCom.Runtime, Tmds.DBus.Protocol) must be in the same offline feed; build the pack with `dotnet restore` once online against these exact versions and copy ~/.nuget/packages

## `ranked-surface-articulation-planner`

C++20 (can run now, see README)

- **s1:** doctest 2.4.11 (single header doctest.h, MIT), vendored as third_party/doctest/doctest.h
- **s4:** Eigen 3.4.0 (header-only, MPL-2.0), vendored as third_party/eigen-3.4.0/

## `ranked-technical-decision-timeline-diff`

Go 1.23

- **s1:** github.com/spf13/cobra 1.8.1, github.com/spf13/pflag 1.0.5, github.com/inconshreveable/mousetrap 1.1.0, gopkg.in/yaml.v3 3.0.1
- **s3:** github.com/yuin/goldmark 1.7.8
- **s9:** go.etcd.io/bbolt 1.3.11, golang.org/x/sys 0.26.0
- **System packages:** git

## `ranked-transfer-buffer-sensitivity-lab`

Go 1.21+

- **s1:** go: github.com/spf13/cobra v1.8.1, github.com/spf13/pflag v1.0.5, github.com/inconshreveable/mousetrap v1.1.0
- **s4:** go: gopkg.in/yaml.v3 v3.0.1
- **s5:** go: gonum.org/v1/gonum v0.15.1
- **s6:** go: google.golang.org/protobuf v1.35.2

## `ranked-ui-interaction-trace-scrubber`

C++17

- **s1:** nlohmann/json v3.11.3 (single header include/nlohmann/json.hpp, release asset json.hpp, MIT) -> third_party/nlohmann/json.hpp, googletest v1.15.2 (source tree, BSD-3-Clause) -> third_party/googletest (built with add_subdirectory; gtest, gtest_main, gmock)
- **s3:** Qt 6 Widgets, system package qt6-base-dev (Ubuntu 24.04 ships 6.4.2; any 6.4+ works) - not vendored, qt6-qpa-plugins (offscreen platform plugin libqoffscreen.so)
- **System packages:** qt6-base-dev, qt6-base-dev-tools, qt6-qpa-plugins, libgl-dev, libvulkan-dev, libxkbcommon-dev, fonts-dejavu-core

## `ranked-uncertainty-aware-volume-landmarks`

C++20

- **s1:** vendored_source: GoogleTest 1.15.2, nlohmann/json 3.11.3 (json.hpp)
- **s2:** vendored_headers: Eigen 3.4.0
- **s9:** vendored_headers: stb_image_write 1.16 (stb_image_write.h)

## `ranked-visual-field-occlusion-experiment`

C++

- **s1:** qt6-base-dev=6.4.2, qt6-tools-dev=6.4.2
- **System packages:** qt6-base-dev, qt6-base-dev-tools, qt6-tools-dev, qt6-tools-dev-tools, libgl-dev, ninja-build, cmake, g++, file

## `ranked-visual-inspection-alignment-notebook`

C# 12 / .NET 8

- **s1:** SkiaSharp==2.88.8, SkiaSharp.NativeAssets.Linux==2.88.8, MetadataExtractor==2.8.1, xunit==2.9.2, xunit.runner.visualstudio==2.8.2, Microsoft.NET.Test.Sdk==17.11.1
- **s3:** Avalonia==11.2.1, Avalonia.Desktop==11.2.1, Avalonia.Themes.Fluent==11.2.1, Avalonia.Headless.XUnit==11.2.1
- **System packages:** libfontconfig1

## `ranked-visual-motion-aliasing-lab`

C++20 (can run now, see README)

- **s1:** vendored_source: stb_image_write.h v1.16 (nothings/stb), nlohmann/json 3.11.3 (json.hpp), yaml-cpp 0.8.0 (jbeder/yaml-cpp tag 0.8.0), Catch2 3.7.1 (amalgamated catch_amalgamated.hpp/.cpp)

## `ranked-volunteer-pickup-dependency-planner`

Python 3.12

- **s1:** openpyxl==3.1.5, pytest==8.3.3

## `ranked-wave-solver-boundary-lab`

C (can run now, see README)

- **s1:** inih r58
- **s7:** stb_image_write 1.16

## `ranked-wetland-hydroperiod-explorer`

Python 3.11+

- **s1:** pandas==2.2.3, numpy==2.1.3, pytest==8.3.3
- **s10:** matplotlib==3.9.2

## `ratebook`

TypeScript 5.6 on Node 22

- **s1:** typescript 5.6.3, @types/node 22.9.0

## `ratingshift`

C11

- **s1:** system: libc, libm
- **s3:** vendored: cJSON 1.7.18 (https://github.com/DaveGamble/cJSON, tag v1.7.18, MIT; cJSON.c + cJSON.h placed in third_party/cJSON/ by the tester)
- **s10:** system: libncurses-dev 6.4 (Debian/Ubuntu package; ncursesw)
- **System packages:** libncurses-dev (s10 only; ncursesw 6.x headers + libs)

## `redline`

Python 3.12

- **s1:** lxml 5, typer (+click, rich), pytest 8, hypothesis
- **s10:** vendor/wheels-win (win_amd64 cp312)

## `relayd`

Elixir 1.17.3 on Erlang/OTP 27.3.4.9 (us


- **System packages:** erlang-otp 27.3 (user-space bob build, see toolchain), elixir 1.17.3 (user-space precompiled zip, see toolchain)

## `restatewatch`

Python 3.12

- **s1:** pip: duckdb==1.1.3, pytest==8.3.3, iniconfig==2.0.0, pluggy==1.5.0, packaging==24.1
- **s5:** pip: PyYAML==6.0.2

## `retainrule`

C# 12 / .NET 8

- **s1:** nuget: xunit 2.9.2, xunit.runner.visualstudio 2.8.2, Microsoft.NET.Test.Sdk 17.11.1
- **s2:** nuget: CsvHelper 33.0.1
- **s3:** nuget: Microsoft.Data.Sqlite 8.0.11 (pulls Microsoft.Data.Sqlite.Core 8.0.11, SQLitePCLRaw.bundle_e_sqlite3 2.1.6, SQLitePCLRaw.core 2.1.6, SQLitePCLRaw.lib.e_sqlite3 2.1.6, SQLitePCLRaw.provider.e_sqlite3 2.1.6)

## `shelfmark`

Go 1.27

- **s1:** spf13/cobra 1.9, golang.org/x/text
- **s6:** go-pdf/fpdf
- **s7:** mattn/go-sqlite3 1.14

## `shoreline`

Rust 1.100

- **s1:** sha2 0.10.8, digest 0.10.7, block-buffer 0.10.4, crypto-common 0.1.6, generic-array 0.14.7, typenum 1.17.0, version_check 0.9.5, cfg-if 1.0.0, cpufeatures 0.2.14, libc 0.2.161

## `skylane`

Rust 1.100 stable

- **s3:** serde 1.0.210 (derive), serde_derive 1.0.210, serde_json 1.0.128, itoa 1.0.11, ryu 1.0.18, memchr 2.7.4, proc-macro2 1.0.86, quote 1.0.37, syn 2.0.77, unicode-ident 1.0.13

## `slugline`

Rust

- **s1:** clap, serde, serde_json, csv, similar, insta
- **s7:** quick-xml

## `spendpub`

Python 3.12

- **s1:** pip: pytest==8.3.4, iniconfig==2.0.0, packaging==24.2, pluggy==1.5.0

## `splicebook`

Go

- **s1:** go: github.com/spf13/cobra@v1.9.1, github.com/spf13/pflag@v1.0.6, github.com/inconshreveable/mousetrap@v1.1.0
- **s3:** go: github.com/charmbracelet/bubbletea@v1.3.4, github.com/charmbracelet/lipgloss@v1.1.0, github.com/charmbracelet/bubbles@v0.20.0; note: transitive modules (charmbracelet/x/ansi, x/term, muesli/termenv, cancelreader, mattn/go-runewidth, go-isatty, go-localereader, rivo/uniseg, lucasb-eyer/go-colorful, aymanbagabas/go-osc52/v2, erikgeiser/coninput, atotto/clipboard, golang.org/x/sys, golang.org/x/text) at the versions go mod tidy resolves for these three; vendored together

## `stackr`

Rust 1.100 (edition 2021)

- **s1:** clap, rayon, csv, serde, serde_json, image, approx
- **s4:** rusqlite
- **s6:** memmap2, indicatif

## `stationbox`

Rust 1.100 stable

- **s1:** libc, sha2
- **s9:** serde, serde_json
- **System packages:** python3

## `strait`

C++20 (can run now, see README)

- **s1:** doctest 2.4.11 (single header, vendored in third_party/)

## `sunspec-commission`

TypeScript

- **s1:** npm: typescript@5.6.3, @types/node@22.10.2, undici-types@6.20.0
- **s4:** npm: yaml@2.6.1

## `switchsheet`

Python 3.12

- **s1:** pytest 8.3.3 (+ iniconfig 2.0.0, packaging 24.2, pluggy 1.5.0)
- **s5:** textual 0.86.2, rich 13.9.4, markdown-it-py 3.0.0, mdurl 0.1.2, pygments 2.18.0, platformdirs 4.3.6, typing_extensions 4.12.2

## `trail-stitch`

Python

- **s9:** numpy, Pillow

## `traverse`

Python 3.12

- **s1:** click 8, pytest 8
- **s5:** SQLAlchemy 2.0, Alembic 1.x, greenlet, Mako
- **s6:** numpy 2.2
- **s9:** reportlab 4, pillow

## `trayflow`

Go

- **s1:** go: github.com/spf13/cobra@v1.8.1, github.com/spf13/pflag@v1.0.5, github.com/inconshreveable/mousetrap@v1.1.0
- **s6:** go: gopkg.in/yaml.v3@v3.0.1

## `treatyrec`

F# 8 / .NET 8 SDK

- **s1:** nuget: Expecto 10.2.1, YoloDev.Expecto.TestSdk 0.14.3, Microsoft.NET.Test.Sdk 17.11.1, FSharp.Core 8.0.400
- **s3:** nuget: Microsoft.Data.Sqlite 8.0.11 (+ SQLitePCLRaw.bundle_e_sqlite3 2.1.6)
- **s5:** nuget: Spectre.Console 0.49.1

## `treebuild`

Rust

- **s1:** clap, serde, serde_json, csv, rand, rand_chacha, rayon
- **s9:** indicatif

## `tsfold`

Rust 1.100.1 (edition 2024)

- **s1:** crc32fast =1.5.0, lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)
- **s6:** chrono =0.4.41 (default-features = false, features std, clock), chrono-tz =0.10.3
- **s7:** crc32c =0.6.8

## `unmix`

Python 3.12

- **s1:** numpy==2.1.3, scipy==1.14.1, shapely==2.0.6, pytest==8.3.4 (+ iniconfig 2.0.0, packaging 24.2, pluggy 1.5.0)
- **s9:** threadpoolctl==3.5.0

## `viewshed`

Rust 1.100.1 (edition 2024)

- **s1:** csv =1.3.1, lexopt =0.3.1, tempfile =3.21.0 (dev-dependency)
- **s5:** rayon =1.10.0

## `voicebank`

Python 3.12

- **s1:** pytest 8.3.4, iniconfig 2.0.0, packaging 24.2, pluggy 1.5.0
- **s5:** numpy 2.1.3

## `wafersort`

Rust stable

- **s1:** clap 4.5 (derive)
- **s4:** rusqlite 0.32 (feature bundled; libsqlite3-sys with cc)
- **s9:** rayon 1.10 (optional, her choice)

## `warp-draft`

Python

- **s4:** tkinter (system python3-tk)

## `wiredesk`

TypeScript 5.6 / Node 22

- **s1:** npm: typescript@5.6.3, @types/node@22.10.2, commander@12.1.0, fast-xml-parser@4.5.1 (pulls strnum@1.0.5), yaml@2.6.1

## `yardplan`

C++20 (can run now, see README)

- **s1:** Catch2 3.7.1 (extras/catch_amalgamated.hpp + .cpp, BSL-1.0; vendored in third_party/catch2/ before s1), nlohmann/json 3.11.3 (single_include/nlohmann/json.hpp, MIT; vendored in third_party/nlohmann/ before s1)
- **s3:** FTXUI 5.0.0 (source tree, MIT; vendored in third_party/ftxui/ before s3, FTXUI_BUILD_EXAMPLES=OFF, FTXUI_BUILD_TESTS=OFF)
