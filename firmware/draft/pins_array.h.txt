#pragma once
// Must match docs/schematic_reference.md
constexpr int PIN_SCL = 6, PIN_SDA = 7;
constexpr int PIN_GSM_TX = 21, PIN_GSM_RX = 20;   // MCU TX -> module RX
constexpr int PIN_HX_SCK = 4;
constexpr int PIN_HC165_LOAD = 5, PIN_HC165_CLK = 3, PIN_HC165_QH = 1;
constexpr int PIN_LED = 0, PIN_BUZZER = 10;
constexpr int MAX_SLOTS = 15;   // PCF8574 x2 (P7 of #2 = GSM PWRKEY)
