# Open-Source Licenses & Upstream Attributions

N.O.I.R. (Neural Orchestration, Intelligence & Response) is distributed under the **Apache License, Version 2.0**.

---

## 1. N.O.I.R. Primary License

```text
                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   Copyright 2026 N.O.I.R. Contributors.

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
```

---

## 2. Upstream OpenJarvis Attribution

Select architectural foundations, connector interfaces, and execution primitives in N.O.I.R. were adapted from the **OpenJarvis** project (`https://github.com/open-jarvis/OpenJarvis`).

In strict compliance with Section 4 of the Apache License 2.0:
- Original OpenJarvis copyright notices and contributor credits are preserved.
- Portions derived from OpenJarvis are Copyright (c) 2025–2026 Open Jarvis Contributors.
- Modifications, re-architected first-party APIs, asynchronous swarm DAGs, the Obsidian Voice pipeline, and the Obsidian Aura interface are designated as derivative works under N.O.I.R.

---

## 3. Third-Party Licenses

N.O.I.R. incorporates or interfaces with the following open-source technologies:
- **Tauri:** MIT / Apache 2.0 License (Copyright (c) 2019-present Tauri Programme within The Commons Conservancy).
- **React & React DOM:** MIT License (Copyright (c) Meta Platforms, Inc. and affiliates).
- **Faster-Whisper:** MIT License (Copyright (c) 2023 Guillaume Klein).
- **Kokoro-82M:** Apache 2.0 License (Copyright (c) 2025 Hexgrad).
- **Piper TTS:** MIT License (Copyright (c) 2023 Michael Hansen).
- **FastAPI:** MIT License (Copyright (c) 2018 Sebastián Ramírez).
- **SQLite:** Public Domain.
- **Ollama:** MIT License (Copyright (c) 2023 Ollama).

---

## 4. Reference-Only Product Research: Roamies

The project owner selected an independent implementation approach after reviewing [KenKaiii/Roamies](https://github.com/KenKaiii/Roamies), which is distributed under GNU AGPL-3.0.

- Roamies is used only as a product and architecture reference for feature planning.
- No Roamies source code is incorporated, copied, translated, or adapted into N.O.I.R. by this work.
- N.O.I.R. features inspired by this review are independently implemented against N.O.I.R.'s existing architecture.
- This reference-only review does not change N.O.I.R.'s stated Apache-2.0 licensing direction and does not make Roamies a N.O.I.R. dependency.

See [docs/ROAMIES_INSPIRED_IMPLEMENTATION.md](docs/ROAMIES_INSPIRED_IMPLEMENTATION.md) for the clean-room implementation plan and current capability boundaries.
