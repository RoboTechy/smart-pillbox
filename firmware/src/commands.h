// Serial command parser (pure, host-tested): "tare", "calibrate <g>", "read", "help".
#pragma once
#include <cstdlib>
#include <cstring>

namespace pillbox {

enum class Cmd { None, Tare, Calibrate, Read, Help, Bad };

struct ParsedCmd {
  Cmd cmd = Cmd::None;
  float arg = 0;
};

inline ParsedCmd parseCommand(const char *line) {
  ParsedCmd p;
  while (*line == ' ' || *line == '\t') line++;
  if (*line == 0) return p;
  char word[16] = {0};
  int i = 0;
  while (line[i] && line[i] != ' ' && line[i] != '\t' && i < 15) { word[i] = line[i]; i++; }
  const char *rest = line + i;
  while (*rest == ' ' || *rest == '\t') rest++;
  if (!strcmp(word, "tare")) { p.cmd = Cmd::Tare; return p; }
  if (!strcmp(word, "read")) { p.cmd = Cmd::Read; return p; }
  if (!strcmp(word, "help")) { p.cmd = Cmd::Help; return p; }
  if (!strcmp(word, "calibrate")) {
    char *end = nullptr;
    float w = strtof(rest, &end);
    if (end == rest || w <= 0.f) { p.cmd = Cmd::Bad; return p; }
    p.cmd = Cmd::Calibrate; p.arg = w; return p;
  }
  p.cmd = Cmd::Bad;
  return p;
}

}  // namespace pillbox
