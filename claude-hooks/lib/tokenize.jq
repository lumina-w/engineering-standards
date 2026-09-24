# Parte .tool_input.command en tokens de shell, uno por línea:
#   ";"          separador de comandos (; & | ( ) ` y salto de línea)
#   "\u001fR<op>" redirección (2>&1, >archivo, <<EOF...)
#   otro         palabra ya sin comillas ni escapes
def redir: "[0-9]*(?:&>>?|>>?|<<<|<<-?|<>|<)&?[0-9-]*";
def word: "(?:'[^']*'|\"(?:\\\\.|[^\"\\\\])*\"|\\\\.|[^\\s;&|()<>`'\"\\\\])+";
def sep: "[;&|()`\\n]";

(.tool_input.command // "")
| gsub("\\\\\n"; " ")
| [scan(redir + "|" + word + "|" + sep)]
| .[]
| if test("^" + sep + "$") then ";"
  elif test("^(?:" + redir + ")$") then "\u001fR" + .
  else
    gsub("'(?<s>[^']*)'|\"(?<d>(?:\\\\.|[^\"\\\\])*)\"|\\\\(?<e>.)";
      if .s != null then .s
      elif .d != null then (.d | gsub("\\\\(?<c>[\"\\\\$`])"; .c))
      else .e end)
    | gsub("\n"; " ")
  end
