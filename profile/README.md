<p align="center">
  <img src="https://raw.githubusercontent.com/Slightly-Autonomous/.github/main/profile/assets/banner.svg" alt="Slightly Autonomous. Personal research and fabrication systems. Build things. Build the things that build things." width="100%">
</p>

<p align="center"><sub><code>PERSONAL RESEARCH &amp; FABRICATION SYSTEMS</code> &nbsp;·&nbsp; <em>Human-directed. Machine-assisted. Continuously evolving.</em></sub></p>

Slightly Autonomous is an experiment in building a personal research and fabrication environment in which intelligence, software, machinery and physical infrastructure operate as parts of a single modular system.

A laboratory for building things, and for building the things that build things.

The objective is not simply to complete projects. It is to develop an environment in which each successive project becomes easier to imagine, design, manufacture, test and deploy. Every project is an opportunity to upgrade the laboratory itself.

<img src="https://raw.githubusercontent.com/Slightly-Autonomous/.github/main/profile/assets/divider.svg" alt="" width="100%">

### `01` &nbsp;Prime directive

**Build the machine that builds the next machine.**

- Automate what has already been understood.
- Modularize what can be reused.
- Instrument what can be measured.
- Document what has been learned.
- Retain human control over what matters.

No project should begin entirely from scratch. Every successful experiment should leave behind some combination of reusable intelligence, infrastructure, tooling or physical capability. Progress should compound.

### `02` &nbsp;System architecture

<img src="https://raw.githubusercontent.com/Slightly-Autonomous/.github/main/profile/assets/architecture.svg" alt="Command (S-00, the human) sets intent. Intent enters a loop: Intelligence (S-01) plans, Machinery (S-03) executes, Observation (S-04) measures, and what is learned returns. Every turn deposits reusable capability into Infrastructure (S-02)." width="100%">

| Designation | Subsystem | Function |
| :-- | :-- | :-- |
| `S-00` | Command | Human intent, objectives, orchestration and oversight |
| `S-01` | Intelligence | Reasoning, research, engineering, planning and autonomous agents |
| `S-02` | Infrastructure | Shared software, protocols, knowledge, simulation and automation |
| `S-03` | Machinery | Fabrication, electronics, robotics and physical execution |
| `S-04` | Observation | Sensing, instrumentation, verification and feedback |

These are not independent systems. They form a continuous loop between thought and physical reality: **intent → intelligence → execution → observation → learning.** The human works at the highest level of abstraction, defining objectives and making the consequential decisions. The machinery takes an increasing share of the implementation.

### `03` &nbsp;The compounding loop, on record

Every undertaking has two outputs: **the intended creation**, and **an improvement to the system that created it.**

Talos, a home security platform, needed two things the laboratory did not have: a way to design its circuit boards with an agent, and a way to check that its interface tells the truth. Each became a program of its own, built in parallel. Copperline now designs Talos's boards; watchingeye now checks Talos's web UI. Neither belongs to Talos: both are there for whatever is built next.

<img src="https://raw.githubusercontent.com/Slightly-Autonomous/.github/main/profile/assets/lineage.svg" alt="Talos needed circuit boards and a way to check its interface. Each became its own program, in parallel: Copperline designs Talos's boards, watchingeye checks Talos's web UI. Both carry forward to the next program." width="100%">

<!-- generated:programs sha=79a399ae2d43 -->
| | Program | What it is | Subsystems | Left behind |
| :-- | :-- | :-- | :-- | :-- |
| `SA-01` | [**talos**](https://github.com/Slightly-Autonomous/talos) | Local-first spatial security and automation platform: sensor nodes, a hub that owns every event, a deterministic digital twin | `S-03` `S-04` | Hardware contracts, a twin that runs production logic in CI, board tooling |
| `SA-02` | [**copperline**](https://github.com/Slightly-Autonomous/copperline) | A studio where a person and an AI agent design circuit boards together | `S-01` `S-03` | An agent interface to KiCad boards, reviewable board changes |
| `SA-03` | [**watchingeye**](https://github.com/Slightly-Autonomous/watchingeye) | Agentic UI verification: tells you when a UI lies, and hands you a test that proves it | `S-04` `S-02` | A seeded, model-free check that any agent-built web UI can run |
<!-- /generated:programs -->

In the drawing, a dashed line is a need going out and a solid line is the capability coming back.

Projects are temporary. Capabilities accumulate.

### `04` &nbsp;Intelligence layer

Computational systems that extend the laboratory's ability to reason, design and execute: multi-agent engineering and research, automated software development, generative mechanical and electrical design, simulation and digital twins, persistent institutional knowledge, automated verification and experimentation, and workflow orchestration.

Intelligence is treated as infrastructure, not as an isolated application.

### `05` &nbsp;Physical layer

A modular makerspace that turns digital intent into physical systems: additive and subtractive manufacturing, electronics design and assembly, embedded systems, robotics and mechatronics, sensor networks, automated measurement and test, machine interfaces and control.

Each machine is meant to become an addressable resource within a larger engineering environment. The distinction between software tooling and physical tooling should keep getting smaller.

### `06` &nbsp;Operating doctrine

| | |
| :-- | :-- |
| **Modularity over monoliths** | Components should be independently understandable, replaceable and extensible. |
| **Interfaces over assumptions** | Intelligence and machinery communicate through explicit, reusable contracts. |
| **Feedback over speculation** | Physical measurements and experimental results continuously inform computational reasoning. |
| **Automation over repetition** | Repeated work is a candidate for infrastructure. |
| **Capability over product** | The long-term value of a project includes everything it enables afterwards. |
| **Autonomy under direction** | The system may determine how to accomplish an objective. The human determines why. |

### `07` &nbsp;Mission scope

There is no single product roadmap. The laboratory explores whatever is interesting, useful, technically challenging or previously impractical, across computation, electronics, robotics, manufacturing, intelligent systems and their intersections.

The projects will change. The apparatus will remain, evolve and grow more capable.

<img src="https://raw.githubusercontent.com/Slightly-Autonomous/.github/main/profile/assets/divider.svg" alt="" width="100%">

```text
SYSTEM STATUS ........ UNDER CONTINUOUS CONSTRUCTION
HUMAN OVERSIGHT ...... ENABLED
AUTONOMY ............. SLIGHT
ACTIVE PROGRAMS ...... SA-01 TALOS · SA-02 COPPERLINE · SA-03 WATCHINGEYE
```

<p align="center"><em>The objective is not to remove the human from the loop. It is to move the human further up it.</em></p>
