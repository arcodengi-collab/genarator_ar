# แผนงานปรับปรุงตั้งค่าพื้นฐาน, Auto-Tag วัสดุ และมุมมอง 3D ทุกชั้น (AR01)

> **สถานะ:** ดำเนินการโค้ดครบทั้ง 4 หัวข้อแล้ว (ตาม [2026-12-20-worklog-ar01.md](2026-12-20-worklog-ar01.md) ข้อ ซ. — รอตรวจรวม Integration/E2E กับสาย BIM/Rebar ใน Sprint 0 ของ [2026-12-23-three-agent-plan.md](2026-12-23-three-agent-plan.md))  
> **วันที่:** 2026-12-20 (อัปเดตสถานะ 2026-12-23)  
> **Repo หลัก:** `C:\Users\jhinb\.genarator_ar\opencalque` (branch `codex/project-tree`)

---

## ภาพรวมทั้ง 4 หัวข้อ

| # | หัวข้อ | ระดับความซับซ้อน | ไฟล์หลักที่เกี่ยวข้อง |
|---|---|---|---|
| 1 | ใช้หน่วย `m.` (เมตร) เสมอเป็นค่าเริ่มต้น | ต่ำ | `apps/web/src/prefs.ts`, `apps/web/src/prefs.test.ts` |
| 2 | ซ่อนแถบ `Structure` ออกจากหน้าหลัก (เรียกเปิดได้เมื่อจำเป็น) | ต่ำ | `apps/web/src/Layout.tsx`, `apps/web/src/dock.ts` |
| 3 | ระบบสัญลักษณ์อัตโนมัติฝังในวัสดุ (`ผ1`, `พ1`, `ฝ1`, `ป1`, `น1`) | สูง | `packages/core/src/schema.ts`, `packages/core/src/bim/thaiMaterials.ts`, `apps/web/src/panels/MaterialsPanel.tsx`, `apps/web/src/canvas/` |
| 4 | มุมมอง 3D แสดงทุกชั้น + ปุ่มเปิด/ปิดการมองเห็นทีละชั้น | กลาง–สูง | `apps/web/src/plans.ts`, `apps/web/src/perspective/storeys.ts`, `apps/web/src/perspective/Stage3D.tsx`, `apps/web/src/perspective/LevelLadder.tsx` |

---

## 1. ตั้งค่าพื้นฐานใช้หน่วย `m.` (เมตร) เสมอ

### ปัญหาปัจจุบัน
- ใน `apps/web/src/prefs.ts` ฟังก์ชัน `usualUnit()` คืนค่า `'mm'` สำหรับภาษาไทย/ทั่วไป และ `'ft-in'` สำหรับ `en-US` ทำให้เปิดแอปครั้งแรกหรือล้างค่าแล้วจะได้หน่วยมิลลิเมตรเสมอ

### แผนการแก้ไข
1. **คงกฎการจัดเก็บภายในเป็น `mm` เสมอ** (ตามข้อกำหนด `AGENTS.md` ของ OpenCalque เพื่อให้ความแม่นยำและเข้ากันได้กับไฟล์ `.opencalque` / DWG / CADCraft 100%)
2. **เปลี่ยนค่าเริ่มต้นการแสดงผลและป้อนค่าเป็น `'m'`:**
   - แก้ `usualUnit()` ใน `apps/web/src/prefs.ts` ให้คืน `'m'` เสมอ (`DEFAULTS.unit = 'm'`)
   - ตรวจสอบ `localStorage` เดิมของผู้ใช้: หากเคยบันทึก `unit: 'mm'` ไว้โดยไม่ได้ตั้งใจ ให้มีตัวเลือกใน Settings หรือ migrate ค่าเริ่มต้นครั้งแรกเป็น `'m'` (แต่ยังอนุญาตให้สลับเป็น `mm`/`cm` ชั่วคราวในกรณีเขียน Detail 1:5 ได้)
3. **อัปเดต Unit Test:**
   - ปรับ `apps/web/src/prefs.test.ts` (บรรทัด 42) จากคาดหวัง `'mm'` เป็น `'m'`

---

## 2. นำแถบ `Structure` ออกจากพื้นที่ทำงานเริ่มต้น

### ปัญหาปัจจุบัน
- ใน `apps/web/src/Layout.tsx` (บรรทัด 659) แถบ `objects` (`Structure`) ถูกวางไว้ด้านล่างของ `Project` / `Layers` ทำให้กินพื้นที่ด้านซ้ายครึ่งหนึ่ง และแสดงรายการย่อยแบบแบน (`Dimension`, `Shrub`, `Armchair` ซ้ำๆ) ซึ่งไม่จำเป็นต่อการทำงานสถาปัตย์ (เพราะเรามี `ProjectTree` และ `Layers` อยู่แล้ว)

### แผนการแก้ไข
1. **ย้าย `objects` (`Structure`) ไปเป็น Panel แบบเปิดเมื่อจำเป็น (`ON_DEMAND`):**
   - ใน `apps/web/src/dock.ts`: เพิ่ม `'objects'` เข้าไปใน `ON_DEMAND` (คู่กับ `'problems'`)
   - ใน `apps/web/src/Layout.tsx` (`arrange()`): นำบรรทัด `add('objects', { referencePanel: 'layers', direction: 'below' })` ออก เพื่อให้แถบซ้ายเหลือ `Project` และ `Layers` เต็มความสูง
   - สำหรับผู้ใช้เดิมที่มี layout ถูกจำไว้ใน `localStorage` (`opencalque.layout`): เพิ่ม migration รอบเดียว (`ar01.layout.v1`) เพื่อปิด `objects` อัตโนมัติเมื่อเปิดแอปครั้งถัดไป
2. **ข้อควรระวัง (ไม่ให้กระทบระบบเดิม):**
   - ยังคงเปิด `Structure` กลับมาได้จากเมนู `View › Panels › Structure` หากต้องการใช้งานบางครั้ง
   - คงชื่อ `t('Structure')` ไว้ใน `dock.ts` เพื่อไม่ให้ `i18n.test.ts` และ `apps/desktop/scripts/smoke.cjs` (ซึ่งอ้าง `[data-panel="objects"]`) เสียหาย

---

## 3. ระบบสัญลักษณ์อัตโนมัติฝังในวัสดุ (Material-Embedded Auto-Tagging)

### แนวคิดหลัก (ทำได้และเป็นมาตรฐาน BIM)
แทนที่จะต้องหยิบสัญลักษณ์สามเหลี่ยม `ผ1`, สี่เหลี่ยม `พ1`, หกเหลี่ยม `ฝ1` มาวางมือทีละจุดแล้วต้องตามแก้เมื่อเปลี่ยนวัสดุ เราจะ **ฝังรหัสสัญลักษณ์ (`tagCode`) และรูปทรง (`tagShape`) ไว้ในนิยามของ Material โดยตรง**

### โครงสร้างข้อมูล (Data Model — ไม่กระทบไฟล์เก่า)
1. **ขยาย `MaterialSchema` ใน `packages/core/src/schema.ts`** (เพิ่ม optional properties ไม่ต้องเปลี่ยน format version):
   ```ts
   tagCode?: string // เช่น 'ผ1', 'ผ2', 'พ1', 'ฝ1'
   tagShape?: 'triangle' | 'square' | 'hexagon' | 'circle' // รูปทรงมาตรฐานไทย
   tagCategory?: 'wall' | 'floor' | 'ceiling' | 'other'
   ```
2. **ผูกค่าเริ่มต้นใน `packages/core/src/bim/thaiMaterials.ts`:**
   - `thai_brick_plaster` → `tagCode: 'ผ1'`, `tagShape: 'triangle'` (ก่ออิฐฉาบปูน)
   - `thai_brick_exposed` → `tagCode: 'ผ2'`, `tagShape: 'triangle'` (ก่ออิฐโชว์แนว)
   - `thai_rc_plaster` → `tagCode: 'ผ3'`, `tagShape: 'triangle'` (ค.ส.ล. ฉาบปูน)
   - `thai_rc_bare` → `tagCode: 'ผ4'`, `tagShape: 'triangle'` (ค.ส.ล. เปลือย)
   - `thai_board_double` → `tagCode: 'ผ5'`, `tagShape: 'triangle'` (ผนังเบา 2 ชั้น)
   - `thai_board_single` → `tagCode: 'ผ6'`, `tagShape: 'triangle'` (ผนังเบาชั้นเดียว)
   - เพิ่มชุดวัสดุพื้น (`พ1`–`พ4`, `tagShape: 'square'`) และฝ้า (`ฝ1`–`ฝ3`, `tagShape: 'hexagon'`)
3. **UI ใน `MaterialsPanel.tsx`:**
   - แสดงป้ายสัญลักษณ์ขนาดเล็กหน้าชื่อวัสดุ (เช่น `[△ ผ1] ผนังก่ออิฐฉาบปูน`)
   - ให้ผู้ใช้แก้ไข `tagCode` และ `tagShape` ของวัสดุแต่ละตัวได้ทันที (ถ้าเปลี่ยน `ผ1` เป็น `ผ1A` ทุกผนังที่ใช้วัสดุนี้จะอัปเดตตามทั้งหมด)

### รูปแบบการทำงานบนแบบแปลน (แนะนำทำแบบ Hybrid 2 โหมดร่วมกัน)
| โหมด | การทำงาน | ข้อดี |
|---|---|---|
| **โหมด A: Auto-Tag Overlay (แสดงอัตโนมัติแบบ Live)** | เปิดสวิตช์ `Auto Tags` ในแถบเครื่องมือ ระบบจะวาดสัญลักษณ์ `ผ1` ที่กึ่งกลางผนัง (เยื้องออกด้านนอกอัตโนมัติ), `พ1` ที่กลางห้อง, และ `ป1`/`น1` ที่ประตู/หน้าต่างโดยอัตโนมัติ | **เปลี่ยนวัสดุแล้วรหัสเปลี่ยนทันที** ไม่สร้าง Node ขยะในไฟล์ ไม่ต้องมานั่งวางเอง |
| **โหมด B: Convert / Sync to Editable Tags (ก่อนออกแบบ PDF/DWG)** | กดปุ่ม `สร้าง/อัปเดต Tag ลงแบบ` ระบบจะสร้าง Node `thai.sym.tag-*` ผูกกับ `targetId` ของผนัง/ห้อง/ประตู-หน้าต่าง ให้ลากหลบตำแหน่งทับซ้อนได้ และกด Sync ใหม่ได้เมื่อเปลี่ยนวัสดุ | **จัดหน้าสวยพร้อมส่งออก DWG/PDF** และไม่หลุดเมื่อย้ายตำแหน่ง |

### การคำนวณตำแหน่งอัตโนมัติ (Smart Placement)
- **ผนัง (`wall`):** วางที่จุดกึ่งกลางผนัง (`midpoint`) เยื้องตามแนวตั้งฉาก (`normal`) ออกมา `thickness/2 + 250 mm` (ข้ามผนังสั้นกว่า `600 mm` เพื่อลดความรก)
- **ห้อง (`room` / พื้น-ฝ้า):** วางใต้ชื่อห้อง (ถ้ามีวัสดุพื้น `พx` หรือฝ้า `ฝx`)
- **ประตู/หน้าต่าง (`door`/`window`):** อ่านรหัสจาก `mark` หรือ `name` (เช่น `ป1`, `น1`) แสดงในวงกลมด้านนอกช่องเปิด

---

## 4. มุมมอง 3D แสดงทุกชั้น + ปุ่มเปิด/ปิดทีละชั้น

### สาเหตุที่ภาพ 3D ปัจจุบันเห็นแค่ชั้นเดียว (จากภาพตัวอย่างที่ 3)
จากการตรวจสอบโค้ดจริงพบ **2 สาเหตุ** ที่ต้องแก้พร้อมกัน:
1. **ค่าเริ่มต้น `LOOK` ใน `apps/web/src/plans.ts` (บรรทัด 26):**
   - `below3d: []` และ `above3d: []` ถูกตั้งเป็นว่างเปล่า ทำให้แม้ไฟล์จะมีหลาย `level` ในหน้าเดียวกัน มุมมอง 3D ก็จะซ่อนชั้นอื่นทั้งหมด เหลือแค่ชั้นที่กำลังเปิดอยู่
2. **โครงสร้างไฟล์แบบแยก Page ต่อชั้น (เช่น `PoolHouse-Phase1.opencalque`):**
   - ไฟล์ `PoolHouse` เก็บชั้น 1 ไว้ที่ `page_1` และชั้น 2 ไว้ที่ `page_2` (ไม่ได้ใช้ `level` ใต้หน้าเดียว) ทำให้ `storeysIn3d()` ใน `apps/web/src/perspective/storeys.ts` มองเห็นแค่หน้าปัจจุบันหน้าเดียว ชั้น 2 จึงลอยเดี่ยวๆ ใน 3D

### แผนการแก้ไข
1. **แสดงทุกชั้นเป็นค่าเริ่มต้นใน 3D:**
   - ปรับ `apps/web/src/plans.ts` ให้ค่าเริ่มต้น `LOOK` แสดงทุกชั้นที่มี (`below3d` / `above3d` เปิดครบเป็น `1` โดยค่าเริ่มต้น)
2. **รองรับทั้ง 2 โครงสร้างไฟล์ (Multi-Level และ Multi-Page):**
   - **กรณี Multi-Level (ชั้นเป็น `level` ในหน้าเดียว):** `storeysIn3d()` แสดงทุก `level` ครบทั้งหมดเป็นค่าเริ่มต้น
   - **กรณี Multi-Page Floor Plans (เช่น `PoolHouse` ที่ชั้น 1/2 แยก Page):** เพิ่มโหมด **"รวมทุกชั้นจากหน้าแปลน (Stack Floor Pages)"** ใน `Stage3D.tsx` / `storeys.ts` โดยตรวจจับหน้าที่เป็นแปลนพื้น (ไม่ใช่หน้า Sheet/Titleblock) แล้วซ้อนแกน Z ตามความสูง `wallHeight` สะสม (`ชั้น 1: Z=0`, `ชั้น 2: Z=3.00m`, ...) ทำให้เห็นบ้านครบทั้งหลังทันที
3. **แถบควบคุมการเปิด/ปิดแต่ละชั้นในมุมมอง 3D (Floating Floor Visibility Bar):**
   - เพิ่ม Panel ลอยขนาดกะทัดรัดมุมซ้าย/ขวาใน `Stage3D.tsx` (ธีม Monochrome + Accent ของ AR01):
     - รายชื่อทุกชั้นเรียงจากบนลงล่าง (เช่น `ชั้น 2 (+3.00 m)`, `ชั้น 1 (+0.00 m)`)
     - ปุ่ม **ตา (👁)** เปิด/ปิดการมองเห็นของแต่ละชั้นแยกอิสระ
     - ปุ่ม **โปร่งแสง (Ghost 30%)** สำหรับดูทะลุชั้นบนลงชั้นล่าง
     - ปุ่มลัด **`แสดงทุกชั้น`** / **`เฉพาะชั้นนี้`**

---

## ลำดับการดำเนินการที่แนะนำ (แบ่งเป็น 2 รอบย่อย)

- **รอบที่ 1 (Quick Wins + 3D Multi-Floor):** ทำข้อ **1 (หน่วย `m.`)**, ข้อ **2 (ซ่อน `Structure`)**, และข้อ **4 (3D เห็นทุกชั้น + ปุ่มเปิด/ปิดทีละชั้น)** ก่อน เพราะเห็นผลทันทีตอนเปิดไฟล์ `PoolHouse`
- **รอบที่ 2 (Auto-Tag ฝังในวัสดุ):** ทำข้อ **3** ทั้ง Schema, Material Panel, Live Auto-Tag Overlay และปุ่ม Sync/Bake Tag ลงแบบสำหรับออก PDF/DWG

## การตรวจสอบหลังทำ (Verification Plan)
1. `vitest`: ทดสอบ `prefs.test.ts`, `thai-standards.test.ts`, `storeys` / `plans` tests, และ `i18n.test.ts` ให้ผ่าน 100%
2. `tsc --noEmit`: ตรวจ type ครบทั้ง `core`, `warehouse`, `web`, `desktop` ไม่มี error
3. `electron-vite build`: build แอป Desktop ใหม่ แล้วเปิดทดสอบกับ `PoolHouse-Phase1.opencalque` จริง:
   - เปิดมาเป็นหน่วย `m.`
   - ไม่มีแถบ `Structure` เกะกะด้านซ้าย
   - สลับเป็น 3D แล้วเห็นทั้งชั้น 1 และชั้น 2 ซ้อนกันครบ พร้อมกดปิด/เปิดทีละชั้นได้
   - เปลี่ยนวัสดุผนังแล้วรหัส `ผ1`→`ผ2` เปลี่ยนตามอัตโนมัติ
