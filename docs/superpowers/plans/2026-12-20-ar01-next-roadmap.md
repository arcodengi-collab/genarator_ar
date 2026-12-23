# แผนงานระยะถัดไป — Pool Studio (AR01)

**สถานะ ณ วันที่ 23 ธ.ค. 2026:**
- **เสร็จแล้ว:** แผนที่ 1 (DWG Export + Smoke Test `PoolHouse` + Project Tree + ทางลัด Desktop), ชุด Parametric เฟอร์นิเจอร์ไทย 25 ชิ้น (รวม GYM และครัวครบชุด), ชุดสัญลักษณ์ก่อสร้างไทย 24 ชิ้น (เอกสารแนบหน้า 5-9 ถึง 5-13), `thaiMaterials.ts` (Cut/Surface หน้า 5-9), `thai.titleblock.ar01` + `sheets.ts` (`SP / A / S / EE / SN / M`), ระยะที่ 1.1–1.2, ระยะที่ 2.1–2.2, AI Chat Panel + Presets, ค่าเริ่มต้นหน่วย `m.` / ซ่อน `Structure` / 3D Multi-Floor / Auto-Tag, และต้นแบบ Rebar 3D X-Ray (`2,960` tests passed)
- **แผนแบ่งงาน 3 Agent (เริ่มที่ Sprint 0):** [2026-12-23-three-agent-plan.md](2026-12-23-three-agent-plan.md)
- **เอกสารแผนอ้างอิง:** [2026-12-19-pool-studio.md](2026-12-19-pool-studio.md), [2026-12-19-pool-studio-bim.md](2026-12-19-pool-studio-bim.md), [module-properties-th.md](module-properties-th.md), [thai-parametric-objects-spec.md](thai-parametric-objects-spec.md), [2026-12-20-worklog-ar01.md](2026-12-20-worklog-ar01.md)

---

## ระยะที่ 1: เชื่อม AR01 Sheet Manager, Auto-Numbering และ Cut/Surface เข้าหน้าจอแอปจริง *(แนะนำเริ่มก่อน)*

**เป้าหมาย:** ออกชุดแบบขออนุญาตก่อสร้างในนามบริษัท **AR01** ได้จริงจากหน้าต่างเดียว (จัดหมวด `SP / A / S / EE / SN / M`, รันเลขหน้าอัตโนมัติ, สร้างสารบัญ `SP-02`, และเปลี่ยนลายตัดผนังตามมาตราส่วน)

- [x] **1.1 พาเนล AR01 Sheet Manager (`apps/web/src/panels/SheetManager.tsx`)**
  - เชื่อม `numberAr01Sheets` และ `buildDrawingIndexRows` จาก `packages/core/src/bim/sheets.ts`
  - เพิ่ม/ลบ/ลากจัดลำดับแผ่นแบบแยกหมวด `SP / A / S / EE / SN / M` และเลือกกระดาษ `A3 / A2 / A1`
  - วางและอัปเดตพารามิเตอร์ `discipline`, `sheetNo`, `pageOf`, `scale` ลง `thai.titleblock.ar01` บนแต่ละหน้าอัตโนมัติ
  - ปุ่มสร้าง/อัปเดตหน้าสารบัญแบบ (`SP-02`) จากรายการแผ่นทั้งหมดในโครงการ
- [x] **1.2 เชื่อม Thai Cut/Surface (`thaiMaterials.ts`) เข้ากับ Wall/Material**
  - เพิ่มปุ่มโหลดชุดวัสดุผนังมาตรฐานไทย 6 ชนิด (ผนังก่ออิฐฉาบปูน, อิฐโชว์แนว, ค.ส.ล. ฉาบปูน/เปลือย, ผนังแผ่น 2 ชั้น/ชั้นเดียว) เข้าในรายการ Materials ของเอกสาร
  - ปรับการแสดงลายตัด (Hatch) ตามมาตราส่วนของแผ่น (`1:100`, `1:50`, `1:5`)
- [ ] **1.3 ปิดงานค้างแผน 1, จัดระเบียบ Git และ Sprint 0 Stabilization**
  - รัน Playwright `e2e/project-tree.e2e.ts` ให้ผ่านจริง
  - ทดสอบเปิดไฟล์ DWG ที่ส่งออกจาก `PoolHouse` ในโปรแกรม CAD ปลายทางเพื่อตรวจฟอนต์ไทย/ขนาดพิมพ์
  - แยก `git commit` งานแต่ละหมวดบนสาขา `codex/project-tree` และ push ซอร์สโค้ด `opencalque/` ขึ้น GitHub
  - แก้ React duplicate key (`col`) ใน Rebar UI และตรวจสอบโครงสร้าง `Level 1` ใน `PoolHouse-Phase1.opencalque` + ความเสถียรของ `fillarea.test.ts`

---

## ระยะที่ 2: รับแบบ DWG เป็นพื้นหลัง และสร้างแปลนเบื้องต้นจากตารางห้อง CSV

**เป้าหมาย:** ทำงานร่วมกับไฟล์ DWG จากทีมภายนอกและขึ้นแปลนจากตารางความต้องการห้องได้เร็วขึ้น

- [x] **2.1 DWG Background Underlay (`apps/web/src/actions/file.ts` + `dxf-import.ts`)**
  - นำเข้า DWG ผ่าน CADCraft เข้าเลเยอร์อ้างอิงเฉพาะ (`XREF-*`) ที่ล็อกได้และเปิด/ปิดง่ายโดยไม่ขยับเฟอร์นิเจอร์เดิม
  - ตรวจหน่วย, จุดอ้างอิง 2 จุด และแจ้งเตือนก่อนนำเข้าหากวัตถุเกิน 20,000 ชิ้น
- [x] **2.2 ตัวอ่านตารางห้อง CSV (`arch_room_schedule.csv`)**
  - สร้างตัวนำเข้า CSV พร้อมหน้าตรวจสอบรายการห้องและพื้นที่รวม (เช่น 21 ห้อง = 160.80 + 94.90 ตร.ม.) ที่ไม่ผูกติดกับบ้านหลังเดียว

---

## ระยะที่ 3: ระบบ BIM Multi-Module, ต้นแบบประกอบซ้ำ, ประสานแบบ และถอดปริมาณ (แผนที่ 2)

**เป้าหมาย:** แยกโมเดลตามสาขา (`SITE, REF, ARC, STR, INT, M, E, P, FP, EXT`) แก้ไขแยกกัน เปิดรวม และถอดปริมาณไม่ซ้ำ

- [ ] **3.1 ทะเบียนโครงการ `project.json` และ Project Browser**
  - ปิดงาน `packages/core/src/bim/project.ts` + `assembly.ts` + ตัวเปิดโครงการใน Electron (`apps/desktop/src/main/project.ts`)
  - ทดสอบ `PoolHouse` 2 ชั้นให้เปิด-บันทึก-เปิดใหม่แล้วรหัสและพิกัดไม่เปลี่ยน
- [ ] **3.2 ต้นแบบประกอบซ้ำ (Module Library & Placements)**
  - เพิ่ม `packages/core/src/bim/placements.ts` + `placements.test.ts` และ `apps/web/src/panels/ModuleLibrary.tsx`
  - ทดสอบชุดห้องน้ำวางซ้ำ 2 ชั้นหมุน 90°, อัปเดตรุ่น 1 → 2 เฉพาะจุดที่เลือก, ย้อนกลับได้ และรายงานค่าปรับขัดกัน
- [ ] **3.3 ประสานแบบและตรวจชน (`clash.ts` / `coordination.ts`)**
  - รวม `ARC + STR + E` บนจุดฐานเดียวก่อนขยาย `M, P, FP`
  - ตรวจท่อผ่านคาน (Bounding Box + รูปทรงละเอียด), แยกต่างระดับ Z ไม่แจ้งชนหลอก, งานแนวดิ่งแสดง 2 ชั้นแต่ถอดครั้งเดียว
- [ ] **3.4 ถอดปริมาณไม่ซ้ำและออก CSV (`takeoff.ts`)**
  - ถอดปริมาณอ้างอิงรหัส `placementId` ยืนยันปิดเลเยอร์หรือเปิดหลายวิวแล้วยอดทั้งโครงการไม่เปลี่ยน ออกรายงาน CSV แยกอาคาร/ชั้น/สาขา/รุ่น

---

## ระยะที่ 4: เชื่อมเครื่องมือ BIMCraft (IFC4 / GLB) และ Blender

**เป้าหมาย:** แลกเปลี่ยนโมเดล 3D/BIM กับซอฟต์แวร์ภายนอกได้โดยไม่ทำลายต้นฉบับ

- [ ] **4.1 ตัวเชื่อม BIMCraft CLI (`apps/desktop/src/main/bimcraft.ts` + `bimcraft.test.ts`)**
  - ส่งออกและอ่านกลับ IFC4 เริ่มจาก ผนัง, ประตู, ห้อง, ระดับ ตรวจรหัส/หน่วย/พิกัด/ช่องเปิด และออกรายงานรายการที่แปลงไม่ได้
- [ ] **4.2 ส่งออก GLB ไป Blender + E2E BIM Project**
  - เพิ่มปุ่มส่งออก GLB สำหรับงานภาพ/เรนเดอร์ และเขียน `e2e/bim-project.e2e.ts` ทดสอบเปิด-รวม-ค้นหา-บันทึก-เปิดใหม่

---

## ระยะที่ 5: Module Properties, Reinforcement Editor และตัวติดตั้ง AR01 (แผนที่ 3)

**เป้าหมาย:** ควบคุมคุณสมบัติวัตถุระดับ BIM (อ้างอิง Archicad 29), จัดการเหล็กเสริม+ตาราง BBS และแพ็กตัวติดตั้ง Windows

- [ ] **5.1 Module Properties ระดับโครงการ (`BimProperties.tsx`)**
  - รองรับแก้หลายชิ้นพร้อมกัน, แยกค่าสืบทอด/ทับเฉพาะชิ้น, Apply เป็น 1 Undo, Attach 9 จุดหน้าตัดและ Home Story/Top Link
- [ ] **5.2 Reinforcement Editor & BBS (`rebar.ts` + `RebarPreview.tsx`)**
  - เหล็กหลักและปลอกหลายโซน, ตรวจเหล็กออกนอกหน้าตัด/ชนช่องเปิด, ออกตาราง BBS แยกความยาวแนวแกนกับความยาวตัดผลิต
- [ ] **5.3 แบรนด์และตัวติดตั้ง Windows (`AR01 / Pool Studio`)**
  - ตั้งชื่อแอป, `appId`, ไอคอน AR01, ตรวจสอบ `LICENSE` / `THIRD-PARTY-NOTICES.txt` และทดสอบติดตั้งบน Windows เครื่องใหม่ทั้งกรณีมีและไม่มี CADCraft CLI
