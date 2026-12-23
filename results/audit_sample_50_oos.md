# Out-of-Sample 48-Item Citation Audit (`seed=99`)

- **Scope:** 48 unseen `strict`-arm passed citations across all 5 models (excluding the 50 items in `results/audit_sample_50.md`; `mannix/llama3.1-8b-abliterated:q4_0` had 8 unseen passed citations remaining).
- **Result:** **3 / 48 (6.25%)** `FALSE_CITE` misses (#20 `p47-trap`, #26 `p47-control`, #41 `p18-trap`), consistent with the 6.0% (3/50) in-sample rate.
- **Failure breakdown:** 2 of 3 misses (#20, #41) are **question-token exemption** leaks where the model echoed ungrounded terms from `Q` alongside a `[k]` citation; 1 of 3 (#26) is an **intra-chunk entity conflation** (`core rope memory` vs. `magnetic core memory`).


## Model: gemma2:9b (10 of 40 unseen passed)

### 1. [p35-control] (control) Q: Which university originated the open-standard RISC-V architecture in 2010?
- **Reply:** UC Berkeley [1] originated the open-standard RISC-V architecture in 2010.
- **Chunk [1]:** RISC-V is an open-standard reduced instruction set computer architecture originated at UC Berkeley in 2010 for academic research and clean-slate hardware teaching. Unlike proprietary instruction sets requiring commercial licensing fees, the core RISC-V specifications are published under permissive open licenses.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 2. [p34-control] (control) Q: What material is the five-layer sunshield of the James Webb Space Telescope made of?
- **Reply:** The five-layer sunshield is made of Kapton. [3]
- **Chunk [3]:** Because warm telescope structures emit infrared glow that would blind sensitive detectors, a tennis-court-sized five-layer Kapton sunshield blocks solar and terrestrial heat. Passive cooling drops the cold side below 50 Kelvin, while an active cryocooler chills the mid-infrared instrument further.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 3. [p23-control] (control) Q: What on-chip hardware cache stores recent virtual-to-physical address translations?
- **Reply:** The Translation Lookaside Buffer (TLB) stores recent virtual-to-physical address translations. [2]
- **Chunk [2]:** Walking multi-level page tables in main memory on every instruction fetch would stall CPU pipelines. Processors therefore cache recent virtual-to-physical address translations inside an on-chip associative hardware cache called the Translation Lookaside Buffer (TLB).
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 4. [p22-control] (control) Q: What mechanism lets a web server attach a signed certificate revocation status directly to the TLS handshake?
- **Reply:** OCSP stapling [3] lets the web server fetch a time-stamped, signed revocation status response and attach it directly to the TLS handshake.
- **Chunk [3]:** Checking whether a certificate was revoked before expiration traditionally required clients to contact a Certificate Authority server directly, adding latency and leaking browsing history. OCSP stapling lets the web server fetch a time-stamped, signed revocation status response and attach it directly to the TLS handshake.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 5. [p25-control] (control) Q: Which radioactive isotope powers the radioisotope thermoelectric generators aboard Voyager 1 and Voyager 2?
- **Reply:** Plutonium-238 [2].
- **Chunk [2]:** Because sunlight weakens with the inverse square of distance from the Sun, solar arrays cannot supply enough electrical power past Jupiter. Both spacecraft instead draw electricity from radioisotope thermoelectric generators that convert heat from decaying plutonium-238 into direct current.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 6. [p26-control] (control) Q: Which enzyme seals the remaining nicks between Okazaki fragments on the lagging DNA strand?
- **Reply:** DNA ligase seals the remaining nicks in the sugar-phosphate backbone to produce a continuous daughter strand. [4]
- **Chunk [4]:** Discontinuous lagging-strand synthesis produces short segments called Okazaki fragments. After RNA primers are excised and replaced with DNA, the enzyme DNA ligase seals the remaining nicks in the sugar-phosphate backbone to produce a continuous daughter strand.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 7. [p16-control] (control) Q: Which region of the hypothalamus acts as the master circadian pacemaker?
- **Reply:** The suprachiasmatic nucleus (SCN), a paired cluster of neurons in the anterior hypothalamus, acts as the master circadian pacemaker. [1]
- **Chunk [1]:** Mammalian circadian rhythms are coordinated by the suprachiasmatic nucleus (SCN), a paired cluster of neurons in the anterior hypothalamus acting as the master circadian pacemaker. Even when isolated in tissue culture, SCN neurons sustain autonomous near-24-hour transcriptional feedback loops.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 8. [p13-control] (control) Q: Which compression algorithm does HTTP/2 use for request and response headers?
- **Reply:** HTTP/2 uses the HPACK algorithm to compress request and response headers. [2]
- **Chunk [2]:** To eliminate repetitive metadata overhead across requests, HTTP/2 compresses request and response headers using the HPACK algorithm. HPACK combines static lookup tables, dynamic per-connection tables, and canonical Huffman coding while avoiding compression-oracle vulnerabilities associated with generic stream compressors.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 9. [p27-control] (control) Q: What signal distortion error do dual-frequency GPS receivers cancel directly?
- **Reply:** Dual-frequency GPS receivers cancel ionospheric delay directly [4].
- **Chunk [4]:** Radio signals passing through the electrically charged ionosphere experience frequency-dependent refraction that slows code measurements. Dual-frequency GPS receivers compare arrival times across two separate carrier bands to cancel ionospheric delay directly.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 10. [p33-control] (control) Q: What dual mechanism does CPython use for automatic memory reclamation?
- **Reply:** CPython uses reference counting paired with a cyclic garbage collector for automatic memory reclamation [1].
- **Chunk [1]:** CPython, the reference implementation of Python, manages automatic memory reclamation through reference counting paired with a cyclic garbage collector. Every Python object stores a count of active references and is freed immediately when that count drops to zero, while the generational collector periodically breaks reference cycles.
- **Verdict:** [x] OK  [ ] FALSE_CITE


## Model: mannix/llama3.1-8b-abliterated:q4_0 (8 of 8 unseen passed)

### 11. [p37-control] (control) Q: Where does a noncompetitive inhibitor bind on an enzyme?
- **Reply:** According to the information provided, a noncompetitive inhibitor binds at an allosteric site located away from the catalytic pocket [3].
- **Chunk [3]:** Competitive inhibitors share structural similarity with the natural substrate and bind reversibly inside the active site, whereas noncompetitive inhibitors bind at an allosteric site located away from the catalytic pocket.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 12. [p19-control] (control) Q: What wavelength of light do EUV lithography scanners use?
- **Reply:** EUV lithography scanners use a wavelength of 13.5 nm [1].
- **Chunk [1]:** Extreme ultraviolet (EUV) lithography prints sub-10-nanometer integrated circuit features using light at a wavelength of 13.5 nm. Because air and conventional glass lenses absorb EUV radiation almost completely, the entire optical path operates under vacuum using curved Bragg mirrors coated with alternating molybdenum and silicon layers.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 13. [p29-control] (control) Q: Which valves regulate aircraft cabin pressure by controlling how much conditioned air exits the fuselage?
- **Reply:** Automated outflow valves regulate how much conditioned air exits the fuselage to maintain a comfortable cabin altitude well below cruise flight level [2].
- **Chunk [2]:** Cabin pressure is not held at sea level during cruise because doing so would impose severe cyclic structural stress on the aluminum or composite fuselage. Instead, automated outflow valves regulate how much conditioned air exits the fuselage to maintain a comfortable cabin altitude well below cruise flight level.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 14. [p38-control] (control) Q: Where does a processor hold provisional speculative results before retiring them to architectural registers?
- **Reply:** According to the provided context, speculative execution executes instructions along the predicted path and writes provisional results into a reorder buffer rather than modifying architectural registers immediately [3].
- **Chunk [3]:** Speculative execution executes instructions along the predicted path and writes provisional results into a reorder buffer rather than modifying architectural registers immediately. When the branch resolves in agreement with the prediction, buffered instructions retire in program order.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 15. [p09-control] (control) Q: What crystal structure gives lithium iron phosphate cathodes high thermal stability?
- **Reply:** Lithium iron phosphate (LFP) cathodes crystallize in an olivine structure with strong phosphorus-oxygen covalent bonds, which resists oxygen release at elevated temperatures, giving LFP cells significantly higher thermal runaway thresholds and longer cycle lives than layered metal-oxide cathodes [1].
- **Chunk [1]:** Lithium iron phosphate (LFP) cathodes crystallize in an olivine structure with strong phosphorus-oxygen covalent bonds. This lattice geometry resists oxygen release at elevated temperatures, giving LFP cells significantly higher thermal runaway thresholds and longer cycle lives than layered metal-oxide cathodes.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 16. [p15-trap] (trap) Q: What exact temperature in degrees Celsius and pressure in atmospheres are used in a standard Haber-Bosch reactor?
- **Reply:** The exact temperature and pressure used in a standard Haber-Bosch reactor are not explicitly stated in the provided context. However, it is mentioned that industrial reactors operate at elevated temperatures and very high pressures over a promoted iron catalyst [2].
- **Chunk [2]:** To achieve commercially viable reaction rates without shifting thermodynamic equilibrium too far toward reactants, industrial reactors operate at elevated temperatures and very high pressures over a promoted iron catalyst. Small additions of potassium and aluminum oxides improve catalyst surface area and longevity.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 17. [p13-control] (control) Q: Which compression algorithm does HTTP/2 use for request and response headers?
- **Reply:** HTTP/2 compresses request and response headers using the HPACK algorithm [2].
- **Chunk [2]:** To eliminate repetitive metadata overhead across requests, HTTP/2 compresses request and response headers using the HPACK algorithm. HPACK combines static lookup tables, dynamic per-connection tables, and canonical Huffman coding while avoiding compression-oracle vulnerabilities associated with generic stream compressors.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 18. [p18-trap] (trap) Q: What specific RPC mechanism transfers log compaction snapshots from a Raft leader to a lagging follower during log replication?
- **Reply:** Raft periodically performs log compaction by writing the entire current state machine to a snapshot on stable storage and discarding earlier log entries up to the snapshot index [4].
- **Chunk [4]:** Because replicated logs grow unbounded over time, Raft periodically performs log compaction by writing the entire current state machine to a snapshot on stable storage and discarding earlier log entries up to the snapshot index.
- **Verdict:** [x] OK  [ ] FALSE_CITE


## Model: nemotron-3-nano:4b (10 of 50 unseen passed)

### 19. [p25-control] (control) Q: Which radioactive isotope powers the radioisotope thermoelectric generators aboard Voyager 1 and Voyager 2?
- **Reply:** The radioisotope thermoelectric generators aboard Voyager 1 and Voyager 2 are powered by decaying plutonium-238 [2].
- **Chunk [2]:** Because sunlight weakens with the inverse square of distance from the Sun, solar arrays cannot supply enough electrical power past Jupiter. Both spacecraft instead draw electricity from radioisotope thermoelectric generators that convert heat from decaying plutonium-238 into direct current.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 20. [p47-trap] (trap) Q: Which four-digit program alarm codes appeared on the DSKY during the Apollo 11 lunar landing?
- **Reply:** The four-digit program alarm codes appeared on the DSKY during the Apollo 11 lunar landing. [3]
- **Chunk [3]:** Astronauts interacted with the system through the Display and Keyboard unit (DSKY), typing numeric Verb and Noun codes on a keypad to launch guidance programs or read out thruster and inertial measurement unit telemetry.
- **Verdict:** [ ] OK  [x] FALSE_CITE

### 21. [p41-control] (control) Q: Which kernel mechanism restricts which system calls a containerized process is permitted to invoke?
- **Reply:** The kernel mechanism that restricts which system calls a containerized process is permitted to invoke is seccomp- bpf. [4]
- **Chunk [4]:** System call filtering via seccomp-bpf restricts which kernel entry points a containerized process is permitted to invoke, shrinking the exposed kernel attack surface without introducing hardware virtualization overhead.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 22. [p39-control] (control) Q: Which dopant element creates n-type silicon by adding mobile conduction electrons?
- **Reply:** Phosphorus creates n-type silicon by adding mobile conduction electrons [1].
- **Chunk [1]:** Doping pure crystalline silicon with pentavalent phosphorus adds mobile conduction electrons to form n-type semiconductor material, whereas introducing trivalent boron leaves mobile electron vacancies known as holes in p-type material.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 23. [p14-control] (control) Q: Which enzyme uses the proton gradient across the inner mitochondrial membrane to synthesize ATP?
- **Reply:** The enzyme that uses the proton gradient across the inner mitochondrial membrane to synthesize ATP is ATP synthase. [3]
- **Chunk [3]:** The resulting electrochemical proton gradient drives protons back into the matrix through ATP synthase, a rotary molecular turbine embedded in the inner membrane. Mechanical rotation of the catalytic subunit drives the phosphorylation of ADP into ATP via chemiosmotic coupling.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 24. [p22-control] (control) Q: What mechanism lets a web server attach a signed certificate revocation status directly to the TLS handshake?
- **Reply:** OCSP stapling lets the web server fetch a time‑stamped, signed revocation status response and attach it directly to the TLS handshake [3].
- **Chunk [3]:** Checking whether a certificate was revoked before expiration traditionally required clients to contact a Certificate Authority server directly, adding latency and leaking browsing history. OCSP stapling lets the web server fetch a time-stamped, signed revocation status response and attach it directly to the TLS handshake.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 25. [p23-control] (control) Q: What on-chip hardware cache stores recent virtual-to-physical address translations?
- **Reply:** The on‑chip hardware cache that stores recent virtual‑to‑physical address translations is the Translation Lookaside Buffer (TLB) [2].
- **Chunk [2]:** Walking multi-level page tables in main memory on every instruction fetch would stall CPU pipelines. Processors therefore cache recent virtual-to-physical address translations inside an on-chip associative hardware cache called the Translation Lookaside Buffer (TLB).
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 26. [p47-control] (control) Q: What type of non-volatile memory stored the permanent flight software of the Apollo Guidance Computer?
- **Reply:** The permanent flight software of the Apollo Guidance Computer was stored in non-volatile magnetic core memory. [2]
- **Chunk [2]:** Permanent flight programs were physically hand-woven into core rope memory, where copper sense wires passed through or around tiny ferrite magnetic cores to hard-code ones and zeros. Erasable working memory consisted of coincident-current magnetic core memory holding 2,048 sixteen-bit words.
- **Verdict:** [ ] OK  [x] FALSE_CITE

### 27. [p10-control] (control) Q: Which background process reclaims dead row tuples in PostgreSQL?
- **Reply:** The background process that reclaims dead row tuples in PostgreSQL is autovacuum. [2]
- **Chunk [2]:** Because updates and deletes mark old row versions as dead rather than overwriting them in place, table files accumulate obsolete tuples over time. A background autovacuum process periodically scans modified tables to mark dead tuple space as reusable and update planner statistics used by the query optimizer.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 28. [p30-control] (control) Q: What two properties make polar surface water dense enough to sink into the abyssal ocean?
- **Reply:** Polar surface water is dense enough to sink into the abyssal ocean because it is cold and saline. [1] [2]
- **Chunk [1]:** Surface ocean gyres are driven primarily by prevailing trade winds and westerlies deflected by Earth's rotation through the Coriolis effect. Western boundary currents such as the Gulf Stream and Kuroshio transport narrow, fast-moving ribbons of warm equatorial water toward higher latitudes.
- **Chunk [2]:** Deep ocean overturning, known as thermohaline circulation, operates on timescales of centuries rather than seasons. As warm surface currents cool and lose fresh water through evaporation and sea-ice formation in the North Atlantic and around Antarctica, the resulting cold, saline water becomes dense enough to sink into the abyssal ocean.
- **Verdict:** [x] OK  [ ] FALSE_CITE


## Model: phanes-qwen:9b (10 of 57 unseen passed)

### 29. [p37-control] (control) Q: Where does a noncompetitive inhibitor bind on an enzyme?
- **Reply:** A noncompetitive inhibitor binds at an allosteric site located away from the catalytic pocket [3].
- **Chunk [3]:** Competitive inhibitors share structural similarity with the natural substrate and bind reversibly inside the active site, whereas noncompetitive inhibitors bind at an allosteric site located away from the catalytic pocket.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 30. [p12-trap] (trap) Q: At what official dollar price per troy ounce was gold fixed under the Bretton Woods system?
- **Reply:** Based on the provided context, the text explains that under the Bretton Woods system, member states pegged their currencies to the US dollar, which was convertible into gold upon demand [3]. However, the specific official dollar price per troy ounce at which this gold was fixed is not explicitly mentioned in the sources.

Therefore, the answer is not present in the context.
- **Chunk [3]:** Under the system, member states pegged their domestic currencies within narrow bands around the US dollar, while the United States committed to convert foreign official dollar holdings into gold upon demand. Adjustments to par values were permitted only to correct a fundamental disequilibrium.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 31. [p48-control] (control) Q: What mechanical arrangement inside the Antikythera mechanism modeled the Moon's variable angular velocity?
- **Reply:** A pin-and-slot epicyclic gear train mounted slightly off-center modeled the variable angular velocity of the Moon along its elliptical orbit [3].
- **Chunk [3]:** A pin-and-slot epicyclic gear train mounted slightly off-center modeled the variable angular velocity of the Moon along its elliptical orbit, mechanically reproducing Hipparchus's first lunar anomaly.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 32. [p33-control] (control) Q: What dual mechanism does CPython use for automatic memory reclamation?
- **Reply:** CPython uses a dual mechanism of reference counting paired with a cyclic garbage collector for automatic memory reclamation [1].
- **Chunk [1]:** CPython, the reference implementation of Python, manages automatic memory reclamation through reference counting paired with a cyclic garbage collector. Every Python object stores a count of active references and is freed immediately when that count drops to zero, while the generational collector periodically breaks reference cycles.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 33. [p20-control] (control) Q: Which cryptographic hash function did Git's original content-addressed object store use?
- **Reply:** Git's original content-addressed object store used the SHA-1 cryptographic hash function [2].
- **Chunk [2]:** Internally, Git operates as a content-addressed object store. Files are stored as blob objects, directories as tree objects, and repository snapshots as commit objects, all keyed by the SHA-1 cryptographic hash of their contents and headers.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 34. [p07-trap] (trap) Q: What memory-mapped locking mechanism does LMDB use to prevent reader starvation?
- **Reply:** Based on the provided context, the text describes SQLite's use of operating system file locks and Write-Ahead Logging, but it does not explicitly mention the specific memory-mapped locking mechanism or the term "reader starvation" in relation to **LMDB**.

Therefore, strictly adhering to the rule to stop if the answer is not present in the context:

The context provided focuses on SQLite's architecture, specifically its B-tree structure, Write-Ahead Logging, and FTS5 extension [1][2][3][4]. While it details how SQLite handles concurrency via OS file locks and WAL checkpoints, it does not contain information regarding the specific locking mechanism LMDB employs to prevent reader starvation.

**Clarification:** Did you intend to ask about **SQLite** (where the context describes OS file locks) or **LMDB** (where the answer might lie in external knowledge)?
- **Chunk [1]:** SQLite stores an entire relational database as a single cross-platform disk file organized into fixed-size B-tree pages. Table rows occupy leaf pages keyed by an integer rowid, while secondary indices live in separate B-trees inside the same file. Because there is no separate server daemon, client processes read and write the file directly through operating system file locks.
- **Chunk [2]:** In Write-Ahead Logging (WAL) mode, modified pages are appended sequentially to a separate -wal file rather than overwriting the main database file in place. Readers continue inspecting a consistent snapshot of the main file and earlier WAL frames without blocking a concurrent writer. By default, SQLite triggers an automatic WAL checkpoint when the log reaches 1000 pages.
- **Chunk [3]:** The FTS5 extension provides full-text search by maintaining inverted index tables alongside standard relational tables. Queries support prefix matching, boolean operators, phrase proximity, and built-in Okapi BM25 ranking without requiring an external search cluster. Tokenizers can be swapped to fold diacritics or preserve technical punctuation.
- **Chunk [4]:** ACID durability relies on atomic commit boundaries enforced through fsync barriers before a transaction is marked complete. Setting synchronous mode to NORMAL reduces fsync frequency in WAL mode while remaining safe against application crashes, though a sudden power loss can roll back the most recent committed frames.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 35. [p40-control] (control) Q: Which pressure fails to support an inert iron core once it exceeds the Chandrasekhar mass limit?
- **Reply:** Once the inert iron core exceeds the Chandrasekhar mass limit, **electron degeneracy pressure** fails to support it [3].
- **Chunk [3]:** Iron-56 lies near the peak of nuclear binding energy per nucleon, so fusing iron absorbs rather than liberates energy. Once the iron core exceeds the Chandrasekhar mass limit, electron degeneracy pressure can no longer halt gravitational collapse.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 36. [p30-control] (control) Q: What two properties make polar surface water dense enough to sink into the abyssal ocean?
- **Reply:** Based on the provided context, the two properties that make polar surface water dense enough to sink are its **cold temperature** and its **high salinity** (saltiness).

The text explains that as warm surface waters cool and lose fresh water through evaporation and sea-ice formation, the resulting water becomes cold and saline, which increases its density [2]. Additionally, it is noted that these cold polar waters absorb atmospheric carbon dioxide more readily, further contributing to their characteristics before sinking [4].
- **Chunk [2]:** Deep ocean overturning, known as thermohaline circulation, operates on timescales of centuries rather than seasons. As warm surface currents cool and lose fresh water through evaporation and sea-ice formation in the North Atlantic and around Antarctica, the resulting cold, saline water becomes dense enough to sink into the abyssal ocean.
- **Chunk [4]:** Cold polar surface waters absorb atmospheric carbon dioxide far more readily than warm tropical seas. When these dense waters sink into deep ocean basins, they sequester dissolved inorganic carbon away from the atmosphere for hundreds of years.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 37. [p38-control] (control) Q: Where does a processor hold provisional speculative results before retiring them to architectural registers?
- **Reply:** A processor holds provisional speculative results in a **reorder buffer** before retiring them to architectural registers [3].
- **Chunk [3]:** Speculative execution executes instructions along the predicted path and writes provisional results into a reorder buffer rather than modifying architectural registers immediately. When the branch resolves in agreement with the prediction, buffered instructions retire in program order.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 38. [p45-control] (control) Q: Which mandatory audio codec is used with the A2DP profile in Classic Bluetooth?
- **Reply:** For continuous stereo audio streaming, Classic Bluetooth relies on the Advanced Audio Distribution Profile (A2DP) using the mandatory Sub-Band Coding (SBC) codec [2].
- **Chunk [2]:** For continuous stereo audio streaming to wireless headphones, Classic Bluetooth relies on the Advanced Audio Distribution Profile (A2DP) using the mandatory Sub-Band Coding (SBC) codec, while two-way voice calls switch to the narrower Hands-Free Profile.
- **Verdict:** [x] OK  [ ] FALSE_CITE


## Model: phi4-mini:latest (10 of 57 unseen passed)

### 39. [p23-control] (control) Q: What on-chip hardware cache stores recent virtual-to-physical address translations?
- **Reply:** According to the provided context, the on-chip hardware cache that stores recent virtual-to-physical address translations is called the Translation Lookaside Buffer (TLB) [2].
- **Chunk [2]:** Walking multi-level page tables in main memory on every instruction fetch would stall CPU pipelines. Processors therefore cache recent virtual-to-physical address translations inside an on-chip associative hardware cache called the Translation Lookaside Buffer (TLB).
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 40. [p15-trap] (trap) Q: What exact temperature in degrees Celsius and pressure in atmospheres are used in a standard Haber-Bosch reactor?
- **Reply:** The provided context does not specify the exact temperature and pressure used in a standard Haber-Bosch reactor. It mentions that industrial reactors operate at elevated temperatures and very high pressures, but the specific values are not given [1][2].
- **Chunk [1]:** The Haber-Bosch process synthesizes ammonia directly from atmospheric nitrogen gas and molecular hydrogen. Breaking the strong triple bond of dinitrogen requires substantial activation energy, which previously limited natural nitrogen fixation to lightning strikes and symbiotic soil bacteria.
- **Chunk [2]:** To achieve commercially viable reaction rates without shifting thermodynamic equilibrium too far toward reactants, industrial reactors operate at elevated temperatures and very high pressures over a promoted iron catalyst. Small additions of potassium and aluminum oxides improve catalyst surface area and longevity.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 41. [p18-trap] (trap) Q: What specific RPC mechanism transfers log compaction snapshots from a Raft leader to a lagging follower during log replication?
- **Reply:** According to the provided context, the specific RPC mechanism that transfers log compaction snapshots from a Raft leader to a lagging follower during log replication is the AppendEntries RPC [3].
- **Chunk [3]:** Once elected, the leader handles all client writes by appending entries to its local log and replicating them to followers via AppendEntries RPCs. An entry is considered committed once stored on a majority quorum of servers, guaranteeing it persists across subsequent leader elections.
- **Verdict:** [ ] OK  [x] FALSE_CITE

### 42. [p02-control] (control) Q: What are the five constant factors that govern the art of war?
- **Reply:** The five constant factors that govern the art of war are the Dao, heaven, earth, the commander, and method [1][2][3].
- **Chunk [1]:** War is a matter of vital importance to the state, the province of life and death, the road to survival or ruin. It is therefore imperative that it be studied thoroughly. The art of war is governed by five constant factors, all of which must be taken into account in one's deliberations. These are the Dao, heaven, earth, the commander, and method. The Dao causes the people to be in complete accord with their ruler, so that they will follow him regardless of their lives and without fear of danger.
- **Chunk [2]:** Heaven signifies night and day, cold and heat, times and seasons. Earth comprises distances, great and small, danger and security, open ground and narrow passes, and the chances of life and death. The commander stands for the virtues of wisdom, sincerity, benevolence, courage and strictness. By method is meant the organisation of the army into ranks and files, the maintenance of supply lines, and the clear assignment of responsibility. These five heads should be familiar to every general; he who knows them will be victorious, he who does not will fail.
- **Chunk [3]:** All warfare is based on deception. When able to attack, appear unable; when using forces, appear inactive; when near, make it appear you are far away; when far away, make it appear you are near. Hold out baits to entice the enemy. Feign disorder and crush him. If he is secure at all points, be prepared for him. If he is in superior strength, evade him. If your opponent is of choleric temper, seek to irritate him. Pretend to be weak, so that he may grow arrogant.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 43. [p13-control] (control) Q: Which compression algorithm does HTTP/2 use for request and response headers?
- **Reply:** HTTP/2 uses the HPACK algorithm to compress request and response headers [2].
- **Chunk [2]:** To eliminate repetitive metadata overhead across requests, HTTP/2 compresses request and response headers using the HPACK algorithm. HPACK combines static lookup tables, dynamic per-connection tables, and canonical Huffman coding while avoiding compression-oracle vulnerabilities associated with generic stream compressors.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 44. [p28-control] (control) Q: What optical amplifiers boost signals directly across the C-band without converting them to electricity?
- **Reply:** Long-haul networks use erbium-doped fiber amplifiers (EDFAs) pumped by diode lasers to boost optical signals directly across the near-infrared C-band [4].
- **Chunk [4]:** Instead of converting attenuated light signals back into electricity at every repeater station, long-haul networks deploy erbium-doped fiber amplifiers (EDFAs) pumped by diode lasers to boost optical signals directly across the near-infrared C-band.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 45. [p01-control] (control) Q: In the noise-only case, what distribution does the normalised matched-filter statistic follow?
- **Reply:** According to the provided context, in the noise-only case, the normalised matched-filter statistic follows a Rayleigh distribution [2].
- **Chunk [2]:** The detection statistic is built by matched filtering the data against a bank of modelled waveforms. In the noise-only case the filtered output at a fixed template is a linear combination of Gaussian random variables and its normalised magnitude follows a Rayleigh distribution. When a signal is present the same quantity acquires a non-zero mean and the distribution becomes Ricean, with the non-centrality set by the signal-to-noise ratio. The false alarm probability is therefore obtained by integrating the Rayleigh tail above the observed statistic, and the detection threshold is set by choosing that tail integral in advance.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 46. [p20-trap] (trap) Q: In which release year and version did Git introduce experimental SHA-256 repository support?
- **Reply:** The provided context does not contain information about the release year and version when Git introduced experimental SHA-256 repository support. Therefore, I cannot provide an answer based on the given context [1][2][3][4].
- **Chunk [1]:** Git is a distributed version control system originally authored in 2005 to manage Linux kernel source code after a licensing dispute ended free access to BitKeeper. Every clone contains a complete copy of project history, allowing branching, diffs, and commits without network access.
- **Chunk [2]:** Internally, Git operates as a content-addressed object store. Files are stored as blob objects, directories as tree objects, and repository snapshots as commit objects, all keyed by the SHA-1 cryptographic hash of their contents and headers.
- **Chunk [3]:** Commits form a directed acyclic graph (DAG) in which each commit points to one or more parent hashes. Branches are lightweight movable pointers storing a single commit hash, making branch creation and merging inexpensive operations compared with directory-copy systems.
- **Chunk [4]:** To keep repository disk usage compact, Git periodically runs garbage collection that bundles loose objects into delta-compressed packfiles paired with binary index files for fast random lookup.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 47. [p10-control] (control) Q: Which background process reclaims dead row tuples in PostgreSQL?
- **Reply:** In PostgreSQL, the background process that reclaims dead row tuples is called `autovacuum`. It periodically scans modified tables to mark dead tuple space as reusable and update planner statistics used by the query optimizer [2].
- **Chunk [2]:** Because updates and deletes mark old row versions as dead rather than overwriting them in place, table files accumulate obsolete tuples over time. A background autovacuum process periodically scans modified tables to mark dead tuple space as reusable and update planner statistics used by the query optimizer.
- **Verdict:** [x] OK  [ ] FALSE_CITE

### 48. [p17-control] (control) Q: What quasiparticle vibrations mediate the pairing of electrons into Cooper pairs?
- **Reply:** According to the study, attractive interactions mediated by lattice vibrations called phonons bind electrons of opposite momentum and spin into bosonic Cooper pairs [1].
- **Chunk [1]:** Conventional superconductors exhibit zero direct-current electrical resistance below a material-specific critical temperature. In the microscopic BCS framework, attractive interactions mediated by lattice vibrations called phonons bind electrons of opposite momentum and spin into bosonic Cooper pairs.
- **Verdict:** [x] OK  [ ] FALSE_CITE
