<p align="center">
  <img src="./assets/banner.svg" alt="JaverHEyGG — Egor Bil" width="100%" />
</p>

<h1 align="center">Hi 👋, I'm Egor</h1>

<p align="center">
  <a href="https://github.com/JaverHEyGG">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=20&duration=2600&pause=900&color=39D353&center=true&vCenter=true&width=680&height=40&lines=Low-Level+Systems+%26+Emulation+Engineer;Bare-Metal+ARM+Cortex-M7+%26+STM32H743;PS5+Hypervisor+(WHP%2FKVM)+%2B+Vulkan+Research;Open-Source+Local+AI+Models+(XYZ-Coder)" alt="Typing SVG" />
  </a>
</p>

<p align="center">
  <sub>Pushing hardware past its comfort zone — from 480 MHz bare-metal silicon to x86-64 hypervisors and local AI.</sub>
</p>

---

<h2 align="center">🚀 About Me</h2>

<img align="right" width="320" src="./assets/about-chip.svg" alt="STM32H743 Cortex-M7 Silicon Telemetry" />

Hey, I'm **Egor Bil** (`@JaverHEyGG` · **JaverHEY**) — a systems-focused developer obsessed with how software talks directly to silicon.

- ⚙️ **Emulation & Virtualization** — Building hardware-accurate emulators from scratch in **C++20**, including an `STM32H743` / ARM Cortex-M7 emulator and an experimental **PlayStation 5** hypervisor (`WHP`/`KVM`) + **Vulkan** research project.
- 🔬 **Bare-Metal Porting** — Ported **GTA: San Andreas** (`gta-reversed`) to bare-metal **ARM Cortex-M7** (`480 MHz`, `FPv5-D16`, `LTDC 320×240 RGB565`, `SDMMC1` asset streaming).
- 📡 **Embedded & Firmware** — Crafting custom firmware for microcontrollers (`M5StickC Plus2` / ESP32, STM32, Arduino).
- 🤖 **Local Open-Source AI** — Designing **XYZ-Coder**, a compact family of local coding models built to run on consumer GPUs (4–8 GB VRAM) with zero cloud dependency.

<br clear="both" />

---

<h2 align="center">⚡ Featured Engineering</h2>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🏎️ <a href="https://github.com/JaverHEyGG/gta-sa-stm32h7">gta-sa-stm32h7</a></h3>
      <p>Bare-metal <b>GTA: San Andreas (1.0 US)</b> port compiled for <b>STM32H743 / ARM Cortex-M7 @ 480 MHz</b> with <code>FPv5-D16</code>, <code>DMA2D</code>, <code>SDMMC1</code> streaming, and live <code>320×240</code> RGB565 <code>LTDC</code> rasterization.</p>
      <p>
        <img src="https://img.shields.io/badge/C%2B%2B-f34b7d?style=flat-square&logo=cplusplus&logoColor=white" alt="C++" />
        <img src="https://img.shields.io/badge/ARM_Cortex--M7-0091BD?style=flat-square&logo=arm&logoColor=white" alt="ARM" />
        <img src="https://img.shields.io/badge/Bare--Metal-238636?style=flat-square" alt="Bare-Metal" />
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>🧠 <a href="https://github.com/JaverHEyGG/stm32h7-emulator">stm32h7-emulator</a></h3>
      <p>Hardware-accurate <b>STM32H743 / Cortex-M7</b> emulator written in <b>C++20</b>, featuring full Thumb-2 + <code>FPv5-D16</code> execution, 64 MB FMC SDRAM, and RM0433 peripherals.</p>
      <p>
        <img src="https://img.shields.io/badge/C%2B%2B20-00599C?style=flat-square&logo=cplusplus&logoColor=white" alt="C++20" />
        <img src="https://img.shields.io/badge/STM32H7-03234B?style=flat-square&logo=stmicroelectronics&logoColor=white" alt="STM32H7" />
        <img src="https://img.shields.io/badge/CMake-DA3434?style=flat-square&logo=cmake&logoColor=white" alt="CMake" />
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🎮 <a href="https://github.com/JaverHEyGG/ps5-emu">ps5-emu</a></h3>
      <p>Experimental <b>PlayStation 5</b> emulator built from scratch using native x86-64 virtualization (<b>WHP / KVM</b> hypervisor) and <b>Vulkan</b> graphics pipeline research.</p>
      <p>
        <img src="https://img.shields.io/badge/C%2B%2B20-00599C?style=flat-square&logo=cplusplus&logoColor=white" alt="C++20" />
        <img src="https://img.shields.io/badge/Vulkan-AC162C?style=flat-square&logo=vulkan&logoColor=white" alt="Vulkan" />
        <img src="https://img.shields.io/badge/WHP%2FKVM-58a6ff?style=flat-square" alt="Hypervisor" />
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>🤖 <a href="https://github.com/JaverHEyGG/XYZ-Coder">XYZ-Coder</a></h3>
      <p>Open-source family of compact <b>local AI coding models</b> engineered for efficient low-VRAM inference on everyday consumer GPUs without cloud APIs.</p>
      <p>
        <img src="https://img.shields.io/badge/Local_AI-39d353?style=flat-square" alt="Local AI" />
        <img src="https://img.shields.io/badge/Low_VRAM-4--8GB-1f6feb?style=flat-square" alt="Low VRAM" />
        <img src="https://img.shields.io/badge/Open_Source-MIT-238636?style=flat-square" alt="MIT" />
      </p>
    </td>
  </tr>
</table>

<details>
  <summary><b>📸 Preview: Live 320×240 RGB565 frames rendered by my STM32H743 Cortex-M7 emulator (GTA: SA)</b></summary>
  <br />
  <p align="center">
    <img src="https://raw.githubusercontent.com/JaverHEyGG/gta-sa-stm32h7/main/screenshots/04_sdmmc1_streamed.png" width="31%" alt="SDMMC1 Streamed DFF/TXD" />
    <img src="https://raw.githubusercontent.com/JaverHEyGG/gta-sa-stm32h7/main/screenshots/02_driving_greenwood.png" width="31%" alt="Driving Greenwood" />
    <img src="https://raw.githubusercontent.com/JaverHEyGG/gta-sa-stm32h7/main/screenshots/03_dusk_ganton_bridge.png" width="31%" alt="Los Santos Dusk" />
  </p>
</details>

---

<h2 align="center">💻 Tech Stack</h2>

<p align="center">
  <img src="https://skillicons.dev/icons?i=cpp,c,cmake,py,cs,powershell,arduino,linux,git,github,vscode,html,css&perline=7&theme=dark" alt="Tech Stack Icons" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ARM_Cortex--M7-161b22?style=for-the-badge&logo=arm&logoColor=39d353" alt="ARM Cortex-M7" />
  <img src="https://img.shields.io/badge/STM32H743-161b22?style=for-the-badge&logo=stmicroelectronics&logoColor=58a6ff" alt="STM32H743" />
  <img src="https://img.shields.io/badge/Vulkan-161b22?style=for-the-badge&logo=vulkan&logoColor=f85149" alt="Vulkan" />
  <img src="https://img.shields.io/badge/x86--64_Hypervisor-161b22?style=for-the-badge&logo=intel&logoColor=58a6ff" alt="Hypervisor" />
  <img src="https://img.shields.io/badge/ESP32_%2F_M5Stick-161b22?style=for-the-badge&logo=espressif&logoColor=39d353" alt="ESP32" />
  <img src="https://img.shields.io/badge/Assembly_%26_LD-161b22?style=for-the-badge&logo=gnu&logoColor=e6edf3" alt="Assembly" />
</p>

---

<h2 align="center">📊 GitHub Metrics &amp; Telemetry</h2>

<p align="center">
  <img src="./assets/metrics-dashboard.svg" alt="GitHub Metrics Dashboard" width="100%" />
</p>

<p align="center">
  <img src="https://github-profile-summary-cards.vercel.app/api/cards/profile-details?username=JaverHEyGG&theme=github_dark" alt="Activity Graph & Profile Details" width="100%" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com?user=JaverHEyGG&background=0D1117&border=30363D&stroke=30363D&ring=39D353&fire=39D353&currStreakNum=F0F6FC&sideNums=F0F6FC&currStreakLabel=39D353&sideLabels=58A6FF&dates=8B949E&border_radius=12" alt="GitHub Streak Stats" height="175" />
  &nbsp;
  <img src="https://github-profile-summary-cards.vercel.app/api/cards/productive-time?username=JaverHEyGG&theme=github_dark&utcOffset=2" alt="Productive Time" height="175" />
</p>

---

<h2 align="center">🤝 Connect</h2>

<p align="center">
  <a href="https://github.com/JaverHEyGG">
    <img src="https://img.shields.io/badge/GitHub-@JaverHEyGG-161b22?style=for-the-badge&logo=github&logoColor=39d353" alt="GitHub" />
  </a>
  <a href="https://github.com/JaverHEyGG?tab=repositories">
    <img src="https://img.shields.io/badge/Repositories-Explore_Code-161b22?style=for-the-badge&logo=git&logoColor=58a6ff" alt="Repositories" />
  </a>
  <!-- Uncomment & customize any socials you want to display:
  <a href="https://t.me/YOUR_TELEGRAM">
    <img src="https://img.shields.io/badge/Telegram-Message_Me-161b22?style=for-the-badge&logo=telegram&logoColor=58a6ff" alt="Telegram" />
  </a>
  <a href="mailto:YOUR_EMAIL">
    <img src="https://img.shields.io/badge/Email-Contact-161b22?style=for-the-badge&logo=gmail&logoColor=ea4335" alt="Email" />
  </a>
  -->
</p>

<br />

<p align="center">
  <img src="./assets/footer.svg" alt="Footer Waveform" width="100%" />
</p>
