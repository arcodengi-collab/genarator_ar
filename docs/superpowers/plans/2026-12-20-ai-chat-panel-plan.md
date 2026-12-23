# แผนพัฒนาระบบช่องแชท AI, การเชื่อมต่อผู้ให้บริการ และการเลือกโมเดล (Pool Studio / AR01)

**เป้าหมาย:** ยกระดับพาเนล AI ที่มีอยู่แล้วใน OpenCalque (`AssistantPanel.tsx` + `apps/web/src/ai/`) ให้ผู้ใช้สามารถ **ต่อ AI, เลือกผู้ให้บริการ/โมเดล, ทดสอบการเชื่อมต่อ, และสั่งงานเขียนแบบภาษาไทย** ได้ครบในช่องแชทเดียวโดยไม่ต้องสลับไปตั้งค่าหลายหน้า

---

## 1. สิ่งที่มีอยู่แล้วในโค้ดปัจจุบัน (ไม่ต้องสร้างซ้ำ)
- **แกน Agent & เครื่องมือวาดแบบ:** `apps/web/src/ai/agent.ts` เชื่อม `DRAWING_TOOLS` อ่าน/แก้ไขแบบบนแคนวาสจริงพร้อม **Undo 1 ครั้ง (`Ctrl+Z`)** และส่งบริบท `<selection>` + ภาพหน้าจอแบบให้ AI ดูได้
- **ตัวเชื่อมผู้ให้บริการเดิม:** `anthropic.ts` (Claude SDK), `claudecli.ts` (Claude CLI ในเครื่อง), `compatible.ts` (OpenAI-compatible & Ollama), เก็บคีย์เข้ารหัสผ่าน `platform.secrets` (Windows DPAPI)
- **UI พื้นฐาน:** `apps/web/src/panels/AssistantPanel.tsx` (เปิดจากปุ่ม **`AI`** บน `StudioBar.tsx`) รองรับประวัติแชท, แนบรูปภาพสูงสุด 5 รูป, คำสั่ง `/new`, `/resume`, `/model`, `/clear`

---

## 2. สิ่งที่จะพัฒนาเพิ่ม (แบ่งเป็น 4 ระยะย่อย)

### ระยะที่ 1: แถบเชื่อมต่อ AI และตัวเลือก Preset ผู้ให้บริการในช่องแชท
- [x] **1.1 สร้าง `apps/web/src/ai/presets.ts`** เก็บโปรไฟล์ผู้ให้บริการยอดนิยมพร้อม Base URL และรายการโมเดลแนะนำ:
  | ผู้ให้บริการ | โหมดเบื้องหลัง | Base URL เริ่มต้น | โมเดลตัวอย่าง |
  |---|---|---|---|
  | **Google Gemini** | `compatible` | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-pro`, `gemini-2.5-flash` |
  | **OpenAI (ChatGPT)** | `compatible` | `https://api.openai.com/v1` | `gpt-4.1`, `gpt-4o`, `o4-mini` |
  | **Anthropic (Claude)** | `anthropic` | *(Official SDK)* | `claude-sonnet-4-6`, `claude-opus-4-6` |
  | **Claude Code CLI** | `claude-cli` | *(รันในเครื่อง ไม่ใช้ API Key)* | `sonnet`, `opus` |
  | **OpenRouter** | `compatible` | `https://openrouter.ai/api/v1` | ดึงจาก `/models` อัตโนมัติ |
  | **Ollama (Local)** | `ollama` | `http://127.0.0.1:11434` | ดึงจาก `/api/tags` อัตโนมัติ |
  | **LM Studio / Custom** | `compatible` | `http://127.0.0.1:1234/v1` (แก้เองได้) | ดึงจาก `/models` หรือพิมพ์เอง |
- [x] **1.2 เพิ่มแผงตั้งค่าแบบพับได้ (`AiConnectDrawer`) ตรงหัว `AssistantPanel.tsx`**
  - แสดงแถบสถานะเชื่อมต่อ (`เชื่อมต่อแล้ว: Gemini · gemini-2.5-flash` หรือ `ยังไม่เชื่อมต่อ AI`)
  - ปุ่ม **ตั้งค่า AI (Connect)** กางช่องเลือก Provider Preset, กรอก `Base URL` (กรณี Custom/Ollama), กรอก `API Key` (แบบ masked `••••` เก็บผ่าน `platform.secrets` เสมอ)
  - ปุ่ม **ทดสอบการเชื่อมต่อ (Test Connection)** และ **รีเฟรชรายการโมเดล (Fetch Models)** พร้อมแสดงข้อความสำเร็จ/สาเหตุข้อผิดพลาดภาษาไทยชัดเจน

### ระยะที่ 2: ตัวเลือกโมเดลแบบด่วน (Quick Model Switcher) ในช่องแชท
- [x] **2.1 Dropdown เลือกโมเดลตรงหัว/ท้ายช่องแชท**
  - สลับโมเดลได้ทันทีจากรายการที่ดึงมาจากผู้ให้บริการ (ไม่ต้องพิมพ์ `/model` เอง)
  - รองรับช่อง **พิมพ์ชื่อโมเดลเอง (Custom Model ID)** กรณีใช้โมเดลออกใหม่หรือโมเดลเฉพาะใน Ollama/OpenRouter
  - แสดงป้ายความสามารถของโมเดล (เช่น รองรับการส่งรูปภาพแบบแปลน Vision หรือข้อความอย่างเดียว)

### ระยะที่ 3: สั่งงานเขียนแบบ AR01 / Pool Studio ด้วยภาษาไทย
- [x] **3.1 อัปเดต `systemPrompt()` ใน `apps/web/src/ai/agent.ts`**
  - เพิ่มคู่มือสั้นให้ AI รู้จักคลัง **AR01 Thai Parametric Objects** (`thai-furniture.json` 25 ชิ้น + `thai-symbols.json` 24 ชิ้น + `thai.titleblock.ar01`), หมวดแบบ `SP / A / S / EE / SN / M`, และวัสดุผนังไทย 6 ชนิด (`ผ1`–`ผ6`)
- [x] **3.2 ปุ่มคำสั่งด่วนภาษาไทย (Quick Prompts) ในหน้าแชท**
  - *"จัดเฟอร์นิเจอร์ห้องนั่งเล่นและห้องนอนบนชั้นปัจจุบัน"*
  - *"วางอุปกรณ์ห้อง GYM และครัวไทยพร้อมฮูดดูดควัน"*
  - *"ใส่สัญลักษณ์ไฟฟ้า (สวิทช์/เต้ารับ/โคมไฟ) และสุขาภิบาลตามแบบไทย"*
  - *"วาง Title Block AR01 ขนาด A3 และรันเลขหน้าอัตโนมัติ"*
  - *"ตรวจสอบระยะและพื้นที่ห้องทั้งหมดในหน้านี้"*

### ระยะที่ 4: ความปลอดภัย การทดสอบ และบิลด์
- [x] **4.1 ความปลอดภัยของคีย์และคำสั่ง**
  - เก็บ API Key เฉพาะใน `platform.secrets` (DPAPI บน Windows) ห้ามบันทึกลงไฟล์ `.opencalque` หรือ log
  - ทุกคำสั่งที่ AI แก้ไขแบบต้องผ่าน `applyOrThrow` + `collapseHistory` เพื่อให้ผู้ใช้กด `Ctrl+Z` ย้อนกลับทั้งคำสั่งได้ในครั้งเดียว
- [x] **4.2 Unit Tests & Typecheck**
  - เพิ่ม `apps/web/src/ai/presets.test.ts` ทดสอบการเลือก Preset (Gemini / OpenAI / Anthropic / OpenRouter / Ollama / Custom), การสร้าง URL ปลายทาง และการสลับโมเดล
  - รัน `vitest` (`agent.test.ts`, `history.test.ts`, `presets.test.ts`, `i18n.test.ts`), `tsc --noEmit`, และ `electron-vite build`

---

## 3. โครงสร้างหน้าตาช่องแชท (Wireframe)
```text
┌─────────────────────────────────────────────┐
│ [● เชื่อมต่อแล้ว] [Gemini ▼] [2.5-flash ▼] [⚙] │  ← สลับ Provider/Model + ปุ่มกางช่องต่อ AI
├─────────────────────────────────────────────┤
│ (เมื่อกด ⚙ จะกางลิ้นชักเชื่อมต่อ AI)          │
│  ผู้ให้บริการ: [Gemini / OpenAI / Claude / Ollama] │
│  Base URL:  [https://...                 ]  │
│  API Key:   [••••••••••••••••••] [แสดง]      │
│  [ทดสอบการเชื่อมต่อ]  [ดึงรายการโมเดล]  [บันทึก] │
├─────────────────────────────────────────────┤
│  ประวัติแชท + การ์ดแสดงสิ่งที่ AI แก้ในแบบ      │
│  (แนบรูปแปลน/อ้างอิงวัตถุที่เลือกได้อัตโนมัติ)   │
├─────────────────────────────────────────────┤
│  [ชิปคำสั่งด่วนภาษาไทย: จัดเฟอร์ / ใส่ไฟฟ้า / AR01] │
│  [📎] [พิมพ์คุยหรือสั่งงาน AI ที่นี่...     ] [ส่ง] │
└─────────────────────────────────────────────┘
```
