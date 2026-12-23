# แผนการทำงานแบบ 3 Agent — Pool Studio (AR01)

- **วันที่จัดทำ:** 23 ธ.ค. 2026
- **อ้างอิงผลตรวจล่าสุด:** `genarator_ar` Commit `afbf095` | ผลทดสอบล่าสุด `steel-all.log` (**159 test files / 2,960 tests passed**)
- **คะแนนประเมินงานล่าสุด:** **76 / 100 (เกรด B+)**
  - ความครบถ้วนตาม Roadmap: `7.8/10` | สถาปัตยกรรมและโค้ด: `8.0/10` | การทดสอบและยืนยันผล: `7.5/10` | UX & มาตรฐานไทย: `8.5/10` | Git Hygiene & การส่งมอบ: `5.5/10`
- **เอกสารอ้างอิง:** [2026-12-20-worklog-ar01.md](2026-12-20-worklog-ar01.md), [2026-12-20-ar01-next-roadmap.md](2026-12-20-ar01-next-roadmap.md), [2026-12-19-pool-studio.md](2026-12-19-pool-studio.md), [2026-12-19-pool-studio-bim.md](2026-12-19-pool-studio-bim.md), [module-properties-th.md](module-properties-th.md)

---

## 1. ประเด็นสำคัญที่ตรวจพบก่อนเริ่ม Sprint 0

1. **ซอร์สโค้ด `opencalque/` ยังไม่อยู่บน GitHub:** รีโพ `genarator_ar` เก็บเฉพาะเอกสาร/ล็อก/ไฟล์ตัวอย่าง โค้ดจริงอยู่ที่เครื่อง Local (`C:\Users\jhinb\.genarator_ar\opencalque`, สาขา `codex/project-tree`) และยังไม่ได้แยก `git commit` ตามหมวด
2. **React Duplicate Key Warning:** ใน `steel-browser.log` พบ `Encountered two children with the same key ... col` หลายครั้งระหว่างใช้งาน Rebar / BIM Properties UI
3. **โครงสร้างชั้นในไฟล์ตัวอย่าง `PoolHouse-Phase1.opencalque`:**
   - `level_0l9tw3jt2j` (`Level 0` ใต้ `page_1`) มี `height: 3000, slab: 200` (รวม floor-to-floor = `3200 mm` ซึ่งตรงกับ `z: 3200` ใน `PoolHouse.pool.json` ขณะที่ข้อความป้ายใน `poolplan.py` เขียน `+3.00 m` โดยไม่รวมความหนาพื้น)
   - มี `level_po92ac9cz8` (`Level 1` ใต้ `page_1`) ที่มีผนังคัดลอก 45 เส้นโดยไม่มีห้อง ทำให้ใน Project Tree แสดง 3 ชั้น (`ชั้น 1 · Level 0`, `ชั้น 2 · Level 1`, `ชั้น 2`) — ต้องตรวจสอบและจัดระเบียบ Fixture โดยไม่กระทบ test เดิม
4. **การรวมตรวจสอบ 2 สายงานเดิม:** ภาพฝั่ง BIM/Rebar (`Pool-BIM.png`, `Rebar-Stage.png`) ยังแสดงหน่วย Imperial (`ft/in`), มีแผง `Structure` และ AI Panel เดิม — ต้องยืนยันหลังรวมกับสาย UX AR01 (หน่วย `m.`, Monochrome, ซ่อน `Structure`, 3D 2 ชั้น, Auto-Tag)
5. **Test ที่ค้างอยู่:** `packages/core/test/fillarea.test.ts` เคย flaky (`3480ms > 3000ms` ใน `bim-tests.log`), ยังไม่ได้รัน Playwright `e2e/project-tree.e2e.ts`, ยังไม่ได้ตรวจไฟล์ DWG ในโปรแกรม CAD ปลายทาง และยังค้างหมวด Command-ready / Shortcuts (6 ข้อใน `2026-12-19-pool-studio.md`)

---

## 2. การแบ่งบทบาทและเขตไฟล์ขาดระดับโฟลเดอร์ (Zero-Conflict 3-Agent Ownership)

ออกแบบให้แต่ละ Agent ถือสิทธิ์ขาดคนละเลเยอร์ **ไม่มีไฟล์ซ้อนทับกัน**:

| หัวข้อ | Agent 1 — **BIM Core & Engine** | Agent 2 — **Studio UI & AR01 UX** | Agent 3 — **Desktop CLI, QA/E2E & Release** |
|---|---|---|---|
| **เป้าหมายหลัก** | ลอจิกคำนวณ BIM, Multi-Module, Placements, Clash/Coordination, Takeoff/BOQ, Rebar/BBS Math และ Core Schema/Types | หน้าจอ React UI/Panels, ผสาน AR01 Monochrome/Metric UX + BIM UI, Command/Shortcuts, แก้ UI Bug, ปรับ Label ไทย/อังกฤษ | Electron Main/Preload IPC, CADCraft/BIMCraft CLI (DWG/IFC4/GLB), Warehouse Assets, Git Sync, Playwright E2E, Visual QA และตัวติดตั้ง Windows AR01 |
| **สาขา Git** | `agent1/bim-core` | `agent2/studio-ui` | `agent3/desktop-qa-release` |
| **โฟลเดอร์ที่ถือสิทธิ์ขาด** | `packages/core/**`<br>`PoolHouse.pool.json` & BIM core fixtures | `apps/web/**` | `apps/desktop/**`<br>`packages/warehouse/**`<br>`e2e/**`<br>`docs/superpowers/plans/**`, `.gitignore` |

### กติกาการเชื่อมต่อข้ามเลเยอร์และลำดับ Merge (Contract-First Protocol)
1. **Core Contract (`packages/core/src/index.ts`, `schema.ts`):** เป็นสิทธิ์ของ **Agent 1** — กำหนด Type/Export และ merge ลง `codex/project-tree` เป็นลำดับที่ 1
2. **Desktop IPC Contract (`apps/desktop/src/main/index.ts`, `preload/index.ts` ↔ `apps/web/src/platform.ts`):**
   - **Agent 3** เป็นเจ้าของฝั่ง Electron (`main/index.ts`, `preload/index.ts`) และประกาศชื่อ IPC channel + request/response type
   - **Agent 2** เป็นเจ้าของฝั่ง Web (`apps/web/src/platform.ts`, `App.tsx`) เพื่อเรียกใช้ IPC ตามสัญญาที่ Agent 3 ประกาศ
3. **ลำดับ Merge ทุกจบรอบ Sprint:**
   1. Merge `agent1/bim-core` → `codex/project-tree`
   2. `agent3/desktop-qa-release` rebase จาก `codex/project-tree` → merge ลง `codex/project-tree`
   3. `agent2/studio-ui` rebase จาก `codex/project-tree` → merge ลง `codex/project-tree`
   4. **Agent 3** รัน **Sprint Gate เต็มชุด** (`vitest` + `typecheck` + `electron-vite build` + smoke + Playwright E2E + screenshot) แล้วอัปเดต Worklog

---

## 3. แผนดำเนินการ 4 Sprint (3 Agent ขนานกัน)

### Sprint 0: Stabilize, Git Hygiene & Integration Gate *(เร่งด่วน — ทำก่อนเริ่มฟีเจอร์ใหม่)*
- [ ] **[Agent 1]** ตรวจโครงสร้าง `PoolHouse-Phase1.opencalque` (`level_po92ac9cz8` ที่มีผนัง 45 เส้น) และกำหนดมาตรฐานระดับ `z` ชั้น 2 (`3000 + slab 200 = 3200`) ให้สอดคล้องระหว่างโมเดล, `PoolHouse.pool.json` และ unit tests
- [ ] **[Agent 1]** ตรวจแก้ความ flaky ของ `packages/core/test/fillarea.test.ts` และเตรียม Type/Export Contract สำหรับ `project.ts`, `assembly.ts`, `placements.ts`
- [ ] **[Agent 2]** แก้ React duplicate key (`col`) ใน `BimProperties.tsx` / `RebarPreview.tsx` ให้ไม่มี warning ใน browser log
- [ ] **[Agent 2]** ตรวจและผสานสาย AR01 UX (หน่วย `m.`, ซ่อน `Structure`, Monochrome + 3 Accent, AI Connect Drawer, 3D Multi-Floor, Auto-Tag `ผ/พ/ฝ`) เข้ากับสาย BIM/Rebar ให้ไม่มีหน่วย Imperial ค้างหรือ Layout ซ้อนทับ
- [ ] **[Agent 3]** แยก `git commit` งานค้างทั้งหมดบน `codex/project-tree` ตามหมวด + push ซอร์สโค้ด `opencalque/` ขึ้น GitHub (ทำเป็นอันดับแรกเพื่อให้ Agent 1 และ 2 แตกสาขาต่อได้สะอาด)
- [ ] **[Agent 3]** รัน Playwright `e2e/project-tree.e2e.ts` ให้ผ่านจริง + รัน `cadcraft-smoke.cjs` + `electron-vite build` + ถ่ายภาพหน้าจอหลักฐานหลังรวม 2 สายงานเดิม + อัปเดต Worklog
- **Gate 0:** `vitest` ผ่าน 100% | `tsc --noEmit` 0 errors | `playwright project-tree.e2e.ts` ผ่าน | `electron-vite build` ผ่าน | โค้ด `opencalque/` ขึ้น GitHub เรียบร้อย

### Sprint 1: BIM Project, Reusable Placements & Command-Ready Shortcuts *(ระยะ 3.1–3.2 + ปิดค้างแผน 1)*
- [ ] **[Agent 1]** ปิดงาน `packages/core/src/bim/project.ts` และ `assembly.ts` (ทดสอบ `PoolHouse` 2 ชั้น 12+9 ห้อง = 255.70 ตร.ม. รวมสระ/ภายนอก เปิด–บันทึก–เปิดใหม่แล้วรหัสและพิกัดไม่เปลี่ยน)
- [ ] **[Agent 1]** สร้าง `packages/core/src/bim/placements.ts` + `placements.test.ts` (ต้นแบบห้องน้ำมีจุดต่อท่อ 2 จุด วาง 2 ชั้นหมุน 90°, อัปเดตรุ่น `1 → 2` เฉพาะจุด, rollback ได้, รายงาน override conflict)
- [ ] **[Agent 2]** ปิดงาน **Command-ready & Single-key Shortcuts** ครบ 6 ข้อใน [2026-12-19-pool-studio.md](2026-12-19-pool-studio.md) (`WALL`, `DOOR`, `WINDOW`, `LA`, `DIM`, โหมดปุ่มเดียว + `/`, `Ctrl+K`, ไม่รับคีย์ซ้อนระหว่างพิมพ์ไทย/กรอกตัวเลข)
- [ ] **[Agent 2]** สร้าง `apps/web/src/panels/ModuleLibrary.tsx` (สร้างต้นแบบ, วาง, อัปเดตรุ่น, ดู diff, ล็อกรุ่น, แยกสำเนา) และปรับป้ายไทย/อังกฤษใน `BimProperties.tsx` ให้สม่ำเสมอ
- [ ] **[Agent 3]** สร้าง `apps/desktop/src/main/project.ts` + เปิด IPC โหลด/บันทึก `.pool.json` ใน `main/index.ts` & `preload/index.ts` พร้อม unit test ฝั่ง desktop + เพิ่ม E2E ทดสอบ Command mode และ Module placement
- **Gate 1:** วาง/หมุน/อัปเดตรุ่น/rollback ชุดห้องน้ำผ่าน + พิมพ์คำสั่งได้ทันทีหลังสลับชั้นและล็อกเลเยอร์ + เปิด/บันทึก `.pool.json` ผ่าน Desktop IPC สำเร็จ

### Sprint 2: Coordination / Clash & Non-Duplicate Takeoff / BOQ *(ระยะ 3.3–3.4)*
- [ ] **[Agent 1]** สร้าง/ปิดงาน `packages/core/src/bim/coordination.ts` + `clash.ts` + tests (รวม `ARC + STR + E` บนจุดฐานเดียว, ตรวจท่อผ่านคาน 2 ขั้น AABB → รูปทรงละเอียด, เส้นทับในแปลนแต่ต่างระดับ Z ไม่แจ้งชนหลอก, งานแนวดิ่งแสดง 2 ชั้นแต่นับครั้งเดียว)
- [ ] **[Agent 1]** สร้าง `packages/core/src/bim/takeoff.ts` + `takeoff.test.ts` (ถอดปริมาณอ้าง `placementId` ป้องกันนับซ้ำแม้ปิดเลเยอร์หรือเปิดหลายวิว + สร้างข้อมูล CSV แยกอาคาร/ชั้น/สาขา/รุ่น)
- [ ] **[Agent 2]** สร้าง UI **Coordination & Clash Inspector** (แสดงคู่รหัส/ชั้น/ตำแหน่ง/รุ่น/ผู้รับผิดชอบ คลิกเพื่อซูมไปยังจุดชนใน 2D/3D)
- [ ] **[Agent 2]** สร้าง UI **Takeoff / BOQ Panel** + ปุ่ม Export CSV และเชื่อมการสลับโหมด `ตำแหน่ง / สาขา / โมดูล` ใน `ProjectTree.tsx`
- [ ] **[Agent 3]** เพิ่ม IPC บันทึกไฟล์รายงาน BOQ CSV ฝั่ง Desktop, ตรวจ/เพิ่มชิ้นส่วน MEP และสุขภัณฑ์ตัวอย่างใน `packages/warehouse/` สำหรับชุดทดสอบท่อผ่านคานและห้องน้ำ 2 ชั้น, และเขียน E2E ยืนยันปิดเลเยอร์แล้วยอด BOQ ไม่เปลี่ยน
- **Gate 2:** ปิดเลเยอร์แล้วยอด BOQ คงเดิม 100% + ทดสอบท่อผ่านคานและกรณีต่างระดับ Z ผ่านทั้ง Unit Test และ E2E

### Sprint 3: BIMCraft CLI (IFC4/GLB), Advanced Rebar/BBS & AR01 Windows Release *(ระยะ 4–5)*
- [ ] **[Agent 1]** อัปเกรด `packages/core/src/bim/rebar.ts` (เหล็กหลัก/ปลอกหลายโซน, ตรวจเหล็กออกนอกหน้าตัด/ทับกัน/ชนช่องเปิด, คำนวณตาราง **BBS** แยกความยาวแนวแกนกับความยาวตัดผลิต) + ตัวช่วยตรวจสอบความครบถ้วนของ IFC mapping (`wall/door/room/level`)
- [ ] **[Agent 2]** อัปเกรด `BimProperties.tsx` (แก้หลายชิ้นพร้อมกัน, แยกค่าสืบทอด/ค่าทับเฉพาะชิ้น, Apply = 1 Undo, Attach 9 จุดหน้าตัด + Home Story/Top Link), เพิ่มตาราง **BBS** ใน `RebarPreview.tsx`, และเพิ่มปุ่ม Export **IFC4 / GLB** ใน `ExportDialog.tsx`
- [ ] **[Agent 3]** สร้าง `apps/desktop/src/main/bimcraft.ts` + `bimcraft.test.ts` (ส่งออก/อ่านกลับ IFC4 + รายงานรายการแปลงไม่ได้ + ส่งออก GLB ไป Blender), เขียน `e2e/bim-project.e2e.ts` (เปิด–รวม–ค้นหา–บันทึก–เปิดใหม่), แพ็กตัวติดตั้ง Windows แบรนด์ **AR01 / Pool Studio** (`appId`, ไอคอน AR01, `LICENSE`, `THIRD-PARTY-NOTICES.txt`) และสรุปผลตรวจ DWG ในโปรแกรม CAD ปลายทาง
- **Gate 3 (Release Candidate):** ผ่าน `vitest` + `typecheck` + Playwright E2E ทั้งหมด + ทดสอบติดตั้งบน Windows เครื่องใหม่ได้ทั้งกรณีมีและไม่มี CADCraft/BIMCraft

---

## 4. เช็กลิสต์ตรวจรับก่อน Merge ทุก Sprint (Agent 3 เป็นผู้ปิด Gate)

```bash
# 1. Unit Tests ชุด core/bim และชุดทั้งหมด
pnpm exec vitest run packages/core/src/bim
pnpm exec vitest run

# 2. TypeScript Check ครบทุกแพ็กเกจ
pnpm typecheck

# 3. Build Desktop App
pnpm --filter @opencalque/desktop build

# 4. Smoke Test & Playwright E2E
node apps/desktop/scripts/cadcraft-smoke.cjs ../PoolHouse.opencalque
pnpm exec playwright test e2e/project-tree.e2e.ts
```

---

## 5. Prompt สั่งงานพร้อมใช้ (Copy-Paste สำหรับทั้ง 3 Agent — Sprint 0)

> **ลำดับเริ่ม Sprint 0:** ให้รัน **Agent 3 ข้อ 1** (แยก commit + push `codex/project-tree`) ก่อนเป็น baseline หรือให้ทั้ง 3 Agent แตกสาขาจาก commit เดียวกันทันทีหลัง Agent 3 จัด commit เสร็จ

### Prompt สำหรับ Agent 1 — BIM Core & Engine (`packages/core/`)
```text
คุณคือ Agent 1 (BIM Core & Calculation Engine) ของโครงการ Pool Studio / AR01
Workspace: C:\Users\jhinb\.genarator_ar\opencalque (สาขา agent1/bim-core แตกจาก codex/project-tree)
เอกสารอ้างอิงที่ต้องอ่านก่อนเริ่ม:
- AGENTS.md และ docs/ARCHITECTURE.md ใน opencalque/
- ../docs/superpowers/plans/2026-12-23-three-agent-plan.md
- ../docs/superpowers/plans/2026-12-20-worklog-ar01.md

ขอบเขตไฟล์ที่คุณถือสิทธิ์ขาด (ห้ามแตะ apps/web/**, apps/desktop/**, packages/warehouse/**, e2e/**):
- packages/core/**
- ../PoolHouse.pool.json และ BIM core fixtures

ภารกิจ Sprint 0 ของคุณ:
1. ตรวจสอบโครงสร้างชั้นใน ../PoolHouse-Phase1.opencalque (ซึ่งมี level_po92ac9cz8 คัดลอกผนัง 45 เส้นลอยอยู่ใต้ page_1) และตรวจสอบความสอดคล้องของระดับชั้น 2 (Level 0: height 3000 + slab 200 = 3200 ใน PoolHouse.pool.json เทียบกับข้อความ +3.00m) จากนั้นจัดทำข้อสรุปหรือปรับ fixture ให้ถูกต้องโดยไม่ทำให้ unit tests เดิมพัง
2. ตรวจสอบและลดความ flaky ของ packages/core/test/fillarea.test.ts ที่เคยช้าเกิน 3000ms (bim-tests.log)
3. ตรวจ packages/core/src/bim/{project,assembly,clash,rebar,schedule,special}.ts ที่ทำไว้ก่อนหน้า และเตรียม/ล็อก TypeScript Interface & Export Contract ใน packages/core/src/index.ts สำหรับ Sprint 1 (project.ts, assembly.ts, placements.ts)
4. รัน pnpm exec vitest run packages/core และ pnpm typecheck ให้ผ่าน 0 errors แล้วสรุปรายงานส่งมอบ + Contract Interface ให้ Agent 2 และ Agent 3
```

### Prompt สำหรับ Agent 2 — Studio UI & AR01 UX (`apps/web/`)
```text
คุณคือ Agent 2 (Studio UI & AR01 UX) ของโครงการ Pool Studio / AR01
Workspace: C:\Users\jhinb\.genarator_ar\opencalque (สาขา agent2/studio-ui แตกจาก codex/project-tree)
เอกสารอ้างอิงที่ต้องอ่านก่อนเริ่ม:
- AGENTS.md และ docs/ARCHITECTURE.md ใน opencalque/
- ../docs/superpowers/plans/2026-12-23-three-agent-plan.md
- ../docs/superpowers/plans/2026-12-20-worklog-ar01.md

ขอบเขตไฟล์ที่คุณถือสิทธิ์ขาด (ห้ามแตะ packages/core/**, apps/desktop/**, packages/warehouse/**, e2e/**):
- apps/web/**

ภารกิจ Sprint 0 ของคุณ:
1. แก้ React duplicate key warning ("Encountered two children with the same key ... col" ที่พบใน steel-browser.log) ใน BimProperties.tsx / RebarPreview.tsx หรือจุดที่ render รายการ Rebar/BIM node ให้ key ไม่ซ้ำ 100%
2. ตรวจสอบการผสานรวมของสาย AR01 UX (หน่วยเริ่มต้น m., ซ่อน Structure เป็น ON_DEMAND, ธีม Monochrome + 3 Accent, AI Connect Drawer, 3D Multi-Floor, Auto-Tag ผ/พ/ฝ) เข้ากับสาย BIM/Rebar (BimProperties + Rebar 3D X-Ray) ให้ทำงานร่วมกันได้สมบูรณ์ ไม่มีหน่วย Imperial ค้าง ไม่มีแถบซ้อนทับ
3. ปรับป้ายชื่อ/คำอธิบายภาษาไทย-อังกฤษใน BimProperties.tsx และ RebarPreview.tsx ให้สม่ำเสมอเป็นมาตรฐาน AR01
4. รัน vitest ฝั่ง apps/web และ pnpm typecheck ให้ผ่าน 0 errors แล้วสรุปรายการไฟล์ที่แก้และจุดรอ IPC/Core Contract สำหรับ Sprint 1
```

### Prompt สำหรับ Agent 3 — Desktop CLI, QA/E2E & Release (`apps/desktop/`, `packages/warehouse/`, `e2e/`, `docs/`)
```text
คุณคือ Agent 3 (Desktop CLI, QA/E2E & Release Integrator) ของโครงการ Pool Studio / AR01
Workspace: C:\Users\jhinb\.genarator_ar\opencalque (สาขา agent3/desktop-qa-release แตกจาก codex/project-tree)
เอกสารอ้างอิงที่ต้องอ่านก่อนเริ่ม:
- AGENTS.md และ docs/ARCHITECTURE.md ใน opencalque/
- ../docs/superpowers/plans/2026-12-23-three-agent-plan.md
- ../docs/superpowers/plans/2026-12-20-worklog-ar01.md

ขอบเขตไฟล์ที่คุณถือสิทธิ์ขาด (ห้ามแก้ packages/core/** และ apps/web/**):
- apps/desktop/**, packages/warehouse/**, e2e/**, ../docs/superpowers/plans/**

ภารกิจ Sprint 0 ของคุณ:
1. [ทำก่อนเพื่อน] ตรวจ git status ใน opencalque/ แยก git commit งานทั้งหมดบน codex/project-tree เป็นชุดสะอาดตามหมวด (CADCraft/ProjectTree, Thai Parametric, SheetManager/Phase1-2, AI/UX/AutoTag, BIM/Rebar) โดยไม่ commit ไฟล์ log/temp แล้ว push ขึ้น GitHub และแจ้ง commit hash ให้ Agent 1 & 2 แตกสาขา
2. รัน Playwright e2e/project-tree.e2e.ts ให้ผ่านจริง (ปรับ selector/assertion ใน e2e/ หากจำเป็นจากการซ่อน Structure หรือเปลี่ยนหน่วยเป็น m. โดยคงเกณฑ์รับงานเดิมครบถ้วน)
3. รัน node apps/desktop/scripts/cadcraft-smoke.cjs ../PoolHouse.opencalque และ pnpm --filter @opencalque/desktop build ให้ผ่าน 100%
4. หลังรวมงาน Sprint 0 จาก Agent 1 และ Agent 2 แล้ว ให้รัน Gate 0 เต็มชุด (vitest ทั้งหมด + typecheck + build + E2E) ถ่ายภาพหน้าจอหลักฐานยืนยันผลรวม AR01 UX + BIM/Rebar และอัปเดตสถานะใน ../docs/superpowers/plans/2026-12-20-worklog-ar01.md และ ../docs/superpowers/plans/2026-12-23-three-agent-plan.md
```
